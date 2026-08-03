"""RAG-Prototyp — Re-Ranking und Retrieval-Optimierung.

Lightweight Re-Ranking ohne zusätzliches Modell:
1. Score-Threshold: Nur Chunks mit similarity > Threshold behalten
2. Diversity: Ähnliche Chunks deduplizieren (MMR-ähnlich)
3. Keyword-Boost: Chunks mit exakten Keyword-Matches aufwerten
4. Position-Boost: Frühere Seiten leicht aufwerten (bei Dokumenten mit logischer Struktur)
"""

import re
from dataclasses import dataclass


@dataclass
class RankedChunk:
    """Ein retrieved chunk mit Re-Ranking-Metadaten."""
    text: str
    source: str
    page: int
    original_similarity: float
    reranked_score: float
    preview: str


def keyword_boost(question: str, chunk_text: str, base_similarity: float) -> float:
    """Boostet Chunks die exakte Keywords der Frage enthalten.
    
    Args:
        question: Die ursprüngliche Frage.
        chunk_text: Der Chunk-Text.
        base_similarity: Cosine-Similarity Score.
    
    Returns:
        Adjustierter Score.
    """
    # Extrahiere signifikante Wörter aus der Frage (>= 4 Zeichen, kein Stopword)
    stopwords = {
        "der", "die", "das", "ein", "eine", "und", "oder", "aber", "ist",
        "sind", "wird", "wird", "hat", "haben", "was", "wie", "welche",
        "welcher", "welches", "the", "are", "is", "what", "which", "how",
        "von", "zu", "auf", "in", "mit", "für", "nach", "bei", "from",
        "to", "with", "for", "nach", "über", "unter", "vor", "hinter",
    }
    
    # Handle list input (ChromaDB kann Listen zurueckgeben)
    if isinstance(question, list):
        question = " ".join(str(q) for q in question)
    question = str(question)
    
    words = re.findall(r'\b\w{4,}\b', question.lower())
    keywords = [w for w in words if w not in stopwords]
    
    if not keywords:
        return base_similarity
    
    # Zähle Keyword-Matches im Chunk
    chunk_lower = chunk_text.lower()
    matches = sum(1 for kw in keywords if kw in chunk_lower)
    
    # Boost: jeder Match gibt +0.02, max +0.1
    boost = min(0.1, matches * 0.02)
    
    return base_similarity + boost


def mmr_diversify(
    chunks: list[dict],
    question_embedding: list[float],
    lambda_param: float = 0.7,
    k: int = 5,
) -> list[dict]:
    """Maximal Marginal Relevance für Diversifikation.
    
    Reduziert Redundanz in den retrieved chunks.
    
    Args:
        chunks: Liste von retrieved chunks mit embeddings.
        question_embedding: Query-Embedding.
        lambda_param: Balance zwischen Relevanz und Diversität (1.0 = pure relevance).
        k: Anzahl chunks die zurückgegeben werden.
    
    Returns:
        Re-geordnete Liste von chunks.
    """
    if len(chunks) <= k:
        return chunks
    
    import numpy as np
    
    # Embeddings als numpy arrays
    chunk_embeddings = np.array([c.get("_embedding", []) for c in chunks])
    if chunk_embeddings.size == 0:
        return chunks[:k]
    
    query_emb = np.array(question_embedding)
    
    # Normalisiere für cosine
    def normalize(v):
        norm = np.linalg.norm(v)
        return v / norm if norm > 0 else v
    
    query_norm = normalize(query_emb)
    chunk_norms = np.array([normalize(e) for e in chunk_embeddings])
    
    # Relevance scores
    relevance = chunk_norms @ query_norm
    
    selected = []
    selected_idx = []
    remaining = list(range(len(chunks)))
    
    for _ in range(k):
        if not remaining:
            break
        
        best_idx = None
        best_score = -float('inf')
        
        for idx in remaining:
            if not selected_idx:
                # Erste Iteration: pure relevance
                score = relevance[idx]
            else:
                # MMR: lambda * relevance - (1-lambda) * max_similarity_to_selected
                max_sim = max(
                    chunk_norms[idx] @ chunk_norms[s] for s in selected_idx
                )
                score = lambda_param * relevance[idx] - (1 - lambda_param) * max_sim
            
            if score > best_score:
                best_score = score
                best_idx = idx
        
        if best_idx is not None:
            selected.append(chunks[best_idx])
            selected_idx.append(best_idx)
            remaining.remove(best_idx)
    
    return selected


def rerank(
    documents: list[str],
    metadatas: list[dict],
    distances: list[float],
    question: str,
    similarity_threshold: float = 0.3,
    top_k: int = 5,
) -> list[RankedChunk]:
    """Vollständiges Re-Ranking der retrieved chunks.
    
    Args:
        documents: Liste von Chunk-Texten.
        metadatas: Liste von Metadaten.
        distances: Cosine-Distanzen (ChromaDB).
        question: Die Frage (für Keyword-Boost).
        similarity_threshold: Mindest-Similarity für einen Chunk.
        top_k: Anzahl chunks die zurückgegeben werden.
    
    Returns:
        Liste von RankedChunk, sortiert nach Re-Ranking-Score.
    """
    candidates = []
    
    for doc, meta, dist in zip(documents, metadatas, distances):
        # ChromaDB kann distances als dict zurueckgeben — extract float
        if isinstance(dist, dict):
            dist = dist.get("distance", dist.get("similarity", 0.0))
        similarity = 1 - float(dist)  # cosine distance → similarity
        
        # Threshold-Filter
        if similarity < similarity_threshold:
            continue
        
        # Keyword-Boost
        boosted_score = keyword_boost(question, doc, similarity)
        
        # Position-Boost: leichte Bevorzugung früherer Seiten
        if isinstance(meta, dict):
            page = meta.get("page", 1)
            source = meta.get("source", "?")
        else:
            page = 1
            source = str(meta)
        position_boost = max(0, 0.01 * (1 - page * 0.01))
        
        final_score = boosted_score + position_boost
        
        preview = doc[:120].replace("\n", " ") + "..." if len(doc) > 120 else doc
        
        candidates.append(RankedChunk(
            text=doc,
            source=source,
            page=page,
            original_similarity=round(similarity, 3),
            reranked_score=round(final_score, 3),
            preview=preview,
        ))
    
    # Sortiere nach Re-Ranking-Score
    candidates.sort(key=lambda x: x.reranked_score, reverse=True)
    
    # Return top_k
    return candidates[:top_k]
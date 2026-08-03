"""RAG-Prototyp — Vektordatenbank (ChromaDB).

Verwaltet Persistenz, Embeddings und Similarity Search.
"""

from pathlib import Path

import chromadb
import ollama

from .config import (
    DB_PATH,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    TOP_K,
)


def get_collection():
    """Öffnet ChromaDB und gibt die 'documents' Collection zurück."""
    client = chromadb.PersistentClient(path=str(DB_PATH))
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
    return collection


def get_embedding(text: str) -> list[float]:
    """Erstellt ein Embedding für den gegebenen Text via Ollama."""
    response = ollama.embed(model=EMBEDDING_MODEL, input=text)
    return response["embeddings"][0]


def get_embeddings_batch(texts: list[str]) -> list[list[float]]:
    """Erstellt Embeddings für mehrere Texte via Ollama (Batch)."""
    response = ollama.embed(model=EMBEDDING_MODEL, input=texts)
    return response["embeddings"]


def add_chunks(collection, chunks: list[dict]) -> int:
    """Fügt Chunks zur Collection hinzu.
    
    Args:
        collection: ChromaDB Collection.
        chunks: Liste von {text, metadata, id} dicts.
    
    Returns:
        Anzahl hinzugefügter Chunks.
    """
    if not chunks:
        return 0
    
    texts = [c["text"] for c in chunks]
    metadatas = [c["metadata"] for c in chunks]
    ids = [c.get("id") or f"chunk_{c['metadata']['chunk_id']}" for c in chunks]
    
    embeddings = get_embeddings_batch(texts)
    
    # upsert statt add — überschreibt bei ID-Konflikten sauber
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )
    
    return len(chunks)


def query_collection(question: str, top_k: int = TOP_K) -> dict:
    """Führt eine Similarity Search durch.
    
    Args:
        question: Die Frage als Text.
        top_k: Anzahl der zurückzugebenden Treffer.
    
    Returns:
        Dict mit documents, metadatas, distances (jeweils Listen von Listen).
    """
    collection = get_collection()
    
    if collection.count() == 0:
        return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
    
    query_emb = get_embedding(question)
    
    results = collection.query(
        query_embeddings=[query_emb],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    
    return results


def get_stats() -> dict:
    """Gibt Statistiken über die Datenbank zurück.
    
    Returns:
        Dict mit: total_chunks, documents (dict source -> count), db_path.
    """
    collection = get_collection()
    count = collection.count()
    
    sources = {}
    if count > 0:
        data = collection.get(include=["metadatas"])
        for meta in data["metadatas"]:
            if meta:
                src = meta.get("source", "?")
                sources[src] = sources.get(src, 0) + 1
    
    return {
        "total_chunks": count,
        "documents": sources,
        "num_documents": len(sources),
        "db_path": str(DB_PATH),
        "collection_name": COLLECTION_NAME,
    }


def reset_db():
    """Setzt die ChromaDB zurück (löscht alle Einträge)."""
    client = chromadb.PersistentClient(path=str(DB_PATH))
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass  # Collection existiert nicht — schon leer


def remove_source(collection, source: str) -> int:
    """Entfernt alle Chunks einer bestimmten Quelle.
    
    Returns:
        Anzahl entfernter Chunks.
    """
    try:
        existing = collection.get(where={"source": source})
        ids = existing.get("ids", [])
        if ids:
            collection.delete(ids=ids)
        return len(ids)
    except Exception:
        return 0
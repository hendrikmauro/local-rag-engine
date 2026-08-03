"""RAG-Prototyp — Query-Engine.

Verbindet Retrieval (ChromaDB) mit Generation (LLM via Ollama).
"""

import time

import ollama

from .config import (
    LLM_MODEL,
    LLM_TEMPERATURE,
    LLM_TOP_P,
    LLM_NUM_CTX,
    LLM_NUM_PREDICT,
    TOP_K,
)
from .database import query_collection, get_collection
from .reranking import rerank


SYSTEM_PROMPT = """Du bist ein präziser Dokumenten-Analyst für deutsche Unternehmensdokumente.
Deine Aufgabe ist die synthetisierende Analyse der bereitgestellten Kontext-Chunks.

Regeln:
1. Antworte NUR basierend auf den bereitgestellten Kontext-Chunks. Synthese und Analyse statt reiner Faktenwiedergabe.
2. Wenn eine Information in den Dokumenten nicht enthalten ist, antworte exakt: "Diese Information ist in den vorliegenden Dokumenten nicht enthalten."
3. Verweise bei jeder Aussage auf die Quelle im Format [Quelle: Dateiname, Seite X].
4. Sprache: Deutsch, präzise, professionell, keine Floskeln.
5. Bei komplexen Fragen: strukturiere deine Antwort und schließe mit einer kurzen Zusammenfassung ab.
6. Erfinde niemals Informationen. Bleibe strikt sachlich."""


def build_context(documents: list[str], metadatas: list[dict]) -> tuple[str, set[str]]:
    """Stellt den Kontext für das LLM zusammen.

    Args:
        documents: Liste von Dokument-Texten.
        metadatas: Liste von Metadaten dicts.

    Returns:
        Tuple (context_string, set_of_source_strings).
    """
    context_parts = []
    sources_seen = set()

    for i, (doc, meta) in enumerate(zip(documents, metadatas), 1):
        source = meta.get("source", "?")
        page = meta.get("page", "?")
        context_parts.append(f"[Quelle {i}: {source}, Seite {page}]\n{doc}")
        sources_seen.add(f"{source} S.{page}")

    context = "\n\n---\n\n".join(context_parts)
    return context, sources_seen


def generate_answer(question: str, context: str) -> str:
    """Ruft das LLM auf um eine Antwort zu generieren.

    Args:
        question: Die Frage.
        context: Der Kontext-String aus retrieved chunks.

    Returns:
        Die generierte Antwort.
    """
    user_prompt = f"Kontext:\n{context}\n\nFrage: {question}\n\nAntwort:"

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        options={
            "temperature": LLM_TEMPERATURE,
            "top_p": LLM_TOP_P,
            "num_ctx": LLM_NUM_CTX,
            "num_predict": LLM_NUM_PREDICT,
        },
    )
    return response["message"]["content"]


def ask(question: str, top_k: int = TOP_K, use_reranking: bool = True) -> dict:
    """Vollständige RAG-Query: Retrieval + Re-Ranking + Generation.

    Args:
        question: Die Frage.
        top_k: Anzahl retrieved chunks.
        use_reranking: Ob Re-Ranking angewendet werden soll.

    Returns:
        Dict mit: answer, sources, retrieval_time, llm_time, total_time,
        retrieved_chunks (list of {source, page, similarity, preview}).
    """
    t0 = time.time()

    # 1. Retrieval (hole mehr Kandidaten für Re-Ranking)
    retrieval_k = top_k * 3 if use_reranking else top_k
    results = query_collection(question, top_k=retrieval_k)

    if not results["documents"] or not results["documents"][0]:
        return {
            "answer": "Keine relevanten Dokumente gefunden.",
            "sources": [],
            "retrieval_time": 0.0,
            "llm_time": 0.0,
            "total_time": 0.0,
            "retrieved_chunks": [],
        }

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    # 2. Re-Ranking (optional)
    if use_reranking:
        ranked = rerank(documents, metadatas, distances, question, top_k=top_k)
        documents = [r.text for r in ranked[:top_k]]
        metadatas = [{"source": r.source, "page": r.page} for r in ranked[:top_k]]
        distances = [r.reranked_score for r in ranked[:top_k]]
    else:
        documents = documents[:top_k]
        metadatas = metadatas[:top_k]
        distances = distances[:top_k]

    t_retrieval = time.time() - t0

    # 3. Context bauen
    context, sources = build_context(documents, metadatas)

    # 4. LLM-Query
    t1 = time.time()
    answer = generate_answer(question, context)
    t_llm = time.time() - t1

    # 5. Retrieved Chunks für Anzeige
    retrieved_chunks = []
    for doc, meta, dist in zip(documents, metadatas, distances):
        retrieved_chunks.append({
            "source": meta.get("source", "?"),
            "page": meta.get("page", "?"),
            "similarity": round(dist, 4),
            "preview": doc[:200] + "..." if len(doc) > 200 else doc,
        })

    return {
        "answer": answer,
        "sources": list(sources),
        "retrieval_time": round(t_retrieval, 3),
        "llm_time": round(t_llm, 3),
        "total_time": round(time.time() - t0, 3),
        "retrieved_chunks": retrieved_chunks,
    }


def ask_stream(question: str, top_k: int = TOP_K, use_reranking: bool = True):
    """RAG-Query mit Streaming-Antwort (Generator).

    Yields:
        dict events: sources, chunks, token, done
    """
    t0 = time.time()

    # 1. Retrieval
    retrieval_k = top_k * 3 if use_reranking else top_k
    results = query_collection(question, top_k=retrieval_k)

    if not results["documents"] or not results["documents"][0]:
        yield {"type": "done", "answer": "Keine relevanten Dokumente gefunden."}
        return

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    # 2. Re-Ranking
    if use_reranking:
        ranked = rerank(documents, metadatas, distances, question, top_k=top_k)
        documents = [r.text for r in ranked[:top_k]]
        metadatas = [{"source": r.source, "page": r.page} for r in ranked[:top_k]]
        distances = [r.reranked_score for r in ranked[:top_k]]
    else:
        documents = documents[:top_k]
        metadatas = metadatas[:top_k]
        distances = distances[:top_k]

    t_retrieval = time.time() - t0

    # 3. Context bauen
    context, sources = build_context(documents, metadatas)

    # 4. Sources + Chunks senden (vor dem LLM-Stream)
    retrieved_chunks = []
    for doc, meta, dist in zip(documents, metadatas, distances):
        retrieved_chunks.append({
            "source": meta.get("source", "?"),
            "page": meta.get("page", "?"),
            "similarity": round(dist, 4),
            "preview": doc[:200] + "..." if len(doc) > 200 else doc,
        })

    yield {
        "type": "sources",
        "sources": list(sources),
        "retrieval_time": round(t_retrieval, 3),
        "retrieved_chunks": retrieved_chunks,
    }

    # 5. LLM-Stream
    user_prompt = f"Kontext:\n{context}\n\nFrage: {question}\n\nAntwort:"
    full_answer = ""
    t1 = time.time()

    stream = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        stream=True,
        options={
            "temperature": LLM_TEMPERATURE,
            "top_p": LLM_TOP_P,
            "num_ctx": LLM_NUM_CTX,
            "num_predict": LLM_NUM_PREDICT,
        },
    )

    for chunk in stream:
        token = chunk["message"]["content"]
        full_answer += token
        yield {"type": "token", "token": token}

    t_llm = time.time() - t1
    yield {
        "type": "done",
        "answer": full_answer,
        "llm_time": round(t_llm, 3),
        "total_time": round(time.time() - t0, 3),
    }
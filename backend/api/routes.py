"""API — FastAPI Routes.

Endpoints:
  GET  /api/health      — Health check
  GET  /api/stats        — DB Statistik
  POST /api/ingest/folder — Ordner indexieren
  POST /api/ingest/file   — Einzelne Datei hochladen + indexieren
  POST /api/ask          — Frage stellen
  POST /api/reset        — DB zurücksetzen
  DELETE /api/document/{filename} — Dokument entfernen
"""

import tempfile
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
import json

from .models import (
    AskRequest, AskResponse,
    IngestResponse, IngestFileResponse,
    StatsResponse, HealthResponse, ResetResponse,
    IngestFolderRequest,
)
from ..core.config import EMBEDDING_MODEL, LLM_MODEL, SUPPORTED_EXTENSIONS, LLM_TEMPERATURE, LLM_TOP_P, LLM_NUM_CTX, LLM_NUM_PREDICT
from ..core.ingest import ingest_folder, ingest_file
from ..core.database import get_stats, reset_db, get_collection, remove_source, query_collection
from ..core.query import ask as rag_ask, build_context, generate_answer, SYSTEM_PROMPT
from ..core.reranking import rerank

import ollama

router = APIRouter(prefix="/api", tags=["rag"])


# --- Health ------------------------------------------------------------------

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Prüft System-Gesundheit: Ollama-Verbindung, DB-Status."""
    ollama_ok = False
    try:
        ollama.list()
        ollama_ok = True
    except Exception:
        ollama_ok = False

    stats = get_stats()

    return HealthResponse(
        status="ok" if ollama_ok else "degraded",
        ollama_connected=ollama_ok,
        embedding_model=EMBEDDING_MODEL,
        llm_model=LLM_MODEL,
        db_chunks=stats["total_chunks"],
    )


# --- Stats -------------------------------------------------------------------

@router.get("/stats", response_model=StatsResponse)
async def stats():
    """Gibt Datenbank-Statistiken zurück."""
    s = get_stats()
    return StatsResponse(**s)


# --- Ingest ------------------------------------------------------------------

@router.post("/ingest/folder", response_model=IngestResponse)
async def ingest_from_folder(request: IngestFolderRequest):
    """Indexiert alle unterstützten Dateien aus einem Ordner."""
    result = ingest_folder(request.folder_path)
    return IngestResponse(**result)


@router.post("/ingest/file", response_model=IngestFileResponse)
async def ingest_uploaded_file(file: UploadFile = File(...)):
    """Lädt eine Datei hoch und indexiert sie.
    
    Unterstützt: PDF, DOCX, TXT.
    """
    ext = Path(file.filename or "").suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Supported: {SUPPORTED_EXTENSIONS}"
        )

    # Datei temporär speichern
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = Path(tmp.name)

    try:
        # Mit Original-Dateinamen indexieren
        # Sanitize filename — prevent path traversal
        safe_name = Path(file.filename).name  # strips any path components
        tmp_path_rename = tmp_path.parent / safe_name
        tmp_path.rename(tmp_path_rename)
        
        result = ingest_file(tmp_path_rename)
        return IngestFileResponse(**result)
    finally:
        # Temp-Datei aufräumen
        if tmp_path_rename.exists():
            tmp_path_rename.unlink()


# --- Ask (non-streaming) ----------------------------------------------------

@router.post("/ask", response_model=AskResponse)
async def ask_question(request: AskRequest):
    """Beantwortet eine Frage basierend auf indexierten Dokumenten."""
    if get_stats()["total_chunks"] == 0:
        raise HTTPException(
            status_code=400,
            detail="No documents indexed. Use /api/ingest first."
        )

    result = rag_ask(request.question, top_k=request.top_k)
    return AskResponse(**result)


# --- Ask (streaming via SSE) -------------------------------------------------

@router.post("/ask/stream")
async def ask_question_stream(request: AskRequest):
    """Beantwortet eine Frage mit gestreamter Antwort (Server-Sent Events).
    
    SSE Events:
    - event: sources\n   data: {sources: [...], retrieved_chunks: [...], retrieval_time: float}
    - event: token\n    data: {token: str}
    - event: done\n      data: {total_time: float, llm_time: float}
    - event: error\n     data: {detail: str}
    """
    if get_stats()["total_chunks"] == 0:
        raise HTTPException(
            status_code=400,
            detail="No documents indexed. Use /api/ingest first."
        )
    
    import time
    import ollama as _ollama
    from ..core.config import LLM_MODEL, LLM_TEMPERATURE, LLM_TOP_P, LLM_NUM_CTX, LLM_NUM_PREDICT
    
    async def event_stream():
        t0 = time.time()
        
        try:
            # 1. Retrieval + Re-Ranking (synchron — schnell, <0.3s)
            results = query_collection(request.question, top_k=request.top_k * 3)
            
            documents = results["documents"][0] if results["documents"] else []
            metadatas = results["metadatas"][0] if results["metadatas"] else []
            distances = results["distances"][0] if results["distances"] else []
            
            if not documents:
                yield f"event: error\ndata: {json.dumps({'detail': 'Keine relevanten Dokumente gefunden.'})}\n\n"
                return
            
            retrieval_time = time.time() - t0
            
            # 2. Re-Ranking
            ranked = rerank(documents, metadatas, distances, request.question, top_k=request.top_k)
            
            if not ranked:
                yield f"event: error\ndata: {json.dumps({'detail': 'Similarity-Threshold nicht erreicht.'})}\n\n"
                return
            
            # Sources + chunks als erstes Event senden
            sources = sorted({f"{r.source} S.{r.page}" for r in ranked})
            chunks_data = [
                {"source": r.source, "page": r.page, "similarity": r.original_similarity, "preview": r.preview}
                for r in ranked
            ]
            sources_payload = json.dumps({
                "sources": sources,
                "retrieved_chunks": chunks_data,
                "retrieval_time": round(retrieval_time, 3),
            })
            yield f"event: sources\ndata: {sources_payload}\n\n"
            
            # 3. Kontext zusammenstellen
            context_parts = []
            for i, r in enumerate(ranked, 1):
                context_parts.append(f"[Quelle {i}: {r.source}, Seite {r.page}]\n{r.text}")
            context = "\n\n---\n\n".join(context_parts)
            
            user_prompt = (
                f"Dokument-Ausschnitte:\n\n{context}\n\n---\n\n"
                f"Frage: {request.question}\n\nAntwort:"
            )
            
            # 4. LLM-Streaming — ASYNC Client (blockiert Event-Loop nicht)
            t1 = time.time()
            
            async_client = _ollama.AsyncClient()
            stream = await async_client.chat(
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
            
            async for chunk in stream:
                token = chunk.get("message", {}).get("content", "")
                if token:
                    yield f"event: token\ndata: {json.dumps({'token': token})}\n\n"
            
            llm_time = time.time() - t1
            total_time = time.time() - t0
            
            yield f"event: done\ndata: {json.dumps({'total_time': round(total_time, 2), 'llm_time': round(llm_time, 1)})}\n\n"
            
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'detail': str(e)})}\n\n"
    
    return StreamingResponse(event_stream(), media_type="text/event-stream")


# --- Reset -------------------------------------------------------------------

@router.post("/reset", response_model=ResetResponse)
async def reset_database():
    """Setzt die Datenbank zurück (löscht alle Einträge)."""
    reset_db()
    return ResetResponse(message="Database reset successful.")


# --- Delete single document --------------------------------------------------

@router.delete("/document/{filename}", response_model=ResetResponse)
async def delete_document(filename: str):
    """Entfernt alle Chunks eines bestimmten Dokuments."""
    collection = get_collection()
    removed = remove_source(collection, filename)
    if removed == 0:
        raise HTTPException(
            status_code=404,
            detail=f"Document '{filename}' not found in database."
        )
    return ResetResponse(message=f"Removed {removed} chunks for '{filename}'.")
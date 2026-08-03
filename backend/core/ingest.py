"""RAG-Prototyp — Ingest-Engine.

Liest Dateien, zerlegt in Chunks, erstellt Embeddings, speichert in ChromaDB.
"""

import time
from pathlib import Path

from .config import SUPPORTED_EXTENSIONS
from .loaders import load_file, is_supported
from .chunking import chunk_pages
from .database import get_collection, add_chunks, remove_source, get_stats


def ingest_file(file_path: Path, collection=None) -> dict:
    """Indexiert eine einzelne Datei.
    
    Args:
        file_path: Pfad zur Datei.
        collection: Optional — bestehende ChromaDB Collection.
    
    Returns:
        Dict mit: filename, chunks, time, error (optional).
    """
    own_connection = collection is None
    if own_connection:
        collection = get_collection()
    
    t0 = time.time()
    
    # Bestehende Einträge dieser Quelle entfernen (Re-Ingest)
    removed = remove_source(collection, file_path.name)
    
    # Datei laden
    pages = load_file(file_path)
    if not pages:
        return {
            "filename": file_path.name,
            "chunks": 0,
            "time": round(time.time() - t0, 2),
            "error": "empty or unreadable",
        }
    
    # In Chunks zerlegen
    chunks = chunk_pages(pages, source=file_path.name)
    if not chunks:
        return {
            "filename": file_path.name,
            "chunks": 0,
            "time": round(time.time() - t0, 2),
            "error": "no chunks generated",
        }
    
    # Embeddings + Speichern
    added = add_chunks(collection, chunks)
    
    elapsed = time.time() - t0
    
    return {
        "filename": file_path.name,
        "chunks": added,
        "time": round(elapsed, 2),
        "removed_previous": removed,
    }


def ingest_folder(folder: str | Path) -> dict:
    """Indexiert alle unterstützten Dateien aus einem Ordner.
    
    Args:
        folder: Pfad zum Ordner.
    
    Returns:
        Dict mit: files (list of result dicts), total_chunks, total_files,
        total_time, errors.
    """
    folder_path = Path(folder).resolve()
    if not folder_path.is_dir():
        return {
            "error": f"Folder not found: {folder_path}",
            "files": [],
            "total_chunks": 0,
            "total_files": 0,
            "total_in_db": get_stats()["total_chunks"],
        }

    files = [f for f in folder_path.iterdir() if f.is_file() and is_supported(f)]

    if not files:
        return {
            "error": f"No supported files in {folder_path}",
            "files": [],
            "total_chunks": 0,
            "total_files": 0,
            "total_in_db": get_stats()["total_chunks"],
        }
    
    collection = get_collection()
    
    results = []
    total_chunks = 0
    
    for file_path in sorted(files):
        result = ingest_file(file_path, collection=collection)
        results.append(result)
        if "error" not in result:
            total_chunks += result["chunks"]
    
    stats = get_stats()
    
    return {
        "files": results,
        "total_chunks": total_chunks,
        "total_files": len(files),
        "total_in_db": stats["total_chunks"],
    }
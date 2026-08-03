"""RAG-Prototyp — Chunking-Logik.

Zerlegt Text in überlappende Chunks mit satz-bewusstem Splitting.
"""

import hashlib
from datetime import datetime, timezone

from .config import CHUNK_SIZE, CHUNK_OVERLAP


def _make_unique_id(source: str, chunk_id: int) -> str:
    """Erstellt eine global eindeutige ID für einen Chunk.
    
    Format: <source_hash>_<chunk_id>
    Dadurch werden ID-Kollisionen zwischen verschiedenen Dateien verhindert.
    """
    source_hash = hashlib.md5(source.encode()).hexdigest()[:8]
    return f"{source_hash}_{chunk_id}"


def chunk_text(text: str, source: str, page: int, chunk_id_start: int) -> list[dict]:
    """Zerlegt Text in überlappende Chunks.

    Verwendet eine satz-bewusste Strategie: versucht an Satzenden zu splitten,
    fällt zurück auf harte Zeichenbegrenzung wenn nötig.

    Args:
        text: Der zu zerlegende Text.
        source: Quelldateiname (für Metadaten).
        page: Seitennummer (für Metadaten).
        chunk_id_start: Start-ID für Chunks.

    Returns:
        Liste von {text, metadata, id} dicts.
    """
    chunks = []
    chunk_id = chunk_id_start

    start = 0
    text_len = len(text)

    while start < text_len:
        end = start + CHUNK_SIZE

        if end < text_len:
            # Versuche an einem Satzende oder Absatzende zu splitten
            # Suche nur VOR end (nicht danach), damit der Chunk sauber endet
            search_start = max(start + CHUNK_SIZE // 2, end - 200)
            search_window = text[search_start:end]
            for sep in [".\n", ". ", "!\n", "! ", "?\n", "? ", "\n\n", "\n"]:
                pos = search_window.rfind(sep)
                if pos != -1:
                    end = search_start + pos + len(sep)
                    break

        chunk_content = text[start:end].strip()
        if chunk_content:
            unique_id = _make_unique_id(source, chunk_id)
            chunks.append({
                "text": chunk_content,
                "id": unique_id,
                "metadata": {
                    "source": source,
                    "page": page,
                    "chunk_id": chunk_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                },
            })
            chunk_id += 1

        # Nächster Chunk startet mit Overlap
        start = end - CHUNK_OVERLAP
        if start <= 0 or start >= text_len:
            break
        if end >= text_len:
            break

    return chunks


def chunk_pages(pages: list[dict], source: str, chunk_id_start: int = 0) -> list[dict]:
    """Zerlegt mehrere Seiten in Chunks.
    
    Args:
        pages: Liste von {text, page} dicts (aus Loaders).
        source: Quelldateiname.
        chunk_id_start: Start-ID für Chunks.
    
    Returns:
        Liste von {text, metadata, id} dicts.
    """
    all_chunks = []
    current_id = chunk_id_start
    
    for page_data in pages:
        page_chunks = chunk_text(
            text=page_data["text"],
            source=source,
            page=page_data["page"],
            chunk_id_start=current_id,
        )
        all_chunks.extend(page_chunks)
        current_id += len(page_chunks)
    
    return all_chunks
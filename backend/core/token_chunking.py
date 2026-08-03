"""RAG-Prototyp — Token-basiertes Chunking.

Optional: tiktoken für präzise Token-Zählung.
Fallback: Zeichen-basiert mit empirischem Ratio (~3.5 chars/token für Deutsch).
"""

try:
    import tiktoken
    _ENCODER = tiktoken.get_encoding("cl100k_base")
    _HAS_TIKTOKEN = True
except Exception:
    _ENCODER = None
    _HAS_TIKTOKEN = False

# Empirisches Ratio für deutsche + englische Geschäftstexte
CHARS_PER_TOKEN_FALLBACK = 3.5


def count_tokens(text: str) -> int:
    """Zählt Tokens im Text.
    
    Verwendet tiktoken wenn verfügbar, sonst empirischen Fallback.
    """
    if _HAS_TIKTOKEN:
        return len(_ENCODER.encode(text))
    else:
        return max(1, int(len(text) / CHARS_PER_TOKEN_FALLBACK))


def chars_for_tokens(target_tokens: int) -> int:
    """Konvertiert Token-Ziel in Zeichen-Anzahl (für Fallback-Chunking)."""
    if _HAS_TIKTOKEN:
        # Mit tiktoken chunken wir genauer — aber brauchen eine obere Schranke
        # in Zeichen für das satz-bewusste Splitting
        return int(target_tokens * CHARS_PER_TOKEN_FALLBACK * 1.2)
    else:
        return int(target_tokens * CHARS_PER_TOKEN_FALLBACK)


def chunk_text_token_based(
    text: str,
    source: str,
    page: int,
    chunk_id_start: int,
    target_tokens: int = 600,
    overlap_tokens: int = 100,
) -> list[dict]:
    """Zerlegt Text in token-basierte Chunks mit satz-bewusstem Splitting.
    
    Args:
        text: Der zu zerlegende Text.
        source: Quelldateiname.
        page: Seitennummer.
        chunk_id_start: Start-ID.
        target_tokens: Ziel-Token-Anzahl pro Chunk.
        overlap_tokens: Token-Overlap zwischen Chunks.
    
    Returns:
        Liste von {text, metadata} dicts.
    """
    from datetime import datetime, timezone
    
    chunks = []
    chunk_id = chunk_id_start
    
    # Zeichengrenze für das Splitting berechnen
    max_chars = chars_for_tokens(target_tokens)
    overlap_chars = chars_for_tokens(overlap_tokens)
    
    start = 0
    text_len = len(text)
    
    while start < text_len:
        end = start + max_chars
        
        if end < text_len:
            # Satz-bewusstes Splitting
            search_window = text[end - 50:end + 100]
            for sep in [".\n", ". ", "!\n", "! ", "?\n", "? ", "\n\n", "\n"]:
                pos = search_window.rfind(sep)
                if pos != -1:
                    end = end - 50 + pos + len(sep)
                    break
        
        chunk_content = text[start:end].strip()
        if chunk_content:
            actual_tokens = count_tokens(chunk_content)
            chunks.append({
                "text": chunk_content,
                "metadata": {
                    "source": source,
                    "page": page,
                    "chunk_id": chunk_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "token_count": actual_tokens,
                },
            })
            chunk_id += 1
        
        start = end - overlap_chars
        if start <= 0 or start >= text_len:
            break
        if end >= text_len:
            break
    
    return chunks


def chunk_pages_token_based(
    pages: list[dict],
    source: str,
    chunk_id_start: int = 0,
    target_tokens: int = 600,
    overlap_tokens: int = 100,
) -> list[dict]:
    """Zerlegt mehrere Seiten in token-basierte Chunks."""
    all_chunks = []
    current_id = chunk_id_start
    
    for page_data in pages:
        page_chunks = chunk_text_token_based(
            text=page_data["text"],
            source=source,
            page=page_data["page"],
            chunk_id_start=current_id,
            target_tokens=target_tokens,
            overlap_tokens=overlap_tokens,
        )
        all_chunks.extend(page_chunks)
        current_id += len(page_chunks)
    
    return all_chunks
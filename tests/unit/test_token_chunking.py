"""Unit Tests — Token-basiertes Chunking.

Testet: count_tokens, chunk_text_token_based, Metadaten.
"""

import pytest
from backend.core.token_chunking import count_tokens, chunk_text_token_based, chunk_pages_token_based


class TestCountTokens:
    """Tests für count_tokens()."""

    def test_empty_string(self):
        """Leerer String sollte 0 oder 1 Token haben."""
        assert count_tokens("") == 0 or count_tokens("") == 1

    def test_short_text(self):
        """Kurzer Text sollte positive Token-Anzahl haben."""
        tokens = count_tokens("Dies ist ein Test.")
        assert tokens > 0

    def test_longer_text_more_tokens(self):
        """Längerer Text sollte mehr Tokens haben."""
        short = count_tokens("Hallo")
        long_text = count_tokens("Hallo, dies ist ein deutlich längerer Text mit mehr Wörtern.")
        assert long_text > short


class TestChunkTextTokenBased:
    """Tests für chunk_text_token_based()."""

    def test_short_text_single_chunk(self):
        """Kurzer Text sollte einen Chunk ergeben."""
        chunks = chunk_text_token_based(
            "Kurzer Text.", source="test.pdf", page=1, chunk_id_start=0
        )
        assert len(chunks) == 1
        assert chunks[0]["metadata"]["source"] == "test.pdf"
        assert chunks[0]["metadata"]["page"] == 1

    def test_empty_text_no_chunks(self):
        """Leerer Text sollte keine Chunks ergeben."""
        chunks = chunk_text_token_based("", source="test.pdf", page=1, chunk_id_start=0)
        assert len(chunks) == 0

    def test_long_text_multiple_chunks(self):
        """Langer Text sollte mehrere Chunks erzeugen."""
        text = "Dies ist ein vollständiger Satz. " * 100
        chunks = chunk_text_token_based(text, source="test.pdf", page=1, chunk_id_start=0)
        assert len(chunks) > 1

    def test_metadata_has_token_count(self):
        """Chunks sollten token_count in Metadaten haben."""
        chunks = chunk_text_token_based(
            "Dies ist ein Test-Text.", source="test.pdf", page=1, chunk_id_start=0
        )
        assert len(chunks) == 1
        assert "token_count" in chunks[0]["metadata"]
        assert chunks[0]["metadata"]["token_count"] > 0

    def test_sequential_chunk_ids(self):
        """Chunk-IDs sollten sequenziell sein."""
        text = "Dies ist ein vollständiger Satz. " * 100
        chunks = chunk_text_token_based(text, source="test.pdf", page=1, chunk_id_start=50)
        for i, chunk in enumerate(chunks):
            assert chunk["metadata"]["chunk_id"] == 50 + i

    def test_custom_target_tokens(self):
        """Größeres target_tokens sollte größere Chunks erzeugen."""
        text = "Dies ist ein Testsatz. " * 50
        
        small_chunks = chunk_text_token_based(text, source="test.pdf", page=1, chunk_id_start=0, target_tokens=100)
        large_chunks = chunk_text_token_based(text, source="test.pdf", page=1, chunk_id_start=0, target_tokens=500)

        # Weniger Chunks bei größeren Targets
        assert len(large_chunks) <= len(small_chunks)


class TestChunkPagesTokenBased:
    """Tests für chunk_pages_token_based()."""

    def test_multiple_pages(self):
        """Mehrere Seiten sollten korrekt gechunkt werden."""
        pages = [
            {"text": "Seite 1 Inhalt. " * 30, "page": 1},
            {"text": "Seite 2 Inhalt. " * 30, "page": 2},
        ]
        chunks = chunk_pages_token_based(pages, source="test.pdf")
        
        assert len(chunks) > 0
        pages_set = set(c["metadata"]["page"] for c in chunks)
        assert pages_set == {1, 2}

    def test_empty_pages(self):
        """Leere pages-Liste sollte keine Chunks ergeben."""
        chunks = chunk_pages_token_based([], source="test.pdf")
        assert len(chunks) == 0
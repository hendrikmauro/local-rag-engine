"""Unit Tests — Chunking-Logik.

Testet: satz-bewusstes Splitting, Overlap, leere Texte, kurze Texte,
Metadaten-Korrektheit, Chunk-IDs.
"""

import pytest
from backend.core.chunking import chunk_text, chunk_pages


class TestChunkText:
    """Tests für chunk_text()."""

    def test_short_text_returns_single_chunk(self):
        """Ein Text kürzer als CHUNK_SIZE sollte genau einen Chunk ergeben."""
        text = "Dies ist ein kurzer Text."
        chunks = chunk_text(text, source="test.pdf", page=1, chunk_id_start=0)
        
        assert len(chunks) == 1
        assert chunks[0]["text"] == "Dies ist ein kurzer Text."
        assert chunks[0]["metadata"]["source"] == "test.pdf"
        assert chunks[0]["metadata"]["page"] == 1
        assert chunks[0]["metadata"]["chunk_id"] == 0

    def test_empty_text_returns_no_chunks(self):
        """Leerer Text sollte keine Chunks ergeben."""
        chunks = chunk_text("", source="test.pdf", page=1, chunk_id_start=0)
        assert len(chunks) == 0

    def test_whitespace_only_text_returns_no_chunks(self):
        """Text nur aus Whitespace sollte keine Chunks ergeben."""
        chunks = chunk_text("   \n\n  \t  ", source="test.pdf", page=1, chunk_id_start=0)
        assert len(chunks) == 0

    def test_long_text_produces_multiple_chunks(self):
        """Ein langer Text sollte mehrere Chunks mit Overlap erzeugen."""
        # Erzeuge Text der deutlich länger als CHUNK_SIZE (800) ist
        text = "Dies ist ein Satz. " * 100  # ~2000 Zeichen
        chunks = chunk_text(text, source="test.pdf", page=1, chunk_id_start=0)
        
        assert len(chunks) > 1
        # Jeder Chunk sollte nicht leer sein
        for chunk in chunks:
            assert len(chunk["text"]) > 0

    def test_chunk_ids_are_sequential(self):
        """Chunk-IDs sollten aufsteigend sequenziell sein."""
        text = "Dies ist ein Satz. " * 100
        chunks = chunk_text(text, source="test.pdf", page=1, chunk_id_start=42)
        
        for i, chunk in enumerate(chunks):
            assert chunk["metadata"]["chunk_id"] == 42 + i

    def test_metadata_contains_required_fields(self):
        """Jeder Chunk muss source, page, chunk_id und timestamp haben."""
        chunks = chunk_text("Test text.", source="doc.pdf", page=3, chunk_id_start=0)
        
        for chunk in chunks:
            meta = chunk["metadata"]
            assert "source" in meta
            assert "page" in meta
            assert "chunk_id" in meta
            assert "timestamp" in meta
            assert meta["source"] == "doc.pdf"
            assert meta["page"] == 3

    def test_sentence_aware_splitting(self):
        """Satz-bewusstes Splitting sollte an Satzenden splitten."""
        # Text mit klaren Satzenden konstruieren
        sentence = "Dies ist ein vollständiger Satz. "
        text = sentence * 200  # ~8400 Zeichen, mehrere Chunks bei CHUNK_SIZE=1500
        chunks = chunk_text(text, source="test.pdf", page=1, chunk_id_start=0)
        
        # Bei mehreren Chunks sollte der Split an Satzenden erfolgen
        if len(chunks) > 1:
            # Der erste Chunk sollte mit einem Satzende aufhören.
            # Nach .strip() kann das trailing Leerzeichen fehlen,
            # daher prüfen wir auf Punkt am Ende.
            first_chunk_end = chunks[0]["text"].rstrip()[-2:]
            assert first_chunk_end.endswith(".") or first_chunk_end.endswith("!") \
                or first_chunk_end.endswith("?"), \
                f"Chunk endet nicht an Satzende: '{first_chunk_end}'"

    def test_custom_chunk_id_start(self):
        """chunk_id_start sollte korrekt verwendet werden."""
        text = "Kurzer Text."
        chunks = chunk_text(text, source="test.pdf", page=1, chunk_id_start=100)
        assert chunks[0]["metadata"]["chunk_id"] == 100


class TestChunkPages:
    """Tests für chunk_pages()."""

    def test_single_page(self):
        """Eine Seite sollte korrekt gechunkt werden."""
        pages = [{"text": "Test Inhalt auf Seite 1.", "page": 1}]
        chunks = chunk_pages(pages, source="test.pdf")
        
        assert len(chunks) >= 1
        assert chunks[0]["metadata"]["source"] == "test.pdf"
        assert chunks[0]["metadata"]["page"] == 1

    def test_multiple_pages_sequential_ids(self):
        """Mehrere Seiten sollten fortlaufende Chunk-IDs haben."""
        pages = [
            {"text": "Seite 1 Inhalt. " * 60, "page": 1},
            {"text": "Seite 2 Inhalt. " * 60, "page": 2},
        ]
        chunks = chunk_pages(pages, source="test.pdf", chunk_id_start=0)
        
        # IDs sollten durchgängig sein
        all_ids = [c["metadata"]["chunk_id"] for c in chunks]
        assert all_ids == list(range(len(chunks)))
        
        # Seiten sollten in Metadaten auftauchen
        pages_in_chunks = set(c["metadata"]["page"] for c in chunks)
        assert pages_in_chunks == {1, 2}

    def test_empty_pages_list(self):
        """Leere pages-Liste sollte leere chunks-Liste ergeben."""
        chunks = chunk_pages([], source="test.pdf")
        assert len(chunks) == 0

    def test_empty_page_text(self):
        """Seiten mit leerem Text sollten übersprungen werden."""
        pages = [
            {"text": "", "page": 1},
            {"text": "Echter Inhalt.", "page": 2},
        ]
        chunks = chunk_pages(pages, source="test.pdf")
        
        # Nur die nicht-leere Seite sollte Chunks erzeugen
        assert all(c["metadata"]["page"] == 2 for c in chunks)
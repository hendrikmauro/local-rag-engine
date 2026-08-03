"""Unit Tests für Query-Engine.

Testet: build_context(), System-Prompt-Logik.
Keine LLM-Aufrufe (die werden in Integration-Tests gemacht).
"""

import pytest

from backend.core.query import build_context, SYSTEM_PROMPT


class TestBuildContext:
    """Tests für build_context()."""

    def test_single_document(self):
        """Ein einzelnes Dokument sollte korrekt formatiert werden."""
        documents = ["Das ist der Inhalt."]
        metadatas = [{"source": "test.pdf", "page": 1}]
        
        context, sources = build_context(documents, metadatas)
        
        assert "Quelle 1" in context
        assert "test.pdf" in context
        assert "Seite 1" in context
        assert "Das ist der Inhalt." in context
        assert "test.pdf S.1" in sources

    def test_multiple_documents(self):
        """Mehrere Dokumente sollten fortlaufend nummeriert werden."""
        documents = ["Inhalt 1", "Inhalt 2", "Inhalt 3"]
        metadatas = [
            {"source": "a.pdf", "page": 1},
            {"source": "b.pdf", "page": 3},
            {"source": "c.pdf", "page": 5},
        ]
        
        context, sources = build_context(documents, metadatas)
        
        assert "Quelle 1" in context
        assert "Quelle 2" in context
        assert "Quelle 3" in context
        assert "a.pdf" in context
        assert "b.pdf" in context
        assert "c.pdf" in context
        assert len(sources) == 3

    def test_empty_lists(self):
        """Leere Listen sollten leeren Kontext und leere Sources ergeben."""
        context, sources = build_context([], [])
        
        assert context == ""
        assert len(sources) == 0

    def test_same_source_different_pages(self):
        """Gleiche Datei, unterschiedliche Seiten sollten separate Sources sein."""
        documents = ["Inhalt S.1", "Inhalt S.2"]
        metadatas = [
            {"source": "same.pdf", "page": 1},
            {"source": "same.pdf", "page": 2},
        ]
        
        context, sources = build_context(documents, metadatas)
        
        assert len(sources) == 2
        assert "same.pdf S.1" in sources
        assert "same.pdf S.2" in sources


class TestSystemPrompt:
    """Tests für den System-Prompt."""

    def test_prompt_mentions_sources(self):
        """System-Prompt sollte Quellenangabe fordern."""
        assert "Quelle" in SYSTEM_PROMPT or "source" in SYSTEM_PROMPT.lower()

    def test_prompt_warns_against_hallucination(self):
        """System-Prompt sollte Halluzinationen vermeiden."""
        assert "erfinde" in SYSTEM_PROMPT.lower() or "hallucin" in SYSTEM_PROMPT.lower()

    def test_prompt_sets_role(self):
        """System-Prompt sollte die Rolle definieren."""
        assert "Analyst" in SYSTEM_PROMPT or "assistant" in SYSTEM_PROMPT.lower() or "Analyst" in SYSTEM_PROMPT
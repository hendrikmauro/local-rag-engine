"""Unit Tests — Re-Ranking.

Testet: keyword_boost, rerank, Score-Threshold, Sortierung.
"""

import pytest
from backend.core.reranking import keyword_boost, rerank, RankedChunk


class TestKeywordBoost:
    """Tests für keyword_boost()."""

    def test_no_keywords_returns_base(self):
        """Ohne signifikante Keywords sollte der Base-Score zurückgegeben werden."""
        score = keyword_boost("Was ist das?", "Some chunk text here.", 0.5)
        assert score == 0.5  # Alle Wörter < 4 Zeichen oder Stopwords

    def test_keyword_match_boosts_score(self):
        """Exakte Keyword-Matches sollten den Score erhöhen."""
        score = keyword_boost(
            "Welche Kündigungsfrist gilt im Vertrag?",
            "Die Kündigungsfrist beträgt 3 Monate zum Monatsende.",
            0.5
        )
        assert score > 0.5  # "Kündigungsfrist" matcht exakt

    def test_no_match_no_boost(self):
        """Kein Keyword-Match sollte den Score nicht verändern."""
        score = keyword_boost(
            "Welche Kündigungsfristen gelten?",
            "Das System benötigt 16 GB RAM und einen Quad-Core Prozessor.",
            0.5
        )
        assert score == 0.5

    def test_boost_capped(self):
        """Der Boost sollte auf 0.1 begrenzt sein."""
        # Sehr viele Keyword-Matches
        question = "System Sicherheit Updates Wartung Hardware Software Architektur Performance"
        chunk = "System Sicherheit Updates Wartung Hardware Software Architektur Performance Fehlertoleranz"
        score = keyword_boost(question, chunk, 0.5)
        assert score <= 0.6  # Max boost = 0.1


class TestRerank:
    """Tests für rerank()."""

    def test_basic_reranking(self):
        """Re-Ranking sollte Chunks sortiert nach Score zurückgeben."""
        documents = ["Chunk A über Hardware", "Chunk B über Kündigung", "Chunk C über Sicherheit"]
        metadatas = [
            {"source": "a.pdf", "page": 1},
            {"source": "b.pdf", "page": 2},
            {"source": "c.pdf", "page": 3},
        ]
        distances = [0.3, 0.5, 0.7]  # sim = 0.7, 0.5, 0.3

        ranked = rerank(documents, metadatas, distances, "Hardware Anforderungen", top_k=3)

        assert len(ranked) > 0
        # Höchste Similarity sollte zuerst kommen (0.7 → doc 0)
        assert ranked[0].source == "a.pdf"

    def test_threshold_filters_low_similarity(self):
        """Chunks unter dem Threshold sollten gefiltert werden."""
        documents = ["Relevant chunk", "Irrelevant chunk"]
        metadatas = [{"source": "a.pdf", "page": 1}, {"source": "b.pdf", "page": 1}]
        distances = [0.2, 0.95]  # sim = 0.8, 0.05

        ranked = rerank(documents, metadatas, distances, "test", similarity_threshold=0.5, top_k=5)

        # Nur der erste Chunk (sim=0.8) sollte über dem Threshold liegen
        assert len(ranked) == 1
        assert ranked[0].source == "a.pdf"

    def test_top_k_limits_results(self):
        """top_k sollte die Anzahl Ergebnisse begrenzen."""
        documents = [f"Chunk {i}" for i in range(10)]
        metadatas = [{"source": f"doc_{i}.pdf", "page": 1} for i in range(10)]
        distances = [0.1 * i for i in range(10)]  # Verschiedene Scores

        ranked = rerank(documents, metadatas, distances, "test", top_k=3)
        assert len(ranked) == 3

    def test_empty_input(self):
        """Leere Eingabe sollte leere Ausgabe geben."""
        ranked = rerank([], [], [], "test")
        assert len(ranked) == 0

    def test_all_below_threshold(self):
        """Wenn alle Chunks unter dem Threshold sind, sollte die Liste leer sein."""
        documents = ["Chunk 1", "Chunk 2"]
        metadatas = [{"source": "a.pdf", "page": 1}, {"source": "b.pdf", "page": 1}]
        distances = [0.99, 0.98]  # sim = 0.01, 0.02 — sehr niedrig

        ranked = rerank(documents, metadatas, distances, "test", similarity_threshold=0.5)
        assert len(ranked) == 0

    def test_ranked_chunk_has_all_fields(self):
        """Jeder RankedChunk sollte alle Felder haben."""
        documents = ["Test chunk content here"]
        metadatas = [{"source": "test.pdf", "page": 5}]
        distances = [0.3]  # sim = 0.7

        ranked = rerank(documents, metadatas, distances, "test query", top_k=1)

        assert len(ranked) == 1
        chunk = ranked[0]
        assert hasattr(chunk, "text")
        assert hasattr(chunk, "source")
        assert hasattr(chunk, "page")
        assert hasattr(chunk, "original_similarity")
        assert hasattr(chunk, "reranked_score")
        assert hasattr(chunk, "preview")
        assert chunk.source == "test.pdf"
        assert chunk.page == 5
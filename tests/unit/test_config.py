"""Unit Tests — Konfiguration.

Testet: Pfade, Konstanten, Supported Extensions.
"""

from pathlib import Path

from backend.core.config import (
    PROJECT_DIR,
    DB_PATH,
    TEST_DOCS_DIR,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    LLM_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    TOP_K,
    SUPPORTED_EXTENSIONS,
)


class TestConfig:
    """Tests für Konfigurations-Konstanten."""

    def test_project_dir_exists(self):
        """PROJECT_DIR sollte existieren."""
        assert PROJECT_DIR.exists()
        assert PROJECT_DIR.is_dir()

    def test_db_path_is_subdirectory(self):
        """DB_PATH sollte unter PROJECT_DIR liegen."""
        assert DB_PATH.parent == PROJECT_DIR

    def test_test_docs_dir_is_subdirectory(self):
        """TEST_DOCS_DIR sollte unter PROJECT_DIR liegen."""
        assert TEST_DOCS_DIR.parent == PROJECT_DIR

    def test_collection_name_is_string(self):
        """COLLECTION_NAME sollte ein nicht-leerer String sein."""
        assert isinstance(COLLECTION_NAME, str)
        assert len(COLLECTION_NAME) > 0

    def test_embedding_model_is_nomic(self):
        """EMBEDDING_MODEL sollte nomic-embed-text sein."""
        assert "nomic-embed-text" in EMBEDDING_MODEL

    def test_llm_model_is_set(self):
        """LLM_MODEL sollte gesetzt und nicht leer sein."""
        assert isinstance(LLM_MODEL, str)
        assert len(LLM_MODEL) > 0

    def test_chunk_size_positive(self):
        """CHUNK_SIZE sollte positiv sein."""
        assert CHUNK_SIZE > 0

    def test_chunk_overlap_positive_and_smaller_than_size(self):
        """CHUNK_OVERLAP sollte positiv und kleiner als CHUNK_SIZE sein."""
        assert CHUNK_OVERLAP > 0
        assert CHUNK_OVERLAP < CHUNK_SIZE

    def test_top_k_positive(self):
        """TOP_K sollte positiv sein."""
        assert TOP_K > 0

    def test_supported_extensions_contains_core_types(self):
        """SUPPORTED_EXTENSIONS sollte PDF, DOCX und TXT enthalten."""
        assert ".pdf" in SUPPORTED_EXTENSIONS
        assert ".docx" in SUPPORTED_EXTENSIONS
        assert ".txt" in SUPPORTED_EXTENSIONS
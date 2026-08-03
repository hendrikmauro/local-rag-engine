"""RAG-Prototyp — Zentrale Konfiguration.

Alle Konstanten und Einstellungen an einem Ort.
"""

import os
from pathlib import Path

# --- Pfade -------------------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
DB_PATH = PROJECT_DIR / "db"
TEST_DOCS_DIR = PROJECT_DIR / "test-docs"
COLLECTION_NAME = "documents"

# --- Modelle -----------------------------------------------------------------
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text:v1.5")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen3:14b")  # Qwen3 14B — größerer Kontext, bessere Analysen

# --- Chunking ----------------------------------------------------------------
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1500"))      # Zeichen-Target (größere Chunks für mehr Kontext pro Treffer)
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))    # Zeichen-Overlap (angepasst an CHUNK_SIZE)
TOP_K = int(os.getenv("TOP_K", "8"))              # Anzahl retrieved chunks (mehr Quellen abdecken)

# --- LLM-Optionen ------------------------------------------------------------
LLM_TEMPERATURE = 0.3
LLM_TOP_P = 0.9
LLM_NUM_CTX = int(os.getenv("LLM_NUM_CTX", "16384"))  # qwen3:14b unterstützt größeren Kontext
LLM_NUM_PREDICT = 1024

# --- Supported File Types ----------------------------------------------------
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
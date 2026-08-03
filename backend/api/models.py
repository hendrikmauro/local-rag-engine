"""API — Pydantic Models für Request/Response."""

from pydantic import BaseModel, Field

from ..core.config import TOP_K


class AskRequest(BaseModel):
    """Frage an das RAG-System."""
    question: str = Field(..., min_length=1, max_length=2000, description="Die Frage")
    top_k: int = Field(default=TOP_K, ge=1, le=20, description="Anzahl retrieved chunks")


class AskResponse(BaseModel):
    """Antwort des RAG-Systems."""
    answer: str
    sources: list[str] = []
    retrieval_time: float
    llm_time: float
    total_time: float
    retrieved_chunks: list[dict] = []


class IngestFolderRequest(BaseModel):
    """Request für Folder-Ingest."""
    folder_path: str = Field(..., description="Pfad zum Ordner mit Dokumenten")


class IngestResponse(BaseModel):
    """Ergebnis eines Ingest-Vorgangs."""
    files: list[dict] = []
    total_chunks: int
    total_files: int
    total_in_db: int
    error: str | None = None


class IngestFileResponse(BaseModel):
    """Ergebnis eines einzelnen Datei-Uploads."""
    filename: str
    chunks: int
    time: float
    error: str | None = None
    removed_previous: int = 0


class StatsResponse(BaseModel):
    """Datenbank-Statistik."""
    total_chunks: int
    documents: dict[str, int] = {}
    num_documents: int
    db_path: str
    collection_name: str


class HealthResponse(BaseModel):
    """Health-Check Antwort."""
    status: str
    ollama_connected: bool
    embedding_model: str
    llm_model: str
    db_chunks: int


class ResetResponse(BaseModel):
    """Reset-Antwort."""
    message: str
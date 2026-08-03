"""RAG-Prototyp — FastAPI Application Entry Point.

Startet den FastAPI Server mit uvicorn.

Verwendung:
    uvicorn backend.app:app --reload --port 8000
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api.routes import router

PROJECT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = PROJECT_DIR / "frontend"

app = FastAPI(
    title="RAG-Prototyp API",
    description="Local RAG system for document research",
    version="1.0.0",
)

# CORS — für lokale Entwicklung
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Lokal — in Production einschränken
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
app.include_router(router)


# Static Frontend (wird in Phase 5.3 hinzugefügt)
if (FRONTEND_DIR / "index.html").exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")


@app.get("/")
async def root():
    """Root endpoint — gibt API-Info zurück falls kein Frontend vorhanden."""
    if not (FRONTEND_DIR / "index.html").exists():
        return {
            "name": "RAG-Prototyp API",
            "version": "1.0.0",
            "docs": "/docs",
            "endpoints": ["/api/health", "/api/stats", "/api/ingest/folder",
                          "/api/ingest/file", "/api/ask", "/api/reset"],
        }
    # Wenn Frontend existiert, übernimmt StaticFiles die "/" Route
"""Integration Tests — FastAPI API Endpoints.

Testet alle API-Endpunkte mit TestClient.
Benötigt: Ollama läuft, Test-Dokumente vorhanden.
"""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from backend.app import app
from backend.core.config import TEST_DOCS_DIR
from backend.core.database import reset_db, get_stats

client = TestClient(app)


# --- Fixtures ----------------------------------------------------------------

@pytest.fixture(autouse=True)
def clean_db():
    """Vor jedem Test: DB leeren. Nach jedem Test: DB leeren."""
    reset_db()
    yield
    reset_db()


@pytest.fixture
def ensure_test_docs():
    """Stellt sicher, dass Test-Dokumente existieren."""
    pdf_path = TEST_DOCS_DIR / "technische_spezifikation.pdf"
    if not pdf_path.exists():
        pytest.skip("Test-Dokumente nicht vorhanden — generate_test_docs.py ausführen")
    return TEST_DOCS_DIR


# --- Health Tests ------------------------------------------------------------

class TestHealth:
    """Tests für /api/health."""

    def test_health_returns_200(self):
        """Health-Endpoint sollte 200 zurückgeben."""
        response = client.get("/api/health")
        assert response.status_code == 200

    def test_health_contains_status(self):
        """Health-Response sollte ein Status-Feld haben."""
        data = response = client.get("/api/health").json()
        assert "status" in data
        assert data["status"] in ["ok", "degraded"]

    def test_health_contains_ollama_info(self):
        """Health-Response sollte Ollama-Verbindungsstatus enthalten."""
        data = client.get("/api/health").json()
        assert "ollama_connected" in data
        assert isinstance(data["ollama_connected"], bool)

    def test_health_contains_model_info(self):
        """Health-Response sollte Modell-Informationen enthalten."""
        data = client.get("/api/health").json()
        assert "embedding_model" in data
        assert "llm_model" in data
        assert len(data["embedding_model"]) > 0
        assert len(data["llm_model"]) > 0


# --- Stats Tests -------------------------------------------------------------

class TestStats:
    """Tests für /api/stats."""

    def test_stats_empty_db(self):
        """Stats mit leerer DB sollte 0 Chunks zurückgeben."""
        response = client.get("/api/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["total_chunks"] == 0
        assert data["num_documents"] == 0

    def test_stats_after_ingest(self, ensure_test_docs):
        """Stats nach Ingest sollte >0 Chunks anzeigen."""
        # Ingest durchführen
        client.post("/api/ingest/folder", json={"folder_path": str(ensure_test_docs)})
        
        response = client.get("/api/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["total_chunks"] > 0
        assert data["num_documents"] > 0


# --- Ingest Tests ------------------------------------------------------------

class TestIngest:
    """Tests für /api/ingest/*."""

    def test_ingest_folder_success(self, ensure_test_docs):
        """Ingest eines gültigen Ordners sollte funktionieren."""
        response = client.post(
            "/api/ingest/folder",
            json={"folder_path": str(ensure_test_docs)}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total_files"] > 0
        assert data["total_chunks"] > 0
        assert data["total_in_db"] > 0

    def test_ingest_nonexistent_folder(self):
        """Ingest eines nicht existierenden Ordners sollte Fehler geben."""
        response = client.post(
            "/api/ingest/folder",
            json={"folder_path": "/nonexistent/path/12345"}
        )
        assert response.status_code == 200  # FastAPI gibt 200 mit error-Feld
        data = response.json()
        assert data["error"] is not None
        assert data["total_chunks"] == 0

    def test_ingest_file_pdf(self, ensure_test_docs):
        """Upload und Ingest einer PDF-Datei."""
        pdf_path = TEST_DOCS_DIR / "technische_spezifikation.pdf"
        if not pdf_path.exists():
            pytest.skip("Test-PDF nicht gefunden")

        with open(pdf_path, "rb") as f:
            response = client.post(
                "/api/ingest/file",
                files={"file": ("technische_spezifikation.pdf", f, "application/pdf")}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["chunks"] > 0
        assert data["filename"] == "technische_spezifikation.pdf"

    def test_ingest_file_unsupported_format(self, tmp_path):
        """Upload eines nicht unterstützten Formats sollte 400 geben."""
        import json as _json
        test_file = tmp_path / "test.xyz"
        test_file.write_text("test content")
        
        with open(test_file, "rb") as f:
            response = client.post(
                "/api/ingest/file",
                files={"file": ("test.xyz", f, "application/octet-stream")}
            )
        
        assert response.status_code == 400
        assert "Unsupported" in response.json()["detail"]

    def test_ingest_file_txt(self, tmp_path):
        """Upload und Ingest einer TXT-Datei."""
        txt_path = tmp_path / "test_upload.txt"
        txt_path.write_text("Dies ist ein Test-Text für den Upload-Test.", encoding="utf-8")
        
        with open(txt_path, "rb") as f:
            response = client.post(
                "/api/ingest/file",
                files={"file": ("test_upload.txt", f, "text/plain")}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["chunks"] > 0


# --- Ask Tests ---------------------------------------------------------------

class TestAsk:
    """Tests für /api/ask."""

    def test_ask_without_documents_returns_400(self):
        """Ask ohne indexierte Dokumente sollte 400 geben."""
        response = client.post("/api/ask", json={"question": "Test?"})
        assert response.status_code == 400
        assert "No documents" in response.json()["detail"]

    def test_ask_with_documents(self, ensure_test_docs):
        """Ask mit indexierten Dokumenten sollte eine Antwort geben."""
        # Erst ingest
        client.post("/api/ingest/folder", json={"folder_path": str(ensure_test_docs)})
        
        # Dann fragen
        response = client.post(
            "/api/ask",
            json={"question": "Was ist das System X-100?"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["answer"]) > 0
        assert len(data["sources"]) > 0
        assert data["total_time"] > 0
        assert data["retrieval_time"] > 0

    def test_ask_empty_question_returns_422(self):
        """Leere Frage sollte 422 (Validation Error) geben."""
        response = client.post("/api/ask", json={"question": ""})
        assert response.status_code == 422

    def test_ask_with_custom_top_k(self, ensure_test_docs):
        """Ask mit benutzerdefiniertem top_k sollte funktionieren."""
        client.post("/api/ingest/folder", json={"folder_path": str(ensure_test_docs)})
        
        response = client.post(
            "/api/ask",
            json={"question": "Welche Kündigungsfristen gelten?", "top_k": 3}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["retrieved_chunks"]) <= 3


# --- Reset & Delete Tests ----------------------------------------------------

class TestResetAndDelete:
    """Tests für /api/reset und /api/document/{filename}."""

    def test_reset_clears_database(self, ensure_test_docs):
        """Reset sollte die Datenbank leeren."""
        # Erst ingest
        client.post("/api/ingest/folder", json={"folder_path": str(ensure_test_docs)})
        assert client.get("/api/stats").json()["total_chunks"] > 0
        
        # Reset
        response = client.post("/api/reset")
        assert response.status_code == 200
        
        # Prüfen
        assert client.get("/api/stats").json()["total_chunks"] == 0

    def test_delete_document_removes_chunks(self, ensure_test_docs):
        """Delete sollte alle Chunks eines Dokuments entfernen."""
        client.post("/api/ingest/folder", json={"folder_path": str(ensure_test_docs)})
        
        stats_before = client.get("/api/stats").json()
        assert stats_before["num_documents"] > 0
        
        # Erstes Dokument aus der DB nehmen
        first_doc = list(stats_before["documents"].keys())[0]
        
        response = client.delete(f"/api/document/{first_doc}")
        assert response.status_code == 200
        
        stats_after = client.get("/api/stats").json()
        assert first_doc not in stats_after["documents"]
        assert stats_after["total_chunks"] < stats_before["total_chunks"]

    def test_delete_nonexistent_document_returns_404(self):
        """Delete eines nicht existierenden Dokuments sollte 404 geben."""
        response = client.delete("/api/document/nicht_vorhanden.pdf")
        assert response.status_code == 404


# --- Streaming Tests ---------------------------------------------------------

class TestAskStream:
    """Tests für /api/ask/stream (SSE Streaming)."""

    def test_stream_without_documents_returns_400(self):
        """Stream ohne indexierte Dokumente sollte 400 geben."""
        response = client.post("/api/ask/stream", json={"question": "Test?"})
        assert response.status_code == 400
        assert "No documents" in response.json()["detail"]

    def test_stream_returns_event_stream(self, ensure_test_docs):
        """Stream sollte text/event-stream Content-Type zurückgeben."""
        client.post("/api/ingest/folder", json={"folder_path": str(ensure_test_docs)})
        
        with client.stream("POST", "/api/ask/stream", json={"question": "Was ist System X-100?"}) as response:
            assert response.status_code == 200
            assert "text/event-stream" in response.headers.get("content-type", "")
            
            # Events sammeln
            events = []
            for line in response.iter_lines():
                if line:
                    events.append(line)
            
            # Sollte mindestens sources, token und done events haben
            event_types = [e for e in events if e.startswith("event:")]
            assert any("sources" in e for e in event_types)
            assert any("token" in e for e in event_types)
            assert any("done" in e for e in event_types)

    def test_stream_empty_question_returns_422(self):
        """Leere Frage sollte 422 geben."""
        response = client.post("/api/ask/stream", json={"question": ""})
        assert response.status_code == 422
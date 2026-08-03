"""Unit Tests — Datei-Loader.

Testet: PDF, DOCX, TXT Loading, Unsupported Formats, Error Handling.
"""

import pytest
from pathlib import Path

from backend.core.loaders import load_pdf, load_docx, load_txt, load_file, is_supported
from backend.core.config import TEST_DOCS_DIR, SUPPORTED_EXTENSIONS


class TestLoadTxt:
    """Tests für load_txt()."""

    def test_load_valid_txt(self, tmp_path):
        """Eine gültige TXT-Datei sollte geladen werden."""
        f = tmp_path / "test.txt"
        f.write_text("Dies ist ein Test-Text.\nZeile 2.", encoding="utf-8")
        
        result = load_txt(f)
        
        assert len(result) == 1
        assert "Test-Text" in result[0]["text"]
        assert result[0]["page"] == 1

    def test_load_empty_txt(self, tmp_path):
        """Eine leere TXT-Datei sollte eine leere Liste zurückgeben."""
        f = tmp_path / "empty.txt"
        f.write_text("", encoding="utf-8")
        
        result = load_txt(f)
        assert len(result) == 0

    def test_load_whitespace_only_txt(self, tmp_path):
        """Eine TXT-Datei nur mit Whitespace sollte leer zurückkommen."""
        f = tmp_path / "whitespace.txt"
        f.write_text("   \n\n  \t  ", encoding="utf-8")
        
        result = load_txt(f)
        assert len(result) == 0

    def test_load_nonexistent_txt(self, tmp_path):
        """Nicht existierende Datei sollte leere Liste zurückgeben (kein Crash)."""
        f = tmp_path / "does_not_exist.txt"
        result = load_txt(f)
        assert len(result) == 0

    def test_load_utf8_with_bom(self, tmp_path):
        """UTF-8 mit BOM sollte korrekt geladen werden."""
        f = tmp_path / "bom.txt"
        f.write_bytes(b"\xef\xbb\xbfText mit BOM")
        
        result = load_txt(f)
        assert len(result) == 1
        assert "Text mit BOM" in result[0]["text"]


class TestLoadFile:
    """Tests für load_file() Dispatcher."""

    def test_load_txt_via_dispatcher(self, tmp_path):
        """load_file sollte TXT-Dateien korrekt dispatchen."""
        f = tmp_path / "test.txt"
        f.write_text("Test Inhalt", encoding="utf-8")
        
        result = load_file(f)
        assert len(result) == 1
        assert "Test Inhalt" in result[0]["text"]

    def test_load_unsupported_format(self, tmp_path):
        """Nicht unterstützte Formate sollten leere Liste zurückgeben."""
        f = tmp_path / "test.xyz"
        f.write_text("Test", encoding="utf-8")
        
        result = load_file(f)
        assert len(result) == 0

    def test_load_pdf_via_dispatcher(self):
        """load_file sollte PDF-Dateien korrekt dispatchen (mit Test-Docs)."""
        pdf_path = TEST_DOCS_DIR / "technische_spezifikation.pdf"
        if not pdf_path.exists():
            pytest.skip("Test-PDF nicht gefunden — zuerst generate_test_docs.py ausführen")
        
        result = load_file(pdf_path)
        assert len(result) > 0
        assert all("text" in p and "page" in p for p in result)

    def test_load_docx_via_dispatcher(self):
        """load_file sollte DOCX-Dateien korrekt dispatchen (mit Test-Docs)."""
        docx_path = TEST_DOCS_DIR / "meeting_protokoll.docx"
        if not docx_path.exists():
            pytest.skip("Test-DOCX nicht gefunden — zuerst generate_test_docs.py ausführen")
        
        result = load_file(docx_path)
        assert len(result) > 0
        assert "text" in result[0]


class TestIsSupported:
    """Tests für is_supported()."""

    def test_supported_extensions(self, tmp_path):
        """Unterstützte Endungen sollten True zurückgeben."""
        for ext in SUPPORTED_EXTENSIONS:
            f = tmp_path / f"test{ext}"
            f.write_text("x", encoding="utf-8")
            assert is_supported(f) is True

    def test_unsupported_extension(self, tmp_path):
        """Nicht unterstützte Endungen sollten False zurückgeben."""
        for ext in [".xyz", ".html", ".json", ".csv", ""]:
            f = tmp_path / f"test{ext}"
            if ext:
                f.write_text("x", encoding="utf-8")
            assert is_supported(f) is False

    def test_case_insensitive(self, tmp_path):
        """Dateiendungen sollten case-insensitive geprüft werden."""
        f = tmp_path / "TEST.PDF"
        f.write_text("x", encoding="utf-8")
        assert is_supported(f) is True
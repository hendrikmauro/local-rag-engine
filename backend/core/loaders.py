"""RAG-Prototyp — Datei-Loader.

Lädt PDF, DOCX und TXT Dateien und gibt einheitliche Struktur zurück.
"""

from pathlib import Path

from pypdf import PdfReader
from docx import Document as DocxDocument

from .config import SUPPORTED_EXTENSIONS


def load_pdf(file_path: Path) -> list[dict]:
    """Lädt eine PDF-Datei und gibt Liste von {text, page} dicts zurück."""
    pages = []
    try:
        reader = PdfReader(str(file_path))
        for i, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text = text.strip()
            if text:
                pages.append({"text": text, "page": i})
    except Exception as e:
        print(f"  ⚠ Fehler beim Lesen von {file_path.name}: {e}")
    return pages


def load_docx(file_path: Path) -> list[dict]:
    """Lädt eine DOCX-Datei und gibt Liste von {text, page} dicts zurück."""
    try:
        doc = DocxDocument(str(file_path))
        full_text = "\n".join(para.text for para in doc.paragraphs if para.text.strip())
        if full_text:
            return [{"text": full_text, "page": 1}]
    except Exception as e:
        print(f"  ⚠ Fehler beim Lesen von {file_path.name}: {e}")
    return []


def load_txt(file_path: Path) -> list[dict]:
    """Lädt eine TXT-Datei und gibt Liste von {text, page} dicts zurück."""
    try:
        text = file_path.read_text(encoding="utf-8", errors="replace")
        if text.strip():
            return [{"text": text.strip(), "page": 1}]
    except Exception as e:
        print(f"  ⚠ Fehler beim Lesen von {file_path.name}: {e}")
    return []


def load_file(file_path: Path) -> list[dict]:
    """Dispatcht an den richtigen Loader basierend auf Dateiendung.
    
    Returns:
        Liste von {text, page} dicts. Leere Liste bei Fehler oder
        nicht unterstütztem Format.
    """
    ext = file_path.suffix.lower()
    loaders = {
        ".pdf": load_pdf,
        ".docx": load_docx,
        ".txt": load_txt,
        ".md": load_txt,  # Markdown als Text laden
    }
    loader = loaders.get(ext)
    if loader is None:
        print(f"  ⚠ Überspringe {file_path.name} (kein unterstütztes Format: {ext})")
        return []
    return loader(file_path)


def is_supported(file_path: Path) -> bool:
    """Prüft ob eine Datei ein unterstütztes Format hat."""
    return file_path.suffix.lower() in SUPPORTED_EXTENSIONS
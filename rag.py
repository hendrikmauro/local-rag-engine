#!/usr/bin/env python3
"""RAG-Prototyp — CLI-Tool.

Verwendet das backend.core Modul für alle Operationen.

Verwendung:
    python rag.py ingest <folder>     # Dokumente indexieren
    python rag.py ask "Frage"         # Frage stellen
    python rag.py stats               # Datenbank-Statistik
    python rag.py reset               # Datenbank zurücksetzen
"""

import argparse
import sys

from backend.core.ingest import ingest_folder, ingest_file
from backend.core.query import ask as rag_ask
from backend.core.database import get_stats, reset_db
from backend.core.config import TEST_DOCS_DIR


def cmd_ingest(folder: str):
    """Indexiert alle Dokumente aus einem Ordner."""
    result = ingest_folder(folder)
    
    if result.get("error"):
        print(f"❌ {result['error']}", file=sys.stderr)
        sys.exit(1)
    
    print(f"📁 Ingest: {result['total_files']} Datei(en)")
    print()
    
    for file_result in result["files"]:
        if "error" in file_result:
            print(f"  ⚠ {file_result['filename']}: {file_result['error']}")
        else:
            removed = file_result.get("removed_previous", 0)
            removed_str = f" (ersetzt {removed})" if removed > 0 else ""
            print(f"  📄 {file_result['filename']}: {file_result['chunks']} Chunks in {file_result['time']}s{removed_str}")
    
    print()
    print(f"✅ Fertig: {result['total_chunks']} Chunks aus {result['total_files']} Datei(en) indexiert.")
    print(f"   Gesamt in DB: {result['total_in_db']} Chunks")


def cmd_ask(question: str):
    """Beantwortet eine Frage basierend auf indexierten Dokumenten."""
    stats = get_stats()
    if stats["total_chunks"] == 0:
        print("❌ Keine Dokumente in der Datenbank. Bitte zuerst `rag.py ingest <folder>` ausführen.", file=sys.stderr)
        sys.exit(1)

    print(f"❓ Frage: {question}")
    print()

    result = rag_ask(question)

    if not result["retrieved_chunks"]:
        print("❌ Keine relevanten Dokumente gefunden.")
        return

    print(f"🔍 Top-{len(result['retrieved_chunks'])} Treffer (in {result['retrieval_time']}s):")
    for i, chunk in enumerate(result["retrieved_chunks"], 1):
        print(f"   {i}. {chunk['source']} S.{chunk['page']} (sim={chunk['similarity']}) — {chunk['preview']}")
    print()

    print("━" * 70)
    print("📋 ANTWORT:")
    print("━" * 70)
    print(result["answer"])
    print()
    print("━" * 70)
    print("📚 QUELLEN:")
    for src in result["sources"]:
        print(f"   • {src}")
    print("━" * 70)
    print(f"⏱ Gesamt: {result['total_time']}s (Retrieval: {result['retrieval_time']}s, LLM: {result['llm_time']}s)")


def cmd_stats():
    """Zeigt Datenbank-Statistiken."""
    stats = get_stats()
    
    print(f"📊 ChromaDB Statistik")
    print(f"   Pfad: {stats['db_path']}")
    print(f"   Collection: {stats['collection_name']}")
    print(f"   Chunks gesamt: {stats['total_chunks']}")
    
    if stats["total_chunks"] > 0:
        print(f"   Dokumente: {stats['num_documents']}")
        print()
        print("   Pro Datei:")
        for src, count in sorted(stats["documents"].items()):
            print(f"     {src}: {count} Chunks")


def cmd_reset():
    """Setzt die Datenbank zurück."""
    reset_db()
    print(f"🗑 ChromaDB zurückgesetzt.")


def main():
    parser = argparse.ArgumentParser(
        description="Lokaler RAG-Prototyp — Dokumentenrecherche mit KI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Beispiele:\n"
            "  python rag.py ingest test-docs/\n"
            '  python rag.py ask "Was steht in den Spezifikationen?"\n'
            "  python rag.py stats\n"
        ),
    )
    subparsers = parser.add_subparsers(dest="command", help="Verfügbare Befehle")

    p_ingest = subparsers.add_parser("ingest", help="Dokumente aus einem Ordner indexieren")
    p_ingest.add_argument("folder", help="Ordner mit PDF/DOCX/TXT-Dateien")

    p_ask = subparsers.add_parser("ask", help="Eine Frage stellen")
    p_ask.add_argument("question", help="Die Frage")

    subparsers.add_parser("stats", help="Datenbank-Statistik anzeigen")
    subparsers.add_parser("reset", help="Datenbank zurücksetzen (alle Einträge löschen)")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    if args.command == "ingest":
        cmd_ingest(args.folder)
    elif args.command == "ask":
        cmd_ask(args.question)
    elif args.command == "stats":
        cmd_stats()
    elif args.command == "reset":
        cmd_reset()


if __name__ == "__main__":
    main()
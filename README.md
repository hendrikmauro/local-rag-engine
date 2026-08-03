# Local RAG Engine — Private Document Search with Local AI

A local Retrieval-Augmented Generation (RAG) system for document indexing and search. All processing runs locally — no document leaves your machine, no cloud APIs required.

## Quick Start

### Docker Compose (recommended)

```bash
# Clone and start
docker compose up -d

# Wait for Ollama models to download (first run ~5-10 min)
# Open http://localhost:8000
```

### Manual Setup

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start Ollama and pull models
ollama pull nomic-embed-text:v1.5
ollama pull qwen3:14b

# Start the API server
uvicorn backend.app:app --reload --port 8000

# Open http://localhost:8000
```

### CLI Usage

```bash
# Index documents from a folder
python rag.py ingest demo-docs/

# Ask a question
python rag.py ask "What are the termination notice periods?"

# Database statistics
python rag.py stats

# Reset database
python rag.py reset
```

## Architecture

```
[PDF/DOCX/TXT/MD] → Ingest → Chunks → Embedding (nomic-embed-text) → ChromaDB
                                                                          ↓
[Question] → Query Embedding → ChromaDB Retrieval → Re-Ranking → LLM (Ollama) → Answer + Sources
```

**Everything runs locally. No cloud. No API keys. No data leaves your system.**

## Features

- **Multi-format ingestion**: PDF, DOCX, TXT, and Markdown files
- **Sentence-aware chunking**: Character-based and token-based (tiktoken) chunking strategies
- **Re-ranking pipeline**: Keyword boost, similarity threshold, diversity filtering, position boost
- **SSE streaming**: Server-Sent Events for real-time token streaming in the web UI
- **Web UI**: Dark-theme chat interface with drag & drop file upload
- **CLI tool**: Full-featured command-line interface
- **Docker deployment**: 3-container setup (API + Ollama + model initializer)

## Technology Stack

| Component | Technology | Version |
|-----------|------------|---------|
| Embedding | nomic-embed-text (Ollama) | v1.5 |
| Vector Database | ChromaDB | 1.5.9 |
| LLM | qwen3:14b (Qwen3 14B Q4_K_M) | — |
| Backend | FastAPI + Python | 0.139.2 / 3.12 |
| Frontend | HTML/JS (vanilla, dark theme) | — |
| Testing | pytest | 9.1.1 |
| Deployment | Docker Compose (3 containers) | — |

## Project Structure

```
rag-public/
├── backend/
│   ├── app.py                    # FastAPI entry point
│   ├── api/
│   │   ├── models.py             # Pydantic request/response models
│   │   └── routes.py             # 8 REST endpoints (+ SSE streaming)
│   └── core/
│       ├── config.py             # Central configuration
│       ├── loaders.py            # PDF/DOCX/TXT/MD loaders
│       ├── chunking.py           # Character-based chunking (sentence-aware)
│       ├── token_chunking.py     # Token-based chunking (tiktoken)
│       ├── database.py           # ChromaDB wrapper
│       ├── ingest.py             # Ingest engine
│       ├── query.py              # RAG query engine
│       └── reranking.py          # Re-ranking (keyword boost, threshold, diversity)
├── frontend/
│   └── index.html                # Dark-theme chat UI with SSE streaming
├── tests/
│   ├── unit/ (62 tests)          # Chunking, loaders, config, query, reranking
│   └── integration/ (21 tests)   # API endpoints + SSE streaming
├── demo-docs/ (8 files)          # Generic demo documents (Markdown)
├── docker-compose.yml            # 3-container deployment
├── Dockerfile                    # API container
├── requirements.txt              # Python dependencies
├── requirements-dev.txt          # Dev-only dependencies
├── .env.example                  # Environment variable template
├── .dockerignore
├── .gitignore
├── rag.py                        # CLI tool
├── LICENSE
└── README.md
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check (Ollama, DB status) |
| GET | `/api/stats` | Database statistics |
| POST | `/api/ingest/folder` | Index all supported files from a folder |
| POST | `/api/ingest/file` | Upload and index a single file |
| POST | `/api/ask` | Ask a question (non-streaming) |
| POST | `/api/ask/stream` | Ask a question (SSE streaming) |
| POST | `/api/reset` | Reset the database |
| DELETE | `/api/document/{filename}` | Remove a document from the database |

## Configuration

All settings are configurable via environment variables. See `.env.example` for available options:

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_HOST` | `http://ollama:11434` | Ollama server URL |
| `EMBEDDING_MODEL` | `nomic-embed-text:v1.5` | Embedding model name |
| `LLM_MODEL` | `qwen3:14b` | LLM model name |
| `CHUNK_SIZE` | `1500` | Chunk size in characters |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks in characters |
| `TOP_K` | `8` | Number of chunks to retrieve |
| `LLM_NUM_CTX` | `16384` | LLM context window size |

## Testing

```bash
# All tests
python -m pytest tests/ -v

# Unit tests only (no Ollama required)
python -m pytest tests/unit/ -v

# Integration tests (requires Ollama running)
python -m pytest tests/integration/ -v
```

**83 tests: 62 unit + 21 integration.**

## Performance

| Scenario | Retrieval | LLM | Total |
|----------|-----------|-----|--------|
| Contract query | 0.25s | 9.0s | 9.3s |
| Cross-document query | 0.23s | 7.8s | 8.0s |
| Streaming (first token) | 0.25s | <1s | <1s |

*Streaming dramatically reduces perceived latency — first token appears within seconds.*

## Demo Documents

The `demo-docs/` folder contains 8 generic Markdown documents for testing:
- Supplier quote
- Email correspondence
- Quarterly financial report
- Meeting minutes
- Project handbook
- Invoice
- Technical specification
- Service contract

Index them with: `python rag.py ingest demo-docs/`

## Requirements

- **Python 3.12+**
- **Ollama** running locally with models:
  - `nomic-embed-text:v1.5` (embeddings)
  - `qwen3:14b` (LLM) or any compatible model
- **Docker** (optional, for Docker Compose deployment)

## License

MIT License — see [LICENSE](LICENSE).

## Author

**hendrikmauro** — [GitHub](https://github.com/hendrikmauro)
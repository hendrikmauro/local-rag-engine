# RAG-Prototyp — Dockerfile
# Python 3.12 slim + FastAPI + Dependencies

FROM python:3.12-slim

WORKDIR /app

# System-Dependencies (minimal)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Python-Dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application Code
COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY rag.py .

# Expose API Port
EXPOSE 8000

# Health Check
HEALTHCHECK --interval=15s --timeout=10s --retries=3 --start-period=30s \
    CMD curl -f http://localhost:8000/api/health || exit 1

# Start
CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000"]
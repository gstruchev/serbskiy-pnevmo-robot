# ── Build stage ────────────────────────────────────────────────────────
FROM python:3.11-slim AS base

# Prevent Python from writing .pyc files and enable unbuffered output for logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install Tesseract OCR with all language packs
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        tesseract-ocr \
        tesseract-ocr-all \
        procps && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project source
COPY bot/ bot/
COPY handlers/ handlers/
COPY router/ router/
COPY processors/ processors/
COPY services/ services/
COPY storage/ storage/

# Create data directory for volume mount
RUN mkdir -p /app/data/logs

# Healthcheck — verify the bot process is alive
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD pgrep -f "python bot/main.py" || exit 1

CMD ["python", "bot/main.py"]

# ── Stage 1 : builder ──────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

# Installe les dépendances système minimales
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --prefix=/install --no-cache-dir -r requirements.txt

# ── Stage 2 : runner ───────────────────────────────────────────────────────────
FROM python:3.11-slim AS runner

WORKDIR /app

# Copie les dépendances compilées du builder
COPY --from=builder /install /usr/local

# Copie le code applicatif
COPY . .

# Pré-télécharge le modèle d'embedding au build pour accélérer le démarrage
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

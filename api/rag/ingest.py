"""
ingest.py — Ingestion des documents de stages dans Redis Stack
Découpe les documents en chunks, génère les embeddings et les stocke dans Redis.
"""
import os
import uuid
import json
from pathlib import Path
from typing import Optional

import redis.asyncio as aioredis
from sentence_transformers import SentenceTransformer

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")
INDEX_NAME = "rag_index"
CHUNK_SIZE = 500   # mots par chunk
CHUNK_OVERLAP = 50

_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP):
    """Découpe un texte en chunks avec overlap."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


async def get_redis():
    return await aioredis.from_url(REDIS_URL, decode_responses=True)


async def ensure_index(redis_client):
    """Crée l'index Redis si il n'existe pas."""
    try:
        await redis_client.execute_command("FT.INFO", INDEX_NAME)
    except Exception:
        await redis_client.execute_command(
            "FT.CREATE", INDEX_NAME,
            "ON", "HASH",
            "PREFIX", "1", "doc:",
            "SCHEMA",
            "text", "TEXT",
            "doc_id", "TAG",
            "chunk_id", "TAG",
        )


async def ingest_text(text: str, doc_id: Optional[str] = None) -> int:
    """Ingère un texte dans Redis et retourne le nombre de chunks indexés."""
    if doc_id is None:
        doc_id = str(uuid.uuid4())

    model = get_model()
    chunks = chunk_text(text)

    r = await get_redis()
    await ensure_index(r)

    count = 0
    for i, chunk in enumerate(chunks):
        embedding = model.encode(chunk).tolist()
        chunk_key = f"doc:{doc_id}:chunk:{i}"
        await r.hset(chunk_key, mapping={
            "text": chunk,
            "doc_id": doc_id,
            "chunk_id": str(i),
            "embedding": json.dumps(embedding),
        })
        count += 1

    await r.aclose()
    return count


async def ingest_file(filepath: str) -> int:
    """Ingère un fichier texte."""
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()
    doc_id = os.path.basename(filepath)
    return await ingest_text(text, doc_id)


async def ingest_all_documents():
    """Ingère tous les documents du dossier documents/ au démarrage."""
    docs_dir = Path(__file__).resolve().parent.parent / "documents"
    if not docs_dir.exists():
        return 0
    total = 0
    for filepath in docs_dir.glob("*.txt"):
        count = await ingest_file(str(filepath))
        total += count
    return total


async def clear_index():
    """Supprime tous les documents indexés."""
    r = await get_redis()
    keys = await r.keys("doc:*")
    if keys:
        await r.delete(*keys)
    await r.aclose()

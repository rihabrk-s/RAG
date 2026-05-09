"""
retrieval.py — Recherche sémantique dans Redis Stack
"""
import os
import json
from typing import List, Dict

import redis.asyncio as aioredis
import numpy as np
from sentence_transformers import SentenceTransformer

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")

_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def cosine_similarity(a: List[float], b: List[float]) -> float:
    a, b = np.array(a), np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-10))


async def search_documents(query: str, top_k: int = 3) -> List[Dict]:
    """Recherche sémantique : retourne les top_k chunks les plus proches."""
    model = get_model()
    query_embedding = model.encode(query).tolist()

    r = await aioredis.from_url(REDIS_URL, decode_responses=True)
    keys = await r.keys("doc:*")

    results = []
    for key in keys:
        data = await r.hgetall(key)
        if not data or "embedding" not in data:
            continue
        chunk_embedding = json.loads(data["embedding"])
        score = cosine_similarity(query_embedding, chunk_embedding)
        results.append({
            "key": key,
            "text": data.get("text", ""),
            "doc_id": data.get("doc_id", ""),
            "chunk_id": data.get("chunk_id", ""),
            "score": score,
        })

    await r.aclose()
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]

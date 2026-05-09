"""
test_health.py — Tests de santé des services RAG API et Backend.
"""
import pytest
import httpx
import os
from conftest import print_test_result

API_URL     = os.getenv("API_URL",     "http://localhost:8000")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:4000")


@pytest.mark.asyncio
async def test_rag_api_health():
    """L'API RAG FastAPI doit répondre sur /health."""
    async with httpx.AsyncClient(base_url=API_URL, timeout=30.0) as client:
        response = await client.get("/health")
    passed = response.status_code == 200
    data = response.json()
    print_test_result(
        "RAG API Health",
        f"GET {API_URL}/health",
        data,
        passed,
    )
    assert response.status_code == 200
    assert data.get("status") == "ok"
    assert "service" in data


@pytest.mark.asyncio
async def test_rag_api_docs():
    """L'API RAG doit exposer sa documentation OpenAPI."""
    async with httpx.AsyncClient(base_url=API_URL, timeout=30.0) as client:
        response = await client.get("/docs")
    passed = response.status_code == 200
    print_test_result(
        "RAG API Docs (OpenAPI)",
        f"GET {API_URL}/docs",
        f"status={response.status_code}",
        passed,
    )
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_backend_health():
    """Le backend Node.js doit répondre sur /health."""
    async with httpx.AsyncClient(base_url=BACKEND_URL, timeout=30.0) as client:
        response = await client.get("/health")
    passed = response.status_code == 200
    data = response.json()
    print_test_result(
        "Backend Node.js Health",
        f"GET {BACKEND_URL}/health",
        data,
        passed,
    )
    assert response.status_code == 200
    assert data.get("ok") is True


@pytest.mark.asyncio
async def test_backend_stages_endpoint():
    """Le backend doit exposer /api/stages (même vide)."""
    async with httpx.AsyncClient(base_url=BACKEND_URL, timeout=30.0) as client:
        response = await client.get("/api/stages")
    passed = response.status_code == 200
    data = response.json()
    print_test_result(
        "Backend /api/stages endpoint",
        f"GET {BACKEND_URL}/api/stages",
        data,
        passed,
    )
    assert response.status_code == 200
    assert "stages" in data

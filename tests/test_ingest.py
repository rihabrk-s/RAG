"""
test_ingest.py — Tests d'ingestion de documents dans la base vectorielle Redis.
"""
import pytest
import httpx
import os
from pathlib import Path
from conftest import print_test_result

API_URL = os.getenv("API_URL", "http://localhost:8000")


@pytest.mark.asyncio
async def test_ingest_text_basic():
    """Ingestion d'un texte simple doit retourner un nombre de chunks > 0."""
    text = "Le stage doit être déclaré trois semaines avant le début. La convention doit être signée."
    async with httpx.AsyncClient(base_url=API_URL, timeout=60.0) as client:
        response = await client.post("/ingest", json={"text": text, "doc_id": "test_basic"})
    passed = response.status_code == 200 and response.json().get("chunks_indexed", 0) > 0
    data = response.json()
    print_test_result(
        "Ingestion texte simple",
        f"POST /ingest | text[:60]='{text[:60]}'",
        data,
        passed,
    )
    assert response.status_code == 200
    assert data.get("status") == "success"
    assert data.get("chunks_indexed", 0) > 0


@pytest.mark.asyncio
async def test_ingest_document_from_file():
    """Ingestion via /ingest/file doit indexer le document de test."""
    test_doc_path = Path("/tests/data/test_documents.txt")
    if not test_doc_path.exists():
        pytest.skip("Fichier test_documents.txt introuvable dans /tests/data/")
    
    async with httpx.AsyncClient(base_url=API_URL, timeout=60.0) as client:
        with open(test_doc_path, "rb") as f:
            response = await client.post(
                "/ingest/file",
                files={"file": ("test_documents.txt", f, "text/plain")},
            )
    passed = response.status_code == 200
    data = response.json()
    print_test_result(
        "Ingestion via fichier",
        "POST /ingest/file | test_documents.txt",
        data,
        passed,
    )
    assert response.status_code == 200
    assert data.get("chunks_indexed", 0) > 0


@pytest.mark.asyncio
async def test_ingest_long_document():
    """Un long document doit être découpé en plusieurs chunks."""
    long_text = " ".join(["stage déclaration convention tuteur entreprise gratification"] * 100)
    async with httpx.AsyncClient(base_url=API_URL, timeout=60.0) as client:
        response = await client.post("/ingest", json={"text": long_text, "doc_id": "test_long"})
    data = response.json()
    passed = response.status_code == 200 and data.get("chunks_indexed", 0) > 1
    print_test_result(
        "Ingestion document long (chunking)",
        f"POST /ingest | {len(long_text)} caractères",
        f"chunks_indexed={data.get('chunks_indexed')}",
        passed,
    )
    assert response.status_code == 200
    assert data.get("chunks_indexed", 0) > 1


@pytest.mark.asyncio
async def test_ingest_with_custom_doc_id():
    """L'ingestion avec un doc_id personnalisé doit le préserver."""
    custom_id = "mon_doc_stage_2024"
    async with httpx.AsyncClient(base_url=API_URL, timeout=60.0) as client:
        response = await client.post(
            "/ingest",
            json={"text": "Document de test avec identifiant personnalisé.", "doc_id": custom_id},
        )
    passed = response.status_code == 200
    data = response.json()
    print_test_result(
        "Ingestion avec doc_id personnalisé",
        f"POST /ingest | doc_id='{custom_id}'",
        data,
        passed,
    )
    assert response.status_code == 200
    assert data.get("status") == "success"


@pytest.mark.asyncio
async def test_ingest_empty_text_rejected():
    """Un texte vide ne doit pas planter l'API (gestion d'erreur)."""
    async with httpx.AsyncClient(base_url=API_URL, timeout=30.0) as client:
        response = await client.post("/ingest", json={"text": ""})
    # 200 avec 0 chunk OU 422 de validation Pydantic sont acceptables
    passed = response.status_code in (200, 422)
    print_test_result(
        "Ingestion texte vide (validation)",
        "POST /ingest | text=''",
        f"status={response.status_code}",
        passed,
    )
    assert response.status_code in (200, 422)

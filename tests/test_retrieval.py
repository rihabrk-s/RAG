"""
test_retrieval.py — Tests de recherche sémantique dans la base vectorielle.
"""
import pytest
import httpx
import os
from conftest import print_test_result

API_URL = os.getenv("API_URL", "http://localhost:8000")

# Document de référence pour les tests de retrieval
STAGE_DOC = """
La déclaration de stage doit être soumise trois semaines avant le début du stage.
La convention de stage doit être signée par l'étudiant, l'entreprise et l'établissement.
La gratification minimale pour un stage de plus de deux mois est obligatoire.
Le rapport de stage doit être remis dans les quinze jours suivant la fin.
Pour les stages à l'international, une assurance rapatriement est obligatoire.
"""


@pytest.fixture(scope="module")
async def ingested_doc():
    """Ingère un document de référence avant les tests de retrieval."""
    async with httpx.AsyncClient(base_url=API_URL, timeout=60.0) as client:
        resp = await client.post(
            "/ingest",
            json={"text": STAGE_DOC, "doc_id": "test_retrieval_ref"},
        )
        assert resp.status_code == 200
    return "test_retrieval_ref"


@pytest.mark.asyncio
async def test_search_returns_results(ingested_doc):
    """Une recherche sémantique sur un sujet indexé doit retourner des résultats."""
    query = "déclaration de stage délai"
    async with httpx.AsyncClient(base_url=API_URL, timeout=30.0) as client:
        response = await client.post("/search", json={"query": query, "top_k": 3})
    data = response.json()
    passed = response.status_code == 200 and len(data.get("results", [])) > 0
    print_test_result(
        "Recherche sémantique — résultats non vides",
        f"POST /search | query='{query}'",
        f"results_count={len(data.get('results', []))}",
        passed,
    )
    assert response.status_code == 200
    assert len(data.get("results", [])) > 0


@pytest.mark.asyncio
async def test_search_result_structure(ingested_doc):
    """Chaque résultat doit avoir les champs attendus."""
    async with httpx.AsyncClient(base_url=API_URL, timeout=30.0) as client:
        response = await client.post("/search", json={"query": "convention stage", "top_k": 2})
    data = response.json()
    results = data.get("results", [])
    if results:
        first = results[0]
        passed = all(k in first for k in ("text", "score"))
        print_test_result(
            "Structure des résultats de recherche",
            "POST /search | champs: text, score",
            first,
            passed,
        )
        assert "text" in first
        assert "score" in first
        assert isinstance(first["score"], float)


@pytest.mark.asyncio
async def test_search_top_k_respected(ingested_doc):
    """Le paramètre top_k doit limiter le nombre de résultats."""
    for top_k in [1, 2, 3]:
        async with httpx.AsyncClient(base_url=API_URL, timeout=30.0) as client:
            response = await client.post(
                "/search", json={"query": "stage gratification", "top_k": top_k}
            )
        data = response.json()
        count = len(data.get("results", []))
        passed = count <= top_k
        print_test_result(
            f"top_k={top_k} respecté",
            f"POST /search | top_k={top_k}",
            f"résultats obtenus : {count}",
            passed,
        )
        assert count <= top_k


@pytest.mark.asyncio
async def test_search_relevance_ordering(ingested_doc):
    """Les résultats doivent être triés par score décroissant."""
    async with httpx.AsyncClient(base_url=API_URL, timeout=30.0) as client:
        response = await client.post("/search", json={"query": "rapport de stage délai", "top_k": 3})
    data = response.json()
    results = data.get("results", [])
    if len(results) >= 2:
        scores = [r["score"] for r in results]
        passed = all(scores[i] >= scores[i + 1] for i in range(len(scores) - 1))
        print_test_result(
            "Tri par pertinence décroissante",
            f"scores={[round(s, 3) for s in scores]}",
            "ordre décroissant vérifié" if passed else "ordre incorrect",
            passed,
        )
        assert passed, f"Scores non triés : {scores}"


@pytest.mark.asyncio
async def test_search_unknown_query(ingested_doc):
    """Une requête hors domaine doit retourner une liste (potentiellement vide ou peu pertinente)."""
    async with httpx.AsyncClient(base_url=API_URL, timeout=30.0) as client:
        response = await client.post(
            "/search", json={"query": "recette de cuisine au four", "top_k": 3}
        )
    passed = response.status_code == 200
    data = response.json()
    print_test_result(
        "Requête hors domaine (pas de crash)",
        "POST /search | query='recette de cuisine'",
        f"status={response.status_code}, results={len(data.get('results', []))}",
        passed,
    )
    assert response.status_code == 200

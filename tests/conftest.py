"""
conftest.py — Configuration globale pytest et fixtures partagées.
Tests pour la plateforme de déclaration de stages (API RAG + Backend Node.js)
"""
import os
import asyncio
import pytest
import httpx

API_URL     = os.getenv("API_URL",     "http://localhost:8000")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:4000")

TEST_DOCUMENT = """
PROCÉDURE DE DÉCLARATION DE STAGE

Les étudiants doivent soumettre leur déclaration de stage trois semaines avant le début.
Le formulaire doit inclure le nom de l'entreprise, les dates, et le nom du tuteur.
La convention de stage doit être signée par les trois parties : étudiant, entreprise, établissement.
La gratification minimale pour un stage de plus de deux mois est fixée par la loi.
Le rapport de stage est à remettre dans les quinze jours suivant la fin du stage.
L'évaluation du stage comprend le rapport écrit, la soutenance orale et l'avis du tuteur entreprise.
Pour les stages à l'international, une assurance rapatriement est obligatoire.
Les stagiaires bénéficient des mêmes protections santé et sécurité que les salariés.
"""

TEST_QUESTION = "Quand faut-il soumettre la déclaration de stage ?"


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def api_url():
    return API_URL


@pytest.fixture(scope="session")
def backend_url():
    return BACKEND_URL


@pytest.fixture(scope="session")
def test_document():
    return TEST_DOCUMENT


@pytest.fixture(scope="session")
def test_question():
    return TEST_QUESTION


@pytest.fixture(scope="session")
async def http_client():
    async with httpx.AsyncClient(base_url=API_URL, timeout=60.0) as client:
        yield client


def print_test_result(test_name: str, input_data, output_data, passed: bool):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"\n{'='*60}")
    print(f"  TEST   : {test_name}")
    print(f"  INPUT  : {str(input_data)[:200]}")
    print(f"  OUTPUT : {str(output_data)[:300]}")
    print(f"  STATUT : {status}")
    print(f"{'='*60}")

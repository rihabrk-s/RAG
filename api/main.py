"""
main.py — API FastAPI RAG pour le chatbot de déclarations de stage
Intègre : Redis Stack (base vectorielle), embeddings SentenceTransformer, LLM multi-provider
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import router
from rag.ingest import ingest_all_documents


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Au démarrage : ingère automatiquement les documents du dossier documents/."""
    print("🚀 Démarrage de l'API RAG — ingestion des documents...")
    try:
        count = await ingest_all_documents()
        print(f"✅ {count} chunks indexés dans Redis.")
    except Exception as e:
        print(f"⚠️  Ingestion automatique échouée : {e}")
    yield
    print("🛑 Arrêt de l'API RAG.")


app = FastAPI(
    title="Stage Declaration RAG API",
    description=(
        "API de chatbot RAG pour la plateforme de déclaration de stages. "
        "Combine recherche sémantique Redis Stack et génération LLM."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok", "service": "rag-api", "version": "2.0.0"}

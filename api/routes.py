from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Optional
from rag.ingest import ingest_text, ingest_file
from rag.retrieval import search_documents
from rag.generation import generate_answer

router = APIRouter()


class ChatRequest(BaseModel):
    question: str
    top_k: Optional[int] = 3


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: List[str]


class IngestRequest(BaseModel):
    text: str
    doc_id: Optional[str] = None


class SearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 3


@router.post("/ingest", summary="Ingérer un texte dans la base vectorielle")
async def ingest_text_route(request: IngestRequest):
    try:
        result = await ingest_text(request.text, request.doc_id)
        return {"status": "success", "chunks_indexed": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest/file", summary="Ingérer un fichier texte dans la base vectorielle")
async def ingest_file_route(file: UploadFile = File(...)):
    try:
        content = await file.read()
        text = content.decode("utf-8")
        result = await ingest_text(text, file.filename)
        return {"status": "success", "filename": file.filename, "chunks_indexed": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search", summary="Recherche sémantique dans la base documentaire")
async def search_route(request: SearchRequest):
    try:
        results = await search_documents(request.query, request.top_k)
        return {"query": request.query, "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat", response_model=ChatResponse, summary="Poser une question au chatbot RAG")
async def chat_route(request: ChatRequest):
    try:
        sources = await search_documents(request.question, request.top_k)
        context = "\n\n".join([s["text"] for s in sources])
        answer = await generate_answer(request.question, context)
        return ChatResponse(
            question=request.question,
            answer=answer,
            sources=[s["text"][:200] for s in sources],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/index", summary="Vider l'index vectoriel")
async def clear_index():
    try:
        from rag.ingest import clear_index
        await clear_index()
        return {"status": "success", "message": "Index vidé"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

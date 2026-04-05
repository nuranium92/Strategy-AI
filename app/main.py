import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from app.rag.chunker import get_chunks
from app.rag.embedder import embed, build_index, search
from app.rag.reranker import rerank
from app.rag.generator import generate

load_dotenv()

state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    chunks = get_chunks("app/data/strategy.doc")
    vectors = embed(chunks)
    index = build_index(vectors)
    state["chunks"] = chunks
    state["index"] = index
    print(f"RAG pipeline ready. Total chunks: {len(chunks)}")
    yield
    state.clear()


app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="frontend"), name="static")


class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    answer: str


@app.get("/")
def root():
    return FileResponse("frontend/index.html")


@app.post("/ask", response_model=QueryResponse)
def ask(request: QueryRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Sual boş ola bilməz.")

    top10 = search(request.query, state["chunks"], state["index"], top_k=10)
    top3 = rerank(request.query, top10, top_k=3)
    answer = generate(request.query, top3)

    return QueryResponse(answer=answer)
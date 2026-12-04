from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router
from app.retrieval.vector_store import ingest_all_sources


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure ChromaDB has the workspace documents indexed on startup
    ingest_all_sources()
    yield


app = FastAPI(title="Enterprise Agentic RAG API", lifespan=lifespan)
app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok"}
"""RAG Engine service — port 8084."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, UploadFile
from prometheus_client import make_asgi_app

from shared.config import get_settings
from shared.models.schemas import RAGIngestRequest, RAGQueryRequest, RAGQueryResponse
from shared.observability.logging import configure_logging
from shared.observability.tracing import instrument_fastapi
from shared.security.auth import get_current_user
from services.rag_engine.ingestion import DocumentIngestionPipeline
from services.rag_engine.retrieval import RAGEngine

configure_logging("rag-engine")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Path(get_settings().upload_dir).mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(title="RAG Engine", version="1.0.0", lifespan=lifespan)
instrument_fastapi(app, "rag-engine")
app.mount("/metrics", make_asgi_app())


@app.post("/rag/ingest")
async def ingest(req: RAGIngestRequest, user: dict = Depends(get_current_user)):
    pipeline = DocumentIngestionPipeline()
    return await pipeline.ingest(req.source_path, str(req.workflow_id) if req.workflow_id else None)


@app.post("/rag/upload")
async def upload(file: UploadFile, user: dict = Depends(get_current_user)):
    settings = get_settings()
    dest = Path(settings.upload_dir) / file.filename
    dest.write_bytes(await file.read())
    pipeline = DocumentIngestionPipeline()
    return await pipeline.ingest(str(dest))


@app.post("/rag/query", response_model=RAGQueryResponse)
async def query(req: RAGQueryRequest):
    engine = RAGEngine()
    return await engine.query(req)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8084)

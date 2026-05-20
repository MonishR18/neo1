"""Vector Search Engine — port 8085."""

from fastapi import FastAPI
from prometheus_client import make_asgi_app
from pydantic import BaseModel

from shared.ai.embeddings import get_embedding_service
from shared.observability.logging import configure_logging
from shared.observability.tracing import instrument_fastapi
from services.vector_engine.index import VectorIndex

configure_logging("vector-engine")
app = FastAPI(title="Vector Engine", version="1.0.0")
instrument_fastapi(app, "vector-engine")
app.mount("/metrics", make_asgi_app())
index = VectorIndex()


class UpsertRequest(BaseModel):
    id: str
    text: str
    metadata: dict = {}


class SearchRequest(BaseModel):
    query: str
    top_k: int = 8


@app.post("/vectors/upsert")
async def upsert(req: UpsertRequest):
    emb = (await get_embedding_service().embed([req.text]))[0]
    await index.upsert(req.id, emb, {**req.metadata, "text": req.text[:500]})
    return {"id": req.id, "status": "indexed"}


@app.post("/vectors/search")
async def search(req: SearchRequest):
    emb = (await get_embedding_service().embed([req.query]))[0]
    return await index.search(emb, top_k=req.top_k)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8085)

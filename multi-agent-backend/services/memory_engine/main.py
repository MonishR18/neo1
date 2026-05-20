"""Memory Engine service — port 8083."""

from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import Depends, FastAPI
from prometheus_client import make_asgi_app
from sqlalchemy.ext.asyncio import AsyncSession

from shared.db.session import get_db, init_db
from shared.models.schemas import MemoryCreate, MemorySearchRequest, MemorySearchResult
from shared.observability.logging import configure_logging
from shared.observability.tracing import instrument_fastapi
from shared.security.auth import get_current_user
from services.memory_engine.store import MemoryEngine

configure_logging("memory-engine")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="Memory Engine", version="1.0.0", lifespan=lifespan)
instrument_fastapi(app, "memory-engine")
app.mount("/metrics", make_asgi_app())
engine = MemoryEngine()


@app.post("/memory")
async def store_memory(
    req: MemoryCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    record = await engine.store(db, req)
    return {"id": str(record.id), "memory_type": record.memory_type}


@app.post("/memory/search", response_model=list[MemorySearchResult])
async def search_memory(req: MemorySearchRequest, db: AsyncSession = Depends(get_db)):
    return await engine.search(db, req)


@app.get("/memory/workflow/{workflow_id}/summary")
async def episodic_summary(workflow_id: UUID, db: AsyncSession = Depends(get_db)):
    summary = await engine.summarize_episodic(db, workflow_id)
    return {"summary": summary}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8083)

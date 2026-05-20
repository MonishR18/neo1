"""Observability service — metrics aggregation, audit logs — port 8089."""

from datetime import datetime, timezone
from uuid import UUID

from fastapi import Depends, FastAPI, Query
from prometheus_client import make_asgi_app
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.db.session import get_db, init_db
from shared.models.database import EventRecord, ExecutionLog
from shared.observability.logging import configure_logging
from shared.observability.tracing import instrument_fastapi

configure_logging("observability")
app = FastAPI(title="Observability Service", version="1.0.0")
instrument_fastapi(app, "observability")
app.mount("/metrics", make_asgi_app())


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/observability/events")
async def list_events(
    workflow_id: UUID | None = None,
    event_type: str | None = None,
    limit: int = Query(default=50, le=200),
    db: AsyncSession = Depends(get_db),
):
    q = select(EventRecord).order_by(EventRecord.created_at.desc()).limit(limit)
    if workflow_id:
        q = q.where(EventRecord.workflow_id == workflow_id)
    if event_type:
        q = q.where(EventRecord.event_type == event_type)
    result = await db.execute(q)
    events = result.scalars().all()
    return [
        {
            "id": str(e.id),
            "event_type": e.event_type,
            "workflow_id": str(e.workflow_id) if e.workflow_id else None,
            "trace_id": e.trace_id,
            "payload": e.payload,
            "created_at": e.created_at.isoformat(),
        }
        for e in events
    ]


@app.get("/observability/execution-logs")
async def execution_logs(
    workflow_id: UUID | None = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    q = select(ExecutionLog).order_by(ExecutionLog.created_at.desc()).limit(limit)
    if workflow_id:
        q = q.where(ExecutionLog.workflow_id == workflow_id)
    result = await db.execute(q)
    return [
        {
            "id": str(l.id),
            "level": l.level,
            "message": l.message,
            "tool_type": l.tool_type,
            "tokens_used": l.tokens_used,
            "duration_ms": l.duration_ms,
            "created_at": l.created_at.isoformat(),
        }
        for l in result.scalars().all()
    ]


@app.get("/observability/telemetry/summary")
async def telemetry_summary(workflow_id: UUID, db: AsyncSession = Depends(get_db)):
    tokens = await db.execute(
        select(func.sum(ExecutionLog.tokens_used)).where(ExecutionLog.workflow_id == workflow_id)
    )
    events_count = await db.execute(
        select(func.count(EventRecord.id)).where(EventRecord.workflow_id == workflow_id)
    )
    return {
        "workflow_id": str(workflow_id),
        "total_tokens": tokens.scalar() or 0,
        "event_count": events_count.scalar() or 0,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8089)

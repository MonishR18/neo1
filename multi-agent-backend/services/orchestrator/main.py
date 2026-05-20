"""Orchestrator service — port 8081."""

from contextlib import asynccontextmanager
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, HTTPException
from prometheus_client import make_asgi_app
from sqlalchemy.ext.asyncio import AsyncSession

from shared.db.session import get_db, init_db
from shared.events.bus import get_event_bus
from shared.models.schemas import WorkflowStartRequest
from shared.observability.logging import configure_logging
from shared.observability.tracing import instrument_fastapi
from shared.security.auth import get_current_user
from services.orchestrator.engine import OrchestrationEngine

configure_logging("orchestrator")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await get_event_bus()
    yield


app = FastAPI(title="AI Orchestrator", version="1.0.0", lifespan=lifespan)
instrument_fastapi(app, "orchestrator")
app.mount("/metrics", make_asgi_app())


@app.post("/orchestrate/start")
async def start_orchestration(
    req: WorkflowStartRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    correlation_id = str(uuid4())
    engine = OrchestrationEngine()
    try:
        result = await engine.execute_workflow(
            req.workflow_id,
            correlation_id,
            agent_roles=req.agent_roles,
        )
        return {"correlation_id": correlation_id, "status": "completed", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.get("/orchestrate/{workflow_id}/state")
async def get_orchestration_state(workflow_id: UUID, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    from shared.models.database import OrchestrationState

    result = await db.execute(
        select(OrchestrationState)
        .where(OrchestrationState.workflow_id == workflow_id)
        .order_by(OrchestrationState.created_at.desc())
        .limit(1)
    )
    state = result.scalar_one_or_none()
    if not state:
        raise HTTPException(status_code=404, detail="No orchestration state found")
    return {"phase": state.phase, "data": state.state_data, "version": state.version}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8081)

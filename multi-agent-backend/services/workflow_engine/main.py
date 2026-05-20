"""Workflow Engine service — port 8082."""

from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException
from prometheus_client import make_asgi_app
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.db.session import get_db, init_db
from shared.models.database import Task, Workflow
from shared.models.enums import WorkflowStatus
from shared.models.schemas import TaskCreate, TaskResponse, WorkflowCreate, WorkflowResponse
from shared.observability.logging import configure_logging
from shared.observability.tracing import instrument_fastapi
from shared.security.auth import get_current_user
from services.workflow_engine.dag import DAGExecutor

configure_logging("workflow-engine")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="Workflow Engine", version="1.0.0", lifespan=lifespan)
instrument_fastapi(app, "workflow-engine")
app.mount("/metrics", make_asgi_app())


@app.post("/workflows", response_model=WorkflowResponse)
async def create_workflow(
    req: WorkflowCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    workflow = Workflow(
        user_id=user["user_id"],
        name=req.name,
        description=req.description,
        goal=req.goal,
        status=WorkflowStatus.PENDING.value,
        metadata_=req.metadata,
    )
    db.add(workflow)
    await db.flush()
    return WorkflowResponse(
        id=workflow.id,
        name=workflow.name,
        description=workflow.description,
        goal=workflow.goal,
        status=WorkflowStatus(workflow.status),
        user_id=workflow.user_id,
        metadata=workflow.metadata_,
        created_at=workflow.created_at,
        updated_at=workflow.updated_at,
    )


@app.get("/workflows/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(workflow_id: UUID, db: AsyncSession = Depends(get_db)):
    workflow = await db.get(Workflow, workflow_id)
    if not workflow:
        raise HTTPException(status_code=404)
    return workflow


@app.post("/workflows/{workflow_id}/tasks", response_model=TaskResponse)
async def create_task(
    workflow_id: UUID,
    req: TaskCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    task = Task(
        workflow_id=workflow_id,
        name=req.name,
        description=req.description,
        agent_role=req.agent_role.value if req.agent_role else None,
        dependencies=req.dependencies,
        input_payload=req.input_payload,
        priority=req.priority,
    )
    db.add(task)
    await db.flush()
    return task


@app.get("/workflows/{workflow_id}/tasks", response_model=list[TaskResponse])
async def list_tasks(workflow_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.workflow_id == workflow_id))
    return result.scalars().all()


@app.post("/workflows/{workflow_id}/decompose")
async def decompose_workflow(workflow_id: UUID, db: AsyncSession = Depends(get_db)):
    workflow = await db.get(Workflow, workflow_id)
    if not workflow:
        raise HTTPException(status_code=404)
    executor = DAGExecutor()
    tasks = await executor.decompose(workflow.goal, workflow_id, db)
    return {"task_count": len(tasks), "task_ids": [str(t.id) for t in tasks]}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8082)

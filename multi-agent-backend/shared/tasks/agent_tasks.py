"""Agent execution Celery tasks."""

import asyncio
from uuid import UUID

import structlog

from shared.celery_app import celery_app
from shared.models.enums import AgentRole

logger = structlog.get_logger(__name__)


def _run_async(coro):
    return asyncio.get_event_loop().run_until_complete(coro)


@celery_app.task(bind=True, max_retries=3)
def run_agent_task(
    self,
    agent_role: str,
    task_id: str,
    workflow_id: str,
    context: dict,
) -> dict:
    from agents.runtime import AgentRuntime

    runtime = AgentRuntime()
    role = AgentRole(agent_role)
    result = _run_async(
        runtime.execute(
            role=role,
            task_id=UUID(task_id),
            workflow_id=UUID(workflow_id),
            context=context,
        )
    )
    return result

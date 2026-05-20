"""Distributed workflow Celery tasks."""

import asyncio
from uuid import UUID

import structlog

from shared.celery_app import celery_app

logger = structlog.get_logger(__name__)


def _run_async(coro):
    return asyncio.get_event_loop().run_until_complete(coro)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=10)
def execute_workflow_task(self, workflow_id: str, correlation_id: str) -> dict:
    """Execute workflow via orchestrator (distributed worker)."""
    logger.info("celery.workflow_execute", workflow_id=workflow_id)
    try:
        from services.orchestrator.engine import OrchestrationEngine

        engine = OrchestrationEngine()
        result = _run_async(
            engine.execute_workflow(UUID(workflow_id), correlation_id)
        )
        return {"status": "completed", "result": result}
    except Exception as exc:
        logger.error("celery.workflow_failed", error=str(exc))
        raise self.retry(exc=exc) from exc


@celery_app.task(bind=True, max_retries=5)
def execute_task_node(self, task_id: str, workflow_id: str) -> dict:
    """Execute a single DAG task node."""
    logger.info("celery.task_execute", task_id=task_id)
    try:
        from services.workflow_engine.dag import DAGExecutor

        executor = DAGExecutor()
        return _run_async(executor.execute_node(UUID(task_id), UUID(workflow_id)))
    except Exception as exc:
        raise self.retry(exc=exc) from exc

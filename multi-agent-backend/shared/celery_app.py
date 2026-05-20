"""Celery distributed task scheduler."""

from celery import Celery

from shared.config import get_settings

settings = get_settings()

celery_app = Celery(
    "maara",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "shared.tasks.workflow_tasks",
        "shared.tasks.agent_tasks",
        "shared.tasks.rag_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_default_queue="default",
    task_routes={
        "shared.tasks.workflow_tasks.*": {"queue": "workflow"},
        "shared.tasks.agent_tasks.*": {"queue": "agents"},
        "shared.tasks.rag_tasks.*": {"queue": "rag"},
    },
)

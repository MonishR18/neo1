"""RAG ingestion Celery tasks."""

import asyncio

from shared.celery_app import celery_app


def _run_async(coro):
    return asyncio.get_event_loop().run_until_complete(coro)


@celery_app.task(bind=True, max_retries=2)
def ingest_document_task(self, source_path: str, workflow_id: str | None = None) -> dict:
    from services.rag_engine.ingestion import DocumentIngestionPipeline

    pipeline = DocumentIngestionPipeline()
    result = _run_async(pipeline.ingest(source_path, workflow_id))
    return result

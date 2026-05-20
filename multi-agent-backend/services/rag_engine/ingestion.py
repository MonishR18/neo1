"""RAG ingestion pipeline — PDF, DOCX, TXT, MD, CSV, JSON."""

import json
from pathlib import Path
from typing import Any
from uuid import uuid4

import structlog
from pypdf import PdfReader

from shared.ai.embeddings import get_embedding_service
from shared.config import get_settings
from services.vector_engine.index import VectorIndex

logger = structlog.get_logger(__name__)

SUPPORTED = {".pdf", ".docx", ".txt", ".md", ".csv", ".json"}


class DocumentIngestionPipeline:
    def __init__(self) -> None:
        settings = get_settings()
        self._chunk_size = settings.chunk_size
        self._overlap = settings.chunk_overlap
        self._embeddings = get_embedding_service()
        self._vector = VectorIndex(index_name="rag")

    async def ingest(self, source_path: str, workflow_id: str | None = None) -> dict[str, Any]:
        path = Path(source_path)
        if not path.exists():
            raise FileNotFoundError(source_path)
        suffix = path.suffix.lower()
        if suffix not in SUPPORTED:
            raise ValueError(f"Unsupported format: {suffix}")

        text = await self._extract(path, suffix)
        chunks = self._chunk(text)
        citations: list[dict] = []

        for i, chunk in enumerate(chunks):
            chunk_id = str(uuid4())
            embedding = (await self._embeddings.embed([chunk]))[0]
            await self._vector.upsert(
                chunk_id,
                embedding,
                {
                    "source": str(path),
                    "chunk_index": i,
                    "workflow_id": workflow_id,
                    "content_preview": chunk[:200],
                },
            )
            citations.append(
                {"chunk_id": chunk_id, "source": str(path), "index": i, "preview": chunk[:100]}
            )

        logger.info("rag.ingested", source=str(path), chunks=len(chunks))
        return {"source": str(path), "chunk_count": len(chunks), "citations": citations}

    async def _extract(self, path: Path, suffix: str) -> str:
        if suffix == ".pdf":
            reader = PdfReader(str(path))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        if suffix == ".docx":
            from docx import Document

            doc = Document(str(path))
            return "\n".join(p.text for p in doc.paragraphs)
        if suffix == ".csv":
            import pandas as pd

            return pd.read_csv(path).to_string()
        if suffix == ".json":
            return json.dumps(json.loads(path.read_text()), indent=2)
        return path.read_text(encoding="utf-8", errors="replace")

    def _chunk(self, text: str) -> list[str]:
        chunks = []
        start = 0
        while start < len(text):
            end = start + self._chunk_size
            chunks.append(text[start:end])
            start = end - self._overlap
        return chunks if chunks else [text]

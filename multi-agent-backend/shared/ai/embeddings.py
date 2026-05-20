"""Embedding service for vector search and RAG."""

import hashlib
from typing import Any

import httpx
import numpy as np
import structlog

from shared.config import get_settings

logger = structlog.get_logger(__name__)


class EmbeddingService:
    def __init__(self, model: str | None = None) -> None:
        settings = get_settings()
        self._model = model or settings.default_embedding_model
        self._openai_key = (
            settings.openai_api_key.get_secret_value() if settings.openai_api_key else None
        )
        self._base = settings.openai_base_url

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        if self._openai_key:
            return await self._openai_embed(texts)
        return [self._hash_embed(t) for t in texts]

    async def _openai_embed(self, texts: list[str]) -> list[list[float]]:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{self._base}/embeddings",
                headers={"Authorization": f"Bearer {self._openai_key}"},
                json={"model": self._model, "input": texts},
            )
            resp.raise_for_status()
            data = resp.json()
            return [item["embedding"] for item in sorted(data["data"], key=lambda x: x["index"])]

    def _hash_embed(self, text: str, dim: int = 384) -> list[float]:
        """Deterministic fallback embedding when no API key is configured."""
        digest = hashlib.sha256(text.encode()).digest()
        rng = np.random.default_rng(int.from_bytes(digest[:8], "big"))
        vec = rng.standard_normal(dim).astype(np.float32)
        vec /= np.linalg.norm(vec) + 1e-9
        return vec.tolist()

    def cosine_similarity(self, a: list[float], b: list[float]) -> float:
        va, vb = np.array(a), np.array(b)
        return float(np.dot(va, vb) / (np.linalg.norm(va) * np.linalg.norm(vb) + 1e-9))


_embedding_service: EmbeddingService | None = None


def get_embedding_service() -> EmbeddingService:
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service

"""Vector search engine — FAISS + pgvector hybrid."""

import json
import os
from pathlib import Path
from typing import Any

import faiss
import numpy as np
import structlog

logger = structlog.get_logger(__name__)

INDEX_DIR = Path("./data/faiss_indices")
INDEX_DIR.mkdir(parents=True, exist_ok=True)


class VectorIndex:
    """FAISS-backed vector index with in-memory fallback."""

    def __init__(self, dim: int = 384, index_name: str = "maara_default") -> None:
        self._dim = dim
        self._name = index_name
        self._path = INDEX_DIR / f"{index_name}.index"
        self._meta_path = INDEX_DIR / f"{index_name}_meta.json"
        self._index: faiss.IndexFlatIP | None = None
        self._ids: list[str] = []
        self._metadata: dict[str, dict] = {}
        self._load_or_create()

    def _load_or_create(self) -> None:
        if self._path.exists():
            self._index = faiss.read_index(str(self._path))
            if self._meta_path.exists():
                meta = json.loads(self._meta_path.read_text())
                self._ids = meta.get("ids", [])
                self._metadata = meta.get("metadata", {})
        else:
            self._index = faiss.IndexFlatIP(self._dim)

    def _save(self) -> None:
        if self._index:
            faiss.write_index(self._index, str(self._path))
            self._meta_path.write_text(
                json.dumps({"ids": self._ids, "metadata": self._metadata})
            )

    async def upsert(self, doc_id: str, embedding: list[float], metadata: dict[str, Any]) -> None:
        vec = np.array([embedding], dtype=np.float32)
        faiss.normalize_L2(vec)
        if doc_id in self._ids:
            idx = self._ids.index(doc_id)
            self._index.remove_ids(np.array([idx]))
            self._ids.pop(idx)
        self._index.add(vec)
        self._ids.append(doc_id)
        self._metadata[doc_id] = metadata
        self._save()

    async def search(self, query_embedding: list[float], top_k: int = 8) -> list[dict]:
        if self._index.ntotal == 0:
            return []
        vec = np.array([query_embedding], dtype=np.float32)
        faiss.normalize_L2(vec)
        k = min(top_k, self._index.ntotal)
        scores, indices = self._index.search(vec, k)
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self._ids):
                continue
            doc_id = self._ids[idx]
            results.append(
                {
                    "id": doc_id,
                    "score": float(score),
                    "metadata": self._metadata.get(doc_id, {}),
                }
            )
        return results

    async def delete(self, doc_id: str) -> bool:
        if doc_id not in self._ids:
            return False
        idx = self._ids.index(doc_id)
        self._index.remove_ids(np.array([idx]))
        self._ids.pop(idx)
        self._metadata.pop(doc_id, None)
        self._save()
        return True

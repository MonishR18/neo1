"""RAG retrieval with contextual augmentation and citations."""

from typing import Any

from shared.ai.embeddings import get_embedding_service
from shared.ai.llm_provider import get_llm_provider
from shared.config import get_settings
from shared.models.schemas import RAGQueryRequest, RAGQueryResponse
from services.vector_engine.index import VectorIndex


class RAGEngine:
    def __init__(self) -> None:
        self._vector = VectorIndex(index_name="rag")
        self._embeddings = get_embedding_service()
        self._llm = get_llm_provider()
        self._settings = get_settings()

    async def query(self, req: RAGQueryRequest) -> RAGQueryResponse:
        embedding = (await self._embeddings.embed([req.query]))[0]
        hits = await self._vector.search(embedding, top_k=req.top_k)

        chunks = []
        context_parts = []
        for hit in hits:
            meta = hit.get("metadata", {})
            preview = meta.get("content_preview", meta.get("text", ""))
            chunks.append({"id": hit["id"], "score": hit["score"], "content": preview})
            context_parts.append(f"[{hit['id'][:8]}] {preview}")

        context = "\n\n".join(context_parts)
        messages = [
            {
                "role": "system",
                "content": "Answer using only the provided context. Cite chunk IDs. Say if insufficient context.",
            },
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {req.query}"},
        ]
        answer = await self._llm.complete(messages, temperature=0.3)

        citations = (
            [{"chunk_id": c["id"], "source": c.get("content", "")[:100]} for c in chunks]
            if req.include_citations
            else []
        )
        return RAGQueryResponse(answer=answer, chunks=chunks, citations=citations)

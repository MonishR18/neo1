"""Semantic memory engine — episodic, semantic, long-term."""

import time
from uuid import UUID, uuid4

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.ai.embeddings import get_embedding_service
from shared.events.bus import get_event_bus
from shared.events.schemas import DomainEvent
from shared.models.database import MemoryRecord
from shared.models.enums import MemoryType
from shared.models.schemas import MemoryCreate, MemorySearchRequest, MemorySearchResult
from shared.observability.metrics import memory_retrieval_latency
from shared.redis_client import RedisKeys, get_redis
from services.vector_engine.index import VectorIndex

logger = structlog.get_logger(__name__)


class MemoryEngine:
    def __init__(self) -> None:
        self._embeddings = get_embedding_service()
        self._vector = VectorIndex()

    async def store(self, session: AsyncSession, data: MemoryCreate) -> MemoryRecord:
        embedding = data.embedding
        if not embedding:
            embedding = (await self._embeddings.embed([data.content]))[0]

        memory_id = uuid4()
        await self._vector.upsert(str(memory_id), embedding, {"content": data.content[:500]})

        record = MemoryRecord(
            id=memory_id,
            workflow_id=data.workflow_id,
            agent_id=data.agent_id,
            memory_type=data.memory_type.value,
            content=data.content,
            summary=data.content[:256],
            metadata_=data.metadata,
            embedding_id=str(memory_id),
            importance_score=0.7,
        )
        session.add(record)

        redis = await get_redis()
        await redis.set(RedisKeys.MEMORY_CACHE.format(memory_id=str(memory_id)), data.content[:1000], ex=3600)

        bus = await get_event_bus()
        await bus.publish(
            DomainEvent.memory_updated(
                memory_id,
                data.workflow_id,
                str(data.workflow_id or memory_id),
                data.memory_type.value,
            )
        )
        return record

    async def search(
        self, session: AsyncSession, req: MemorySearchRequest
    ) -> list[MemorySearchResult]:
        start = time.perf_counter()
        query_embedding = (await self._embeddings.embed([req.query]))[0]
        vector_hits = await self._vector.search(query_embedding, top_k=req.top_k)

        results: list[MemorySearchResult] = []
        for hit in vector_hits:
            if hit["score"] < req.min_score:
                continue
            mem_id = UUID(hit["id"])
            record = await session.get(MemoryRecord, mem_id)
            if not record:
                continue
            if req.memory_types and record.memory_type not in [m.value for m in req.memory_types]:
                continue
            if req.workflow_id and record.workflow_id != req.workflow_id:
                continue
            record.access_count += 1
            results.append(
                MemorySearchResult(
                    id=record.id,
                    content=record.content,
                    memory_type=MemoryType(record.memory_type),
                    score=hit["score"],
                    metadata=record.metadata_,
                )
            )

        memory_retrieval_latency.labels(memory_type="semantic").observe(time.perf_counter() - start)
        return results

    async def summarize_episodic(self, session: AsyncSession, workflow_id: UUID) -> str:
        result = await session.execute(
            select(MemoryRecord)
            .where(MemoryRecord.workflow_id == workflow_id)
            .where(MemoryRecord.memory_type == MemoryType.EPISODIC.value)
            .order_by(MemoryRecord.created_at.desc())
            .limit(20)
        )
        memories = result.scalars().all()
        if not memories:
            return ""
        combined = "\n".join(m.content[:200] for m in memories)
        from shared.ai.llm_provider import get_llm_provider

        llm = get_llm_provider()
        return await llm.complete(
            [
                {"role": "system", "content": "Summarize episodic memories concisely."},
                {"role": "user", "content": combined},
            ],
            max_tokens=512,
        )

"""NATS JetStream event bus — typed, replayable, schema-validated."""

import json
from typing import Any, Callable, Awaitable

import structlog
from nats.aio.client import Client as NATS
from nats.js.api import RetentionPolicy, StorageType, StreamConfig
from nats.js.client import JetStreamContext

from shared.config import get_settings
from shared.events.schemas import EventEnvelope
from shared.models.enums import EventType

logger = structlog.get_logger(__name__)

EventHandler = Callable[[EventEnvelope], Awaitable[None]]


class EventBus:
    """Distributed event bus backed by NATS JetStream."""

    def __init__(self) -> None:
        self._nc: NATS | None = None
        self._js: JetStreamContext | None = None
        self._handlers: dict[EventType, list[EventHandler]] = {}
        self._sequence = 0

    async def connect(self) -> None:
        settings = get_settings()
        self._nc = NATS()
        await self._nc.connect(settings.nats_url, connect_timeout=3)
        self._js = self._nc.jetstream()
        await self._ensure_stream(settings.nats_stream)
        logger.info("event_bus.connected", url=settings.nats_url)

    async def _ensure_stream(self, stream_name: str) -> None:
        assert self._js is not None
        try:
            await self._js.stream_info(stream_name)
        except Exception:
            await self._js.add_stream(
                StreamConfig(
                    name=stream_name,
                    subjects=["maara.events.>"],
                    retention=RetentionPolicy.LIMITS,
                    storage=StorageType.FILE,
                    max_age=72 * 3600,
                    duplicate_window=120,
                )
            )
            logger.info("event_bus.stream_created", stream=stream_name)

    def subscribe(self, event_type: EventType, handler: EventHandler) -> None:
        self._handlers.setdefault(event_type, []).append(handler)

    async def publish(self, event: EventEnvelope) -> None:
        if self._js is None:
            raise RuntimeError("EventBus not connected")
        self._sequence += 1
        event.sequence = self._sequence
        subject = event.subject()
        ack = await self._js.publish(subject, event.to_nats_bytes())
        logger.debug(
            "event_bus.published",
            event_type=event.event_type.value,
            seq=event.sequence,
            stream_seq=ack.seq,
        )
        for handler in self._handlers.get(event.event_type, []):
            await handler(event)

    async def replay(
        self,
        event_type: EventType | None = None,
        workflow_id: str | None = None,
        limit: int = 100,
    ) -> list[EventEnvelope]:
        if self._js is None:
            raise RuntimeError("EventBus not connected")
        settings = get_settings()
        subject = f"maara.events.{event_type.value}" if event_type else "maara.events.>"
        events: list[EventEnvelope] = []
        consumer = await self._js.pull_subscribe(subject, durable="maara-replay")
        try:
            msgs = await consumer.fetch(limit, timeout=2)
            for msg in msgs:
                data = json.loads(msg.data.decode())
                if workflow_id and str(data.get("workflow_id")) != workflow_id:
                    await msg.ack()
                    continue
                events.append(EventEnvelope.model_validate(data))
                await msg.ack()
        except Exception:
            pass
        return events

    async def close(self) -> None:
        if self._nc:
            await self._nc.close()


_event_bus: EventBus | None = None


class InMemoryEventBus(EventBus):
    """Fallback when NATS is unavailable (local dev without Docker)."""

    async def connect(self) -> None:
        self._js = True  # type: ignore[assignment]
        logger.warning("event_bus.in_memory_fallback")

    async def publish(self, event: EventEnvelope) -> None:
        self._sequence += 1
        event.sequence = self._sequence
        logger.debug("event_bus.in_memory_publish", event_type=event.event_type.value)
        for handler in self._handlers.get(event.event_type, []):
            await handler(event)

    async def replay(self, *args, **kwargs) -> list[EventEnvelope]:
        return []


async def get_event_bus() -> EventBus:
    global _event_bus
    if _event_bus is None:
        try:
            _event_bus = EventBus()
            await _event_bus.connect()
        except Exception as exc:
            logger.warning("event_bus.nats_failed", error=str(exc))
            _event_bus = InMemoryEventBus()
            await _event_bus.connect()
    return _event_bus

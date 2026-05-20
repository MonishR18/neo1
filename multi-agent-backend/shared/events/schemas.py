"""Typed, schema-validated domain events."""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from shared.models.enums import EventType


class EventEnvelope(BaseModel):
    """Replayable event envelope with traceability."""

    id: UUID = Field(default_factory=uuid4)
    event_type: EventType
    correlation_id: str
    trace_id: str | None = None
    workflow_id: UUID | None = None
    task_id: UUID | None = None
    agent_id: UUID | None = None
    payload: dict[str, Any] = Field(default_factory=dict)
    schema_version: str = "1.0"
    sequence: int = 0
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source_service: str = "unknown"

    def subject(self) -> str:
        return f"maara.events.{self.event_type.value}"

    def to_nats_bytes(self) -> bytes:
        return self.model_dump_json().encode()


class DomainEvent:
    """Factory for typed domain events."""

    @staticmethod
    def workflow_started(
        workflow_id: UUID,
        correlation_id: str,
        goal: str,
        trace_id: str | None = None,
        source: str = "orchestrator",
    ) -> EventEnvelope:
        return EventEnvelope(
            event_type=EventType.WORKFLOW_STARTED,
            correlation_id=correlation_id,
            trace_id=trace_id,
            workflow_id=workflow_id,
            payload={"goal": goal},
            source_service=source,
        )

    @staticmethod
    def workflow_completed(
        workflow_id: UUID,
        correlation_id: str,
        result: dict[str, Any],
        trace_id: str | None = None,
        source: str = "orchestrator",
    ) -> EventEnvelope:
        return EventEnvelope(
            event_type=EventType.WORKFLOW_COMPLETED,
            correlation_id=correlation_id,
            trace_id=trace_id,
            workflow_id=workflow_id,
            payload={"result": result},
            source_service=source,
        )

    @staticmethod
    def task_created(
        task_id: UUID,
        workflow_id: UUID,
        correlation_id: str,
        name: str,
        trace_id: str | None = None,
        source: str = "workflow-engine",
    ) -> EventEnvelope:
        return EventEnvelope(
            event_type=EventType.TASK_CREATED,
            correlation_id=correlation_id,
            trace_id=trace_id,
            workflow_id=workflow_id,
            task_id=task_id,
            payload={"name": name},
            source_service=source,
        )

    @staticmethod
    def task_assigned(
        task_id: UUID,
        workflow_id: UUID,
        agent_id: UUID,
        agent_role: str,
        correlation_id: str,
        trace_id: str | None = None,
        source: str = "orchestrator",
    ) -> EventEnvelope:
        return EventEnvelope(
            event_type=EventType.TASK_ASSIGNED,
            correlation_id=correlation_id,
            trace_id=trace_id,
            workflow_id=workflow_id,
            task_id=task_id,
            agent_id=agent_id,
            payload={"agent_role": agent_role},
            source_service=source,
        )

    @staticmethod
    def task_completed(
        task_id: UUID,
        workflow_id: UUID,
        correlation_id: str,
        output: dict[str, Any],
        trace_id: str | None = None,
        source: str = "orchestrator",
    ) -> EventEnvelope:
        return EventEnvelope(
            event_type=EventType.TASK_COMPLETED,
            correlation_id=correlation_id,
            trace_id=trace_id,
            workflow_id=workflow_id,
            task_id=task_id,
            payload={"output": output},
            source_service=source,
        )

    @staticmethod
    def agent_reasoning(
        agent_id: UUID,
        workflow_id: UUID,
        correlation_id: str,
        reasoning: str,
        trace_id: str | None = None,
        source: str = "agent-runtime",
    ) -> EventEnvelope:
        return EventEnvelope(
            event_type=EventType.AGENT_REASONING,
            correlation_id=correlation_id,
            trace_id=trace_id,
            workflow_id=workflow_id,
            agent_id=agent_id,
            payload={"reasoning": reasoning},
            source_service=source,
        )

    @staticmethod
    def memory_updated(
        memory_id: UUID,
        workflow_id: UUID | None,
        correlation_id: str,
        memory_type: str,
        trace_id: str | None = None,
        source: str = "memory-engine",
    ) -> EventEnvelope:
        return EventEnvelope(
            event_type=EventType.MEMORY_UPDATED,
            correlation_id=correlation_id,
            trace_id=trace_id,
            workflow_id=workflow_id,
            payload={"memory_id": str(memory_id), "memory_type": memory_type},
            source_service=source,
        )

    @staticmethod
    def tool_executed(
        execution_id: UUID,
        tool_type: str,
        success: bool,
        correlation_id: str,
        workflow_id: UUID | None = None,
        trace_id: str | None = None,
        source: str = "tool-executor",
    ) -> EventEnvelope:
        return EventEnvelope(
            event_type=EventType.TOOL_EXECUTED,
            correlation_id=correlation_id,
            trace_id=trace_id,
            workflow_id=workflow_id,
            payload={
                "execution_id": str(execution_id),
                "tool_type": tool_type,
                "success": success,
            },
            source_service=source,
        )

    @staticmethod
    def reflection_generated(
        workflow_id: UUID,
        correlation_id: str,
        score: float,
        approved: bool,
        trace_id: str | None = None,
        source: str = "reflection-engine",
    ) -> EventEnvelope:
        return EventEnvelope(
            event_type=EventType.REFLECTION_GENERATED,
            correlation_id=correlation_id,
            trace_id=trace_id,
            workflow_id=workflow_id,
            payload={"score": score, "approved": approved},
            source_service=source,
        )

    @staticmethod
    def orchestration_failed(
        workflow_id: UUID,
        correlation_id: str,
        error: str,
        phase: str,
        trace_id: str | None = None,
        source: str = "orchestrator",
    ) -> EventEnvelope:
        return EventEnvelope(
            event_type=EventType.ORCHESTRATION_FAILED,
            correlation_id=correlation_id,
            trace_id=trace_id,
            workflow_id=workflow_id,
            payload={"error": error, "phase": phase},
            source_service=source,
        )

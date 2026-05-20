"""Base agent — autonomous reasoning, memory, tools, reflection, events."""

from abc import ABC, abstractmethod
from typing import Any
from uuid import UUID, uuid4

import structlog

from shared.ai.llm_provider import get_llm_provider
from shared.events.bus import get_event_bus
from shared.events.schemas import DomainEvent
from shared.models.enums import AgentRole, AgentStatus
from shared.observability.metrics import agent_executions_total, token_usage_total
from shared.security.prompt_guard import PromptGuard

logger = structlog.get_logger(__name__)


class BaseAgent(ABC):
    role: AgentRole
    system_prompt: str

    def __init__(self, agent_id: UUID | None = None) -> None:
        self.agent_id = agent_id or uuid4()
        self._llm = get_llm_provider()
        self._guard = PromptGuard()
        self._status = AgentStatus.IDLE

    @abstractmethod
    def build_prompt(self, context: dict[str, Any]) -> list[dict[str, str]]:
        ...

    async def reason(self, context: dict[str, Any], correlation_id: str) -> dict[str, Any]:
        self._status = AgentStatus.REASONING
        messages = self.build_prompt(context)
        sanitized_msgs = []
        for m in messages:
            content, warnings = self._guard.sanitize(m["content"])
            if warnings:
                logger.warning("prompt_guard.warnings", role=self.role.value, warnings=warnings)
            sanitized_msgs.append({"role": m["role"], "content": content})

        bus = await get_event_bus()
        workflow_id = context.get("workflow_id")
        if workflow_id:
            await bus.publish(
                DomainEvent.agent_reasoning(
                    self.agent_id,
                    UUID(str(workflow_id)),
                    correlation_id,
                    f"{self.role.value} reasoning started",
                )
            )

        output = await self._llm.complete(sanitized_msgs, temperature=0.4)
        token_usage_total.labels(provider="default", agent_role=self.role.value).inc(
            len(output.split())
        )
        agent_executions_total.labels(agent_role=self.role.value, status="success").inc()
        self._status = AgentStatus.IDLE
        return {"output": output, "agent_id": str(self.agent_id), "role": self.role.value}

    async def execute_with_tools(
        self,
        context: dict[str, Any],
        correlation_id: str,
        tools: list[str] | None = None,
    ) -> dict[str, Any]:
        self._status = AgentStatus.EXECUTING
        result = await self.reason(context, correlation_id)
        if tools:
            from services.tool_executor.sandbox import ToolSandbox

            sandbox = ToolSandbox()
            for tool in tools:
                tool_result = await sandbox.execute(
                    tool_type=tool,
                    payload=context.get("tool_payload", {}),
                    agent_id=self.agent_id,
                    workflow_id=UUID(str(context["workflow_id"]))
                    if context.get("workflow_id")
                    else None,
                )
                result.setdefault("tool_results", []).append(tool_result)
        self._status = AgentStatus.IDLE
        return result

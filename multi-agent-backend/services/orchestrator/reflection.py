"""Reflection & critique engine — recursive self-improvement loops."""

from uuid import UUID

import structlog

from agents.critic_agent.agent import CriticAgent
from shared.config import get_settings
from shared.events.bus import get_event_bus
from shared.events.schemas import DomainEvent
from shared.models.enums import AgentRole
from shared.models.schemas import ReflectionRequest, ReflectionResponse

logger = structlog.get_logger(__name__)


class ReflectionEngine:
    async def evaluate(
        self,
        workflow_id: UUID,
        content: str,
        agent_role: AgentRole,
        correlation_id: str,
        iteration: int = 1,
    ) -> ReflectionResponse:
        settings = get_settings()
        critic = CriticAgent()
        result = await critic.reason(
            {"content": content, "workflow_id": str(workflow_id)},
            correlation_id,
        )
        output = result.get("output", "")
        score = self._extract_score(output)
        hallucination = any(
            w in output.lower() for w in ("hallucination", "fabricated", "unverified claim")
        )
        approved = score >= settings.reflection_quality_threshold and not hallucination
        should_retry = not approved and iteration < settings.reflection_max_iterations

        response = ReflectionResponse(
            approved=approved,
            score=score,
            critique=output[:2000],
            suggestions=self._extract_suggestions(output),
            hallucination_detected=hallucination,
            should_retry=should_retry,
        )

        bus = await get_event_bus()
        await bus.publish(
            DomainEvent.reflection_generated(
                workflow_id, correlation_id, score, approved
            )
        )
        return response

    def _extract_score(self, text: str) -> float:
        import re

        match = re.search(r"score[:\s]+([0-9.]+)", text, re.IGNORECASE)
        if match:
            val = float(match.group(1))
            return val if val <= 1 else val / 10
        return 0.7 if "approve" in text.lower() else 0.5

    def _extract_suggestions(self, text: str) -> list[str]:
        lines = [l.strip("- ").strip() for l in text.split("\n") if l.strip().startswith("-")]
        return lines[:5] if lines else ["Review and refine output quality"]

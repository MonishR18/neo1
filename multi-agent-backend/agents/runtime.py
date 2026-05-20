"""Multi-agent runtime — dispatches tasks to specialized agents."""

from typing import Any
from uuid import UUID

import structlog

from agents.architect_agent.agent import ArchitectAgent
from agents.coding_agent.agent import CodingAgent
from agents.critic_agent.agent import CriticAgent
from agents.memory_agent.agent import MemoryAgent
from agents.planner_agent.agent import PlannerAgent
from agents.presentation_agent.agent import PresentationAgent
from agents.researcher_agent.agent import ResearcherAgent
from agents.security_agent.agent import SecurityAgent
from agents.analyst_agent.agent import AnalystAgent
from agents.base import BaseAgent
from shared.models.enums import AgentRole

logger = structlog.get_logger(__name__)

AGENT_REGISTRY: dict[AgentRole, type[BaseAgent]] = {
    AgentRole.PLANNER: PlannerAgent,
    AgentRole.RESEARCHER: ResearcherAgent,
    AgentRole.CODING: CodingAgent,
    AgentRole.CRITIC: CriticAgent,
    AgentRole.MEMORY: MemoryAgent,
    AgentRole.ANALYST: AnalystAgent,
    AgentRole.ARCHITECT: ArchitectAgent,
    AgentRole.SECURITY: SecurityAgent,
    AgentRole.PRESENTATION: PresentationAgent,
}


class AgentRuntime:
    """Distributed multi-agent execution runtime."""

    def get_agent(self, role: AgentRole, agent_id: UUID | None = None) -> BaseAgent:
        cls = AGENT_REGISTRY[role]
        return cls(agent_id=agent_id)

    async def execute(
        self,
        role: AgentRole,
        task_id: UUID,
        workflow_id: UUID,
        context: dict[str, Any],
        correlation_id: str | None = None,
    ) -> dict[str, Any]:
        correlation_id = correlation_id or str(task_id)
        agent = self.get_agent(role)
        ctx = {
            **context,
            "task_id": str(task_id),
            "workflow_id": str(workflow_id),
        }
        logger.info("agent_runtime.execute", role=role.value, task_id=str(task_id))
        tools = context.get("tools")
        if tools:
            return await agent.execute_with_tools(ctx, correlation_id, tools)
        return await agent.reason(ctx, correlation_id)

    async def execute_pipeline(
        self,
        workflow_id: UUID,
        goal: str,
        roles: list[AgentRole],
        correlation_id: str,
    ) -> dict[str, Any]:
        """Sequential multi-agent collaboration pipeline."""
        context: dict[str, Any] = {"goal": goal, "workflow_id": str(workflow_id)}
        results: dict[str, Any] = {}
        for role in roles:
            result = await self.execute(
                role=role,
                task_id=UUID(int=0),
                workflow_id=workflow_id,
                context={**context, "prior_results": results},
                correlation_id=correlation_id,
            )
            results[role.value] = result
            context["prior_output"] = result.get("output", "")
        return results

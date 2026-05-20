from typing import Any

from agents.base import BaseAgent
from shared.models.enums import AgentRole


class PlannerAgent(BaseAgent):
    role = AgentRole.PLANNER
    system_prompt = """You are the Planner Agent in a multi-agent research system.
Decompose complex goals into structured workflows with clear phases, tasks, dependencies,
agent assignments, and success criteria. Output actionable DAG-style plans in JSON when asked."""

    def build_prompt(self, context: dict[str, Any]) -> list[dict[str, str]]:
        goal = context.get("goal", context.get("input", ""))
        prior = context.get("prior_output", "")
        return [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"Goal: {goal}\n\nPrior context:\n{prior}\n\nCreate a detailed execution plan.",
            },
        ]

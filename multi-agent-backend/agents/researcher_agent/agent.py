from typing import Any

from agents.base import BaseAgent
from shared.models.enums import AgentRole


class ResearcherAgent(BaseAgent):
    role = AgentRole.RESEARCHER
    system_prompt = """You are the Research Agent. Conduct deep research: gather facts,
synthesize sources, identify gaps, and produce evidence-backed findings with citations."""

    def build_prompt(self, context: dict[str, Any]) -> list[dict[str, str]]:
        query = context.get("query", context.get("goal", ""))
        plan = context.get("prior_output", context.get("plan", ""))
        return [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"Research query: {query}\n\nPlan context:\n{plan}\n\nProvide comprehensive research findings.",
            },
        ]

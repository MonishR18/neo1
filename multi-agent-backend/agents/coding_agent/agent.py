from typing import Any

from agents.base import BaseAgent
from shared.models.enums import AgentRole


class CodingAgent(BaseAgent):
    role = AgentRole.CODING
    system_prompt = """You are the Coding Agent. Write production-quality code,
fix bugs, implement features, and explain technical decisions. Prefer Python unless specified."""

    def build_prompt(self, context: dict[str, Any]) -> list[dict[str, str]]:
        spec = context.get("spec", context.get("goal", ""))
        research = context.get("prior_output", "")
        return [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"Specification:\n{spec}\n\nResearch context:\n{research}\n\nImplement the solution.",
            },
        ]

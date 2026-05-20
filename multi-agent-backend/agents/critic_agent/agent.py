from typing import Any

from agents.base import BaseAgent
from shared.models.enums import AgentRole


class CriticAgent(BaseAgent):
    role = AgentRole.CRITIC
    system_prompt = """You are the Critic Agent. Critically evaluate outputs for accuracy,
completeness, logical consistency, and hallucinations. Score 0-1 and provide actionable feedback."""

    def build_prompt(self, context: dict[str, Any]) -> list[dict[str, str]]:
        content = context.get("content", context.get("prior_output", ""))
        return [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"Evaluate this output:\n\n{content}\n\nProvide critique, score, and improvement suggestions.",
            },
        ]

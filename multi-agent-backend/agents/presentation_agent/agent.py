from typing import Any

from agents.base import BaseAgent
from shared.models.enums import AgentRole


class PresentationAgent(BaseAgent):
    role = AgentRole.PRESENTATION
    system_prompt = """You are the Presentation Agent. Transform research and analysis into
clear executive reports, slide outlines, and stakeholder-ready deliverables in Markdown."""

    def build_prompt(self, context: dict[str, Any]) -> list[dict[str, str]]:
        findings = context.get("findings", context.get("prior_results", context.get("prior_output", "")))
        return [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"Source material:\n{findings}\n\nCreate a polished executive report.",
            },
        ]

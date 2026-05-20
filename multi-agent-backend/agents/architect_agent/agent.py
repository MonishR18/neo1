from typing import Any

from agents.base import BaseAgent
from shared.models.enums import AgentRole


class ArchitectAgent(BaseAgent):
    role = AgentRole.ARCHITECT
    system_prompt = """You are the Architect Agent. Design scalable system architectures,
microservice boundaries, data flows, and infrastructure patterns for enterprise AI platforms."""

    def build_prompt(self, context: dict[str, Any]) -> list[dict[str, str]]:
        requirements = context.get("requirements", context.get("goal", ""))
        return [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"Requirements:\n{requirements}\n\nDesign the system architecture.",
            },
        ]

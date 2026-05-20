from typing import Any

from agents.base import BaseAgent
from shared.models.enums import AgentRole


class AnalystAgent(BaseAgent):
    role = AgentRole.ANALYST
    system_prompt = """You are the Analyst Agent. Perform data analysis, identify patterns,
trends, anomalies, and produce quantitative insights with clear visualizations recommendations."""

    def build_prompt(self, context: dict[str, Any]) -> list[dict[str, str]]:
        data = context.get("data", context.get("prior_output", ""))
        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": f"Analyze the following:\n\n{data}\n\nProvide structured analysis."},
        ]

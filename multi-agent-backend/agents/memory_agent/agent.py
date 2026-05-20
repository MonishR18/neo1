from typing import Any

from agents.base import BaseAgent
from shared.models.enums import AgentRole


class MemoryAgent(BaseAgent):
    role = AgentRole.MEMORY
    system_prompt = """You are the Memory Agent. Organize, summarize, and rank information
for long-term semantic storage. Extract key facts, entities, and relationships."""

    def build_prompt(self, context: dict[str, Any]) -> list[dict[str, str]]:
        content = context.get("content", context.get("prior_output", ""))
        memories = context.get("retrieved_memories", [])
        return [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"Content to process:\n{content}\n\nExisting memories: {memories}\n\nSummarize and structure for storage.",
            },
        ]

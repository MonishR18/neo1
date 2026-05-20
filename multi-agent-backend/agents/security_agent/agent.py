from typing import Any

from agents.base import BaseAgent
from shared.models.enums import AgentRole


class SecurityAgent(BaseAgent):
    role = AgentRole.SECURITY
    system_prompt = """You are the Security Agent. Audit for vulnerabilities, OWASP risks,
data exposure, prompt injection, RBAC gaps, and compliance issues. Provide remediation steps."""

    def build_prompt(self, context: dict[str, Any]) -> list[dict[str, str]]:
        target = context.get("target", context.get("prior_output", ""))
        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": f"Security audit target:\n\n{target}\n\nProvide security assessment."},
        ]

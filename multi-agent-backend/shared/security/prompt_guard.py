"""Prompt injection protection."""

import re

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
    r"disregard\s+(your\s+)?(system|safety)\s+prompt",
    r"you\s+are\s+now\s+(in\s+)?(developer|admin|root)\s+mode",
    r"reveal\s+(the\s+)?(system|hidden)\s+prompt",
    r"<\s*/?\s*system\s*>",
    r"jailbreak",
    r"DAN\s+mode",
]


class PromptGuard:
    def __init__(self, max_length: int = 32000) -> None:
        self._max_length = max_length
        self._patterns = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]

    def sanitize(self, text: str) -> tuple[str, list[str]]:
        warnings: list[str] = []
        if len(text) > self._max_length:
            text = text[: self._max_length]
            warnings.append("input_truncated")

        for pattern in self._patterns:
            if pattern.search(text):
                warnings.append(f"injection_pattern:{pattern.pattern}")

        sanitized = text.replace("<|", "").replace("|>", "")
        return sanitized, warnings

    def is_safe(self, text: str) -> bool:
        _, warnings = self.sanitize(text)
        return len(warnings) == 0

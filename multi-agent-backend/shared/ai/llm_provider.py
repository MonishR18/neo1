"""Unified LLM provider abstraction — OpenAI, Gemini, Ollama, vLLM."""

from abc import ABC, abstractmethod
from typing import Any, AsyncIterator

import httpx
import structlog
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

from shared.config import Settings, get_settings

logger = structlog.get_logger(__name__)


class LLMProvider(ABC):
    @abstractmethod
    async def complete(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        ...

    @abstractmethod
    async def stream(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        ...


class OpenAICompatibleProvider(LLMProvider):
    def __init__(self, settings: Settings) -> None:
        kwargs: dict[str, Any] = {
            "model": "gpt-4o-mini",
            "temperature": 0.7,
            "base_url": settings.openai_base_url,
        }
        if settings.openai_api_key:
            kwargs["api_key"] = settings.openai_api_key.get_secret_value()
        self._client = ChatOpenAI(**kwargs)

    def _to_lc_messages(self, messages: list[dict[str, str]]):
        result = []
        for m in messages:
            role, content = m["role"], m["content"]
            if role == "system":
                result.append(SystemMessage(content=content))
            elif role == "assistant":
                result.append(AIMessage(content=content))
            else:
                result.append(HumanMessage(content=content))
        return result

    async def complete(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        client = self._client.bind(temperature=temperature, max_tokens=max_tokens)
        response = await client.ainvoke(self._to_lc_messages(messages))
        return str(response.content)

    async def stream(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        client = self._client.bind(temperature=temperature)
        async for chunk in client.astream(self._to_lc_messages(messages)):
            if chunk.content:
                yield str(chunk.content)


class GeminiProvider(LLMProvider):
    def __init__(self, settings: Settings) -> None:
        self._client = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=settings.gemini_api_key.get_secret_value()
            if settings.gemini_api_key
            else None,
        )

    async def complete(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        lc = [
            SystemMessage(content=m["content"])
            if m["role"] == "system"
            else HumanMessage(content=m["content"])
            for m in messages
        ]
        response = await self._client.ainvoke(lc)
        return str(response.content)

    async def stream(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        lc = [HumanMessage(content=m["content"]) for m in messages if m["role"] != "system"]
        async for chunk in self._client.astream(lc):
            if chunk.content:
                yield str(chunk.content)


class OllamaProvider(LLMProvider):
    def __init__(self, settings: Settings) -> None:
        self._base = settings.ollama_base_url.rstrip("/")
        self._model = "llama3.2"

    async def complete(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                f"{self._base}/api/chat",
                json={
                    "model": self._model,
                    "messages": messages,
                    "stream": False,
                    "options": {"temperature": temperature, "num_predict": max_tokens},
                },
            )
            resp.raise_for_status()
            return resp.json()["message"]["content"]

    async def stream(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        async with httpx.AsyncClient(timeout=120) as client:
            async with client.stream(
                "POST",
                f"{self._base}/api/chat",
                json={"model": self._model, "messages": messages, "stream": True},
            ) as resp:
                async for line in resp.aiter_lines():
                    if line:
                        import json

                        data = json.loads(line)
                        if content := data.get("message", {}).get("content"):
                            yield content


class VLLMProvider(OpenAICompatibleProvider):
    def __init__(self, settings: Settings) -> None:
        kwargs: dict[str, Any] = {
            "model": "meta-llama/Llama-3.1-8B-Instruct",
            "base_url": settings.vllm_base_url,
            "api_key": "EMPTY",
        }
        self._client = ChatOpenAI(**kwargs)


class MockLLMProvider(LLMProvider):
    """Fallback when no API keys configured — dev/test."""

    async def complete(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        return f"[Mock LLM] Processed request ({len(user)} chars). Goal acknowledged for orchestration testing."

    async def stream(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        text = await self.complete(messages, temperature)
        for word in text.split():
            yield word + " "


def get_llm_provider(provider: str | None = None) -> LLMProvider:
    settings = get_settings()
    has_key = bool(settings.openai_api_key or settings.gemini_api_key)
    name = provider or settings.default_llm_provider
    if not has_key and name in ("openai", "gemini", "vllm"):
        logger.warning("llm_provider.using_mock", reason="no_api_key")
        return MockLLMProvider()
    providers = {
        "openai": OpenAICompatibleProvider,
        "gemini": GeminiProvider,
        "ollama": OllamaProvider,
        "vllm": VLLMProvider,
    }
    cls = providers.get(name, OpenAICompatibleProvider)
    try:
        return cls(settings)
    except Exception:
        logger.warning("llm_provider.fallback_mock")
        return MockLLMProvider()

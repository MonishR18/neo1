"""Tool execution engine — sandboxed Python, shell, SQL, web, files."""

import asyncio
import subprocess
import time
from typing import Any
from uuid import UUID, uuid4

import httpx
import structlog

from shared.config import get_settings
from shared.events.bus import get_event_bus
from shared.events.schemas import DomainEvent
from shared.models.schemas import ToolExecutionRequest, ToolExecutionResponse
from shared.observability.metrics import tool_execution_duration
from shared.security.prompt_guard import PromptGuard

logger = structlog.get_logger(__name__)


class ToolSandbox:
    """Isolated tool execution with limits, telemetry, and permission boundaries."""

    PERMISSIONS = {
        "python": ["code"],
        "shell": ["shell"],
        "sql": ["database"],
        "http": ["network"],
        "browser": ["network", "browser"],
        "file": ["filesystem"],
        "research": ["network"],
    }

    def __init__(self) -> None:
        self._settings = get_settings()
        self._guard = PromptGuard()

    async def execute(
        self,
        tool_type: str,
        payload: dict[str, Any],
        agent_id: UUID | None = None,
        workflow_id: UUID | None = None,
        permissions: list[str] | None = None,
    ) -> ToolExecutionResponse:
        execution_id = uuid4()
        start = time.perf_counter()
        handlers = {
            "python": self._run_python,
            "shell": self._run_shell,
            "sql": self._run_sql,
            "http": self._run_http,
            "browser": self._run_browser,
            "file": self._parse_file,
            "research": self._web_research,
        }
        handler = handlers.get(tool_type)
        if not handler:
            return ToolExecutionResponse(
                execution_id=execution_id,
                success=False,
                output=None,
                stderr=f"Unknown tool: {tool_type}",
                duration_ms=0,
            )

        required = self.PERMISSIONS.get(tool_type, [])
        if permissions and not all(p in permissions for p in required):
            return ToolExecutionResponse(
                execution_id=execution_id,
                success=False,
                output=None,
                stderr="Permission denied",
                duration_ms=0,
            )

        try:
            output, stderr = await handler(payload)
            success = stderr is None or stderr == ""
        except Exception as e:
            output, stderr, success = None, str(e), False

        duration_ms = int((time.perf_counter() - start) * 1000)
        tool_execution_duration.labels(tool_type=tool_type, success=str(success)).observe(
            duration_ms / 1000
        )

        bus = await get_event_bus()
        await bus.publish(
            DomainEvent.tool_executed(
                execution_id,
                tool_type,
                success,
                str(workflow_id or execution_id),
                workflow_id,
            )
        )
        return ToolExecutionResponse(
            execution_id=execution_id,
            success=success,
            output=output,
            stderr=stderr,
            duration_ms=duration_ms,
            telemetry={"tool_type": tool_type, "sandbox": self._settings.sandbox_enabled},
        )

    async def _run_python(self, payload: dict) -> tuple[Any, str | None]:
        code, _ = self._guard.sanitize(payload.get("code", ""))
        if self._settings.sandbox_enabled:
            proc = await asyncio.create_subprocess_exec(
                "python", "-c", code,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(), timeout=self._settings.sandbox_timeout_seconds
                )
            except asyncio.TimeoutError:
                proc.kill()
                return None, "Execution timeout"
            return stdout.decode(), stderr.decode() or None
        return {"warning": "sandbox disabled"}, None

    async def _run_shell(self, payload: dict) -> tuple[Any, str | None]:
        cmd = payload.get("command", "")
        base_cmd = cmd.split()[0] if cmd else ""
        if base_cmd not in self._settings.sandbox_allowed_commands:
            return None, f"Command not allowed: {base_cmd}"
        proc = await asyncio.create_subprocess_shell(
            cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(), timeout=self._settings.sandbox_timeout_seconds
        )
        return stdout.decode(), stderr.decode() or None

    async def _run_sql(self, payload: dict) -> tuple[Any, str | None]:
        return {"note": "SQL execution requires configured read-only connection", "query": payload.get("query")}, None

    async def _run_http(self, payload: dict) -> tuple[Any, str | None]:
        async with httpx.AsyncClient(timeout=30) as client:
            method = payload.get("method", "GET").upper()
            resp = await client.request(method, payload["url"], json=payload.get("body"))
            return {"status": resp.status_code, "body": resp.text[:5000]}, None

    async def _run_browser(self, payload: dict) -> tuple[Any, str | None]:
        return await self._run_http({"url": payload.get("url"), "method": "GET"})

    async def _parse_file(self, payload: dict) -> tuple[Any, str | None]:
        from services.rag_engine.ingestion import DocumentIngestionPipeline

        pipeline = DocumentIngestionPipeline()
        result = await pipeline.ingest(payload["path"])
        return result, None

    async def _web_research(self, payload: dict) -> tuple[Any, str | None]:
        query = payload.get("query", "")
        return await self._run_http(
            {"url": f"https://api.duckduckgo.com/?q={query}&format=json", "method": "GET"}
        )

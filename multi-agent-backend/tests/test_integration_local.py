"""Integration test with in-memory/SQLite-less mocks — no Docker."""

import asyncio
from uuid import uuid4

import pytest

from agents.runtime import AgentRuntime
from shared.models.enums import AgentRole
from services.orchestrator.reflection import ReflectionEngine


@pytest.mark.asyncio
async def test_full_agent_pipeline_mock():
    runtime = AgentRuntime()
    workflow_id = uuid4()
    results = await runtime.execute_pipeline(
        workflow_id,
        "Test enterprise AI orchestration patterns",
        [AgentRole.PLANNER, AgentRole.RESEARCHER, AgentRole.CRITIC],
        str(uuid4()),
    )
    assert "planner" in results
    assert "researcher" in results
    assert "critic" in results
    assert all("output" in v for v in results.values())


@pytest.mark.asyncio
async def test_reflection_engine_mock():
    engine = ReflectionEngine()
    result = await engine.evaluate(
        workflow_id=uuid4(),
        content="This is a test output with score: 0.85 and approved findings.",
        agent_role=AgentRole.CRITIC,
        correlation_id=str(uuid4()),
    )
    assert result.score >= 0
    assert isinstance(result.critique, str)

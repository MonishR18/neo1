"""AI-native orchestration runtime — workflow OS."""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from tenacity import retry, stop_after_attempt, wait_exponential

from agents.runtime import AgentRuntime
from shared.db.session import async_session_factory
from shared.events.bus import get_event_bus
from shared.events.schemas import DomainEvent
from shared.models.database import AgentRecord, OrchestrationState, Task, Workflow
from shared.models.enums import AgentRole, TaskStatus, WorkflowStatus
from shared.observability.metrics import orchestration_duration, workflow_tasks_total
from shared.redis_client import RedisKeys, get_redis
from services.workflow_engine.dag import DAGExecutor
from services.orchestrator.reflection import ReflectionEngine

logger = structlog.get_logger(__name__)

DEFAULT_PIPELINE = [
    AgentRole.PLANNER,
    AgentRole.RESEARCHER,
    AgentRole.ANALYST,
    AgentRole.ARCHITECT,
    AgentRole.CODING,
    AgentRole.SECURITY,
    AgentRole.CRITIC,
    AgentRole.PRESENTATION,
    AgentRole.MEMORY,
]


class OrchestrationEngine:
    """Central orchestration — decomposition, scheduling, retries, recovery."""

    def __init__(self) -> None:
        self._runtime = AgentRuntime()
        self._dag = DAGExecutor()
        self._reflection = ReflectionEngine()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=30))
    async def execute_workflow(
        self,
        workflow_id: UUID,
        correlation_id: str,
        agent_roles: list[AgentRole] | None = None,
    ) -> dict[str, Any]:
        roles = agent_roles or DEFAULT_PIPELINE
        bus = await get_event_bus()
        redis = await get_redis()

        async with async_session_factory() as session:
            workflow = await session.get(Workflow, workflow_id)
            if not workflow:
                raise ValueError(f"Workflow {workflow_id} not found")

            workflow.status = WorkflowStatus.RUNNING.value
            await self._save_state(session, workflow_id, "started", {"roles": [r.value for r in roles]})
            await session.commit()

            await bus.publish(
                DomainEvent.workflow_started(workflow_id, correlation_id, workflow.goal)
            )

            try:
                plan_tasks = await self._dag.decompose(workflow.goal, workflow_id, session)
                task_results: dict[str, Any] = {}

                for task in plan_tasks:
                    await self._assign_and_run(task, workflow, session, correlation_id, task_results)

                pipeline_result = await self._runtime.execute_pipeline(
                    workflow_id, workflow.goal, roles, correlation_id
                )

                reflection = await self._reflection.evaluate(
                    workflow_id=workflow_id,
                    content=str(pipeline_result),
                    agent_role=AgentRole.CRITIC,
                    correlation_id=correlation_id,
                )

                if reflection.should_retry and workflow.metadata_.get("retry_count", 0) < 2:
                    workflow.metadata_["retry_count"] = workflow.metadata_.get("retry_count", 0) + 1
                    logger.info("orchestrator.retry", workflow_id=str(workflow_id))
                    return await self.execute_workflow(workflow_id, correlation_id, roles)

                workflow.status = WorkflowStatus.COMPLETED.value
                result = {"pipeline": pipeline_result, "tasks": task_results, "reflection": reflection.model_dump()}
                await self._save_state(session, workflow_id, "completed", result)
                await session.commit()

                await bus.publish(
                    DomainEvent.workflow_completed(workflow_id, correlation_id, result)
                )
                await redis.set(
                    RedisKeys.ORCHESTRATION.format(workflow_id=str(workflow_id)),
                    "completed",
                    ex=86400,
                )
                orchestration_duration.labels(workflow_status="completed").observe(1.0)
                return result

            except Exception as exc:
                workflow.status = WorkflowStatus.FAILED.value
                await session.commit()
                await bus.publish(
                    DomainEvent.orchestration_failed(
                        workflow_id, correlation_id, str(exc), "execution"
                    )
                )
                orchestration_duration.labels(workflow_status="failed").observe(1.0)
                raise

    async def _assign_and_run(
        self,
        task: Task,
        workflow: Workflow,
        session: AsyncSession,
        correlation_id: str,
        results: dict[str, Any],
    ) -> None:
        bus = await get_event_bus()
        role = AgentRole(task.agent_role) if task.agent_role else AgentRole.RESEARCHER

        agent = AgentRecord(workflow_id=workflow.id, role=role.value, status="reasoning")
        session.add(agent)
        await session.flush()

        task.status = TaskStatus.ASSIGNED.value
        task.agent_id = agent.id
        await bus.publish(
            DomainEvent.task_assigned(task.id, workflow.id, agent.id, role.value, correlation_id)
        )

        task.status = TaskStatus.RUNNING.value
        output = await self._runtime.execute(
            role=role,
            task_id=task.id,
            workflow_id=workflow.id,
            context={"goal": workflow.goal, **task.input_payload},
            correlation_id=correlation_id,
        )
        task.output_payload = output
        task.status = TaskStatus.COMPLETED.value
        agent.status = "idle"
        results[str(task.id)] = output
        workflow_tasks_total.labels(status="completed", agent_role=role.value).inc()

        await bus.publish(
            DomainEvent.task_completed(task.id, workflow.id, correlation_id, output)
        )

    async def _save_state(
        self, session: AsyncSession, workflow_id: UUID, phase: str, data: dict
    ) -> None:
        state = OrchestrationState(workflow_id=workflow_id, phase=phase, state_data=data)
        session.add(state)

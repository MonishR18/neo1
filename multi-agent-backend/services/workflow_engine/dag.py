"""Workflow DAG engine — dependency management and distributed execution."""

from uuid import UUID, uuid4

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from shared.events.bus import get_event_bus
from shared.events.schemas import DomainEvent
from shared.models.database import Task
from shared.models.enums import AgentRole, TaskStatus

logger = structlog.get_logger(__name__)


class DAGExecutor:
    """Decomposes goals into task DAGs and executes nodes respecting dependencies."""

    async def decompose(
        self, goal: str, workflow_id: UUID, session: AsyncSession
    ) -> list[Task]:
        """Decompose workflow goal into executable task nodes."""
        bus = await get_event_bus()
        phases = [
            ("Research", AgentRole.RESEARCHER, []),
            ("Analysis", AgentRole.ANALYST, []),
            ("Implementation", AgentRole.CODING, []),
            ("Security Review", AgentRole.SECURITY, []),
            ("Critique", AgentRole.CRITIC, []),
        ]
        tasks: list[Task] = []
        prev_id: UUID | None = None

        for name, role, deps in phases:
            task_deps = [prev_id] if prev_id else deps
            task = Task(
                id=uuid4(),
                workflow_id=workflow_id,
                name=name,
                description=f"Execute {name} for: {goal[:200]}",
                status=TaskStatus.PENDING.value,
                agent_role=role.value,
                dependencies=task_deps,
                input_payload={"goal": goal},
            )
            session.add(task)
            tasks.append(task)
            prev_id = task.id
            await bus.publish(
                DomainEvent.task_created(task.id, workflow_id, str(workflow_id), name)
            )

        await session.flush()
        logger.info("dag.decomposed", workflow_id=str(workflow_id), task_count=len(tasks))
        return tasks

    async def execute_node(self, task_id: UUID, workflow_id: UUID) -> dict:
        from agents.runtime import AgentRuntime
        from shared.db.session import async_session_factory
        from sqlalchemy import select

        async with async_session_factory() as session:
            task = await session.get(Task, task_id)
            if not task:
                raise ValueError(f"Task {task_id} not found")

            unresolved = await self._check_dependencies(session, task)
            if unresolved:
                return {"status": "blocked", "waiting_on": unresolved}

            runtime = AgentRuntime()
            role = AgentRole(task.agent_role)
            result = await runtime.execute(
                role=role,
                task_id=task_id,
                workflow_id=workflow_id,
                context=task.input_payload,
            )
            task.status = TaskStatus.COMPLETED.value
            task.output_payload = result
            await session.commit()
            return result

    async def _check_dependencies(self, session: AsyncSession, task: Task) -> list[str]:
        if not task.dependencies:
            return []
        from sqlalchemy import select

        unresolved = []
        for dep_id in task.dependencies:
            if not dep_id:
                continue
            dep = await session.get(Task, dep_id)
            if dep and dep.status != TaskStatus.COMPLETED.value:
                unresolved.append(str(dep_id))
        return unresolved

    def topological_sort(self, tasks: list[Task]) -> list[Task]:
        """Kahn's algorithm for DAG execution order."""
        graph = {t.id: t for t in tasks}
        in_degree = {t.id: len([d for d in t.dependencies if d]) for t in tasks}
        queue = [t for t in tasks if in_degree[t.id] == 0]
        order: list[Task] = []

        while queue:
            queue.sort(key=lambda t: t.priority, reverse=True)
            current = queue.pop(0)
            order.append(current)
            for t in tasks:
                if current.id in t.dependencies:
                    in_degree[t.id] -= 1
                    if in_degree[t.id] == 0:
                        queue.append(t)
        return order

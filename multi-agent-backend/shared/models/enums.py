"""Domain enumerations."""

from enum import StrEnum


class WorkflowStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskStatus(StrEnum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"
    CANCELLED = "cancelled"


class AgentRole(StrEnum):
    PLANNER = "planner"
    RESEARCHER = "researcher"
    CODING = "coding"
    CRITIC = "critic"
    MEMORY = "memory"
    ANALYST = "analyst"
    ARCHITECT = "architect"
    SECURITY = "security"
    PRESENTATION = "presentation"


class AgentStatus(StrEnum):
    IDLE = "idle"
    REASONING = "reasoning"
    EXECUTING = "executing"
    REFLECTING = "reflecting"
    ERROR = "error"


class MemoryType(StrEnum):
    SEMANTIC = "semantic"
    EPISODIC = "episodic"
    PROCEDURAL = "procedural"
    WORKING = "working"


class EventType(StrEnum):
    WORKFLOW_STARTED = "workflow.started"
    WORKFLOW_COMPLETED = "workflow.completed"
    TASK_CREATED = "task.created"
    TASK_ASSIGNED = "task.assigned"
    TASK_COMPLETED = "task.completed"
    AGENT_REASONING = "agent.reasoning"
    MEMORY_UPDATED = "memory.updated"
    TOOL_EXECUTED = "tool.executed"
    REFLECTION_GENERATED = "reflection.generated"
    ORCHESTRATION_FAILED = "orchestration.failed"

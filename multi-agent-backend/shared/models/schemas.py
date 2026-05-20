"""Pydantic API schemas."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from shared.models.enums import AgentRole, AgentStatus, MemoryType, TaskStatus, WorkflowStatus


class WorkflowCreate(BaseModel):
    name: str
    description: str | None = None
    goal: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class WorkflowResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    goal: str
    status: WorkflowStatus
    user_id: UUID
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class WorkflowStartRequest(BaseModel):
    workflow_id: UUID
    input_context: dict[str, Any] = Field(default_factory=dict)
    agent_roles: list[AgentRole] | None = None


class TaskCreate(BaseModel):
    workflow_id: UUID
    name: str
    description: str | None = None
    agent_role: AgentRole | None = None
    dependencies: list[UUID] = Field(default_factory=list)
    input_payload: dict[str, Any] = Field(default_factory=dict)
    priority: int = 0


class TaskResponse(BaseModel):
    id: UUID
    workflow_id: UUID
    name: str
    description: str | None
    status: TaskStatus
    agent_role: AgentRole | None
    agent_id: UUID | None
    dependencies: list[UUID]
    output_payload: dict[str, Any]
    retry_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AgentCreate(BaseModel):
    role: AgentRole
    workflow_id: UUID | None = None
    config: dict[str, Any] = Field(default_factory=dict)


class AgentResponse(BaseModel):
    id: UUID
    role: AgentRole
    status: AgentStatus
    workflow_id: UUID | None
    config: dict[str, Any]
    last_reasoning_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class MemoryCreate(BaseModel):
    content: str
    memory_type: MemoryType = MemoryType.SEMANTIC
    workflow_id: UUID | None = None
    agent_id: UUID | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    embedding: list[float] | None = None


class MemorySearchRequest(BaseModel):
    query: str
    memory_types: list[MemoryType] | None = None
    workflow_id: UUID | None = None
    top_k: int = 8
    min_score: float = 0.5


class MemorySearchResult(BaseModel):
    id: UUID
    content: str
    memory_type: MemoryType
    score: float
    metadata: dict[str, Any]


class ToolExecutionRequest(BaseModel):
    tool_type: str
    payload: dict[str, Any]
    agent_id: UUID | None = None
    workflow_id: UUID | None = None
    permissions: list[str] = Field(default_factory=list)


class ToolExecutionResponse(BaseModel):
    execution_id: UUID
    success: bool
    output: Any
    stderr: str | None = None
    duration_ms: int
    telemetry: dict[str, Any] = Field(default_factory=dict)


class ReflectionRequest(BaseModel):
    workflow_id: UUID
    task_id: UUID | None = None
    content: str
    agent_role: AgentRole
    iteration: int = 1


class ReflectionResponse(BaseModel):
    approved: bool
    score: float
    critique: str
    suggestions: list[str]
    hallucination_detected: bool
    should_retry: bool


class AuthTokenRequest(BaseModel):
    email: str
    password: str


class AuthTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str | None = None
    roles: list[str] = Field(default_factory=lambda: ["user"])


class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: str | None
    roles: list[str]
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class RAGIngestRequest(BaseModel):
    source_path: str
    workflow_id: UUID | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class RAGQueryRequest(BaseModel):
    query: str
    workflow_id: UUID | None = None
    top_k: int = 8
    include_citations: bool = True


class RAGQueryResponse(BaseModel):
    answer: str
    chunks: list[dict[str, Any]]
    citations: list[dict[str, Any]]

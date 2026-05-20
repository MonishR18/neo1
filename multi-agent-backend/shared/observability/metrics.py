"""Prometheus metrics."""

from prometheus_client import Counter, Histogram

workflow_tasks_total = Counter(
    "maara_workflow_tasks_total",
    "Total workflow tasks processed",
    ["status", "agent_role"],
)

orchestration_duration = Histogram(
    "maara_orchestration_duration_seconds",
    "Workflow orchestration duration",
    ["workflow_status"],
    buckets=(0.5, 1, 2, 5, 10, 30, 60, 120, 300, 600),
)

agent_executions_total = Counter(
    "maara_agent_executions_total",
    "Total agent executions",
    ["agent_role", "status"],
)

token_usage_total = Counter(
    "maara_token_usage_total",
    "Total LLM tokens consumed",
    ["provider", "agent_role"],
)

memory_retrieval_latency = Histogram(
    "maara_memory_retrieval_latency_seconds",
    "Memory retrieval latency",
    ["memory_type"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1, 2, 5),
)

event_published_total = Counter(
    "maara_events_published_total",
    "Domain events published",
    ["event_type"],
)

tool_execution_duration = Histogram(
    "maara_tool_execution_duration_seconds",
    "Tool execution duration",
    ["tool_type", "success"],
    buckets=(0.1, 0.5, 1, 2, 5, 10, 30, 60, 120),
)

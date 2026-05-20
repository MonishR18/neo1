# Multi-Agent AI Research Assistant — Backend

Enterprise-grade autonomous AI orchestration platform: multi-agent runtime, distributed workflows, semantic memory, RAG, realtime streaming, and observability.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     API Gateway (:8080)                         │
│              REST · GraphQL · WebSocket · Rate Limit            │
└────────────┬────────────────────────────────────────────────────┘
             │
    ┌────────┼────────┬──────────┬──────────┬──────────┐
    ▼        ▼        ▼          ▼          ▼          ▼
Orchestrator Workflow  Memory    RAG      Vector   Realtime
  :8081     :8082    :8083    :8084    :8085    :8086
    │        │        │          │          │
    └────────┴────────┴──── NATS Event Bus ─┴──────────┐
             │                                          │
    ┌────────┴────────┐                    Tool Executor :8087
    │  9 AI Agents    │                    Auth Service  :8088
    │  Celery Workers │                    Observability :8089
    └─────────────────┘
             │
    PostgreSQL + pgvector · Redis · FAISS · Prometheus · Grafana
```

## Services

| Service | Port | Responsibility |
|---------|------|----------------|
| API Gateway | 8080 | Routing, GraphQL, WebSocket, auth, rate limiting |
| Orchestrator | 8081 | Workflow OS — scheduling, retries, reflection |
| Workflow Engine | 8082 | DAG decomposition, task dependencies |
| Memory Engine | 8083 | Semantic / episodic memory, summarization |
| RAG Engine | 8084 | Document ingestion, retrieval, citations |
| Vector Engine | 8085 | FAISS vector search |
| Realtime Engine | 8086 | Socket.IO streaming |
| Tool Executor | 8087 | Sandboxed Python, shell, HTTP, files |
| Auth Service | 8088 | JWT, RBAC, user management |
| Observability | 8089 | Events, execution logs, telemetry |

## Agents

| Agent | Role |
|-------|------|
| Planner | Workflow decomposition |
| Researcher | Deep research & synthesis |
| Coding | Code generation |
| Critic | Output critique & hallucination detection |
| Memory | Knowledge structuring |
| Analyst | Data analysis |
| Architect | System design |
| Security | Security audits |
| Presentation | Executive reports |

## Quick Start

```bash
cd multi-agent-backend
cp .env.example .env
# Edit .env with your OPENAI_API_KEY

docker compose up -d
```

Register and run a workflow:

```bash
# Register
curl -X POST http://localhost:8088/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@maara.ai","password":"secure123","roles":["admin"]}'

# Login
curl -X POST http://localhost:8088/auth/token \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@maara.ai","password":"secure123"}'

# Create workflow
curl -X POST http://localhost:8080/api/v1/workflows \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Research Q1","goal":"Analyze AI orchestration market trends"}'

# Start orchestration
curl -X POST http://localhost:8080/api/v1/workflows/<workflow_id>/start \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"workflow_id":"<workflow_id>","input_context":{}}'
```

## Local Development (without Docker)

```bash
pip install -e .
# Start infrastructure
docker compose up -d postgres redis nats

# Run services (separate terminals)
uvicorn services.api_gateway.main:app --port 8080 --reload
uvicorn services.orchestrator.main:app --port 8081 --reload
uvicorn services.workflow_engine.main:app --port 8082 --reload
# ... etc

# Celery worker
celery -A shared.celery_app worker -Q default,workflow,agents,rag
```

## GraphQL

```graphql
query { health }
mutation { startWorkflow(workflowId: "<uuid>") }
```

Endpoint: `http://localhost:8080/graphql`

## Realtime (Socket.IO)

Connect to `http://localhost:8086` and emit:

```js
socket.emit('subscribe_workflow', { workflow_id: '<uuid>' });
socket.on('agent.reasoning', (data) => console.log(data));
socket.on('ai.stream', (data) => console.log(data));
```

## Event Bus (NATS)

Typed domain events: `workflow.started`, `task.completed`, `agent.reasoning`, `memory.updated`, `tool.executed`, `reflection.generated`, etc.

## Kubernetes

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/
```

## Observability

- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001 (admin / admin)
- Metrics: `/metrics` on each service
- Traces: OpenTelemetry → collector on :4317

## Project Structure

```
multi-agent-backend/
├── shared/           # Config, models, events, AI, security, observability
├── services/         # 10 microservices
├── agents/           # 9 specialized agents + runtime
├── infra/            # Prometheus, OTEL, Grafana
├── k8s/              # Kubernetes manifests
└── docker-compose.yml
```

# NEO — Multi-Agent AI Research Platform

Full-stack enterprise AI orchestration: **agent-nexus-orbit** (frontend) + **multi-agent-backend** (Python microservices).

## Project layout

```
Neo/
├── agent-nexus-orbit/     # NEXUS console (React + TanStack Start)
├── multi-agent-backend/   # 10 microservices + 9 agents
└── PROJECT.md             # This file
```

## Quick start (full stack)

### 1. Backend (requires Docker Desktop + WSL2)

**First-time Windows setup** (one-time):

```powershell
winget install Docker.DockerDesktop
wsl --install --no-distribution
# REBOOT when prompted, then open Docker Desktop and wait for "Engine running"
```

**Start the stack:**

```powershell
cd multi-agent-backend
.\scripts\docker-up.ps1
```

Or manually:

```powershell
copy .env.example .env
docker compose up -d --build
```

Or without full Docker Compose, use local script (Postgres/Redis/NATS via Docker only):

```powershell
cd multi-agent-backend
pip install -r requirements.txt
.\scripts\start_local.ps1
```

### 2. Frontend

```powershell
cd agent-nexus-orbit
npm install
npm run dev
```

Open http://localhost:5173 — use **Launch Research Workflow** to hit the live API.

### 3. Run tests

```powershell
# Backend (10 tests, no Docker required)
cd multi-agent-backend
$env:PYTHONPATH = (Get-Location).Path
python -m pytest tests/ -v

# E2E (requires running gateway + auth + orchestrator)
python scripts/test_e2e.py
```

## Verified on this machine

- **Backend unit/integration tests:** 10/10 passed
- **Mock LLM fallback:** works without `OPENAI_API_KEY`
- **In-memory event bus:** fallback when NATS unavailable
- **Frontend:** API client + Research Launcher wired to gateway

## Service URLs

| Service | URL |
|---------|-----|
| NEXUS UI | http://localhost:5173 |
| NEXUS UI (Vite) | http://localhost:8080 |
| API Gateway | http://localhost:8090 |
| GraphQL | http://localhost:8090/graphql |
| Auth | http://localhost:8088 |
| Realtime (Socket.IO) | http://localhost:8086 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3001 |

## Docker note

Docker was not detected on the dev machine during setup. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) to run `docker compose up` for the full stack (Postgres, Redis, NATS, all services).

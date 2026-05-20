# Start infrastructure + core services locally (Windows)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host "Starting Postgres, Redis, NATS..."
docker compose up -d postgres redis nats
Start-Sleep -Seconds 8

$env:PYTHONPATH = $root
$env:DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/maara"
$env:REDIS_URL = "redis://localhost:6379/0"
$env:NATS_URL = "nats://localhost:4222"
$env:JWT_SECRET = "local-dev-secret-change-in-prod"

if (-not $env:OPENAI_API_KEY) {
    Write-Host "WARN: OPENAI_API_KEY not set — agents use hash embeddings fallback"
}

Write-Host "Initializing database..."
python -c "import asyncio; from shared.db.session import init_db; asyncio.run(init_db())"

Write-Host "Starting services in background..."
$jobs = @(
    @{ Name = "auth"; Port = 8088; Module = "services.auth_service.main:app" },
    @{ Name = "workflow"; Port = 8082; Module = "services.workflow_engine.main:app" },
    @{ Name = "orchestrator"; Port = 8081; Module = "services.orchestrator.main:app" },
    @{ Name = "memory"; Port = 8083; Module = "services.memory_engine.main:app" },
    @{ Name = "rag"; Port = 8084; Module = "services.rag_engine.main:app" },
    @{ Name = "vector"; Port = 8085; Module = "services.vector_engine.main:app" },
    @{ Name = "realtime"; Port = 8086; Module = "services.realtime_engine.main:app" },
    @{ Name = "tools"; Port = 8087; Module = "services.tool_executor.main:app" },
    @{ Name = "obs"; Port = 8089; Module = "services.observability.main:app" },
    @{ Name = "gateway"; Port = 8080; Module = "services.api_gateway.main:app" }
)

foreach ($j in $jobs) {
    Start-Process -NoNewWindow python -ArgumentList "-m", "uvicorn", $j.Module, "--host", "0.0.0.0", "--port", $j.Port
    Write-Host "  $($j.Name) -> :$($j.Port)"
}

Write-Host "`nStack ready. Gateway: http://localhost:8080"
Write-Host "Run E2E: python scripts/test_e2e.py"

# Start MAARA stack with Docker Desktop (Windows)
$ErrorActionPreference = "Stop"

$DockerBin = "C:\Program Files\Docker\Docker\resources\bin"
$docker = Join-Path $DockerBin "docker.exe"

if (-not (Test-Path $docker)) {
    Write-Host "Docker not found. Install Docker Desktop:"
    Write-Host "  winget install Docker.DockerDesktop"
    exit 1
}

# Add Docker to PATH for this session
$env:PATH = "$DockerBin;$env:PATH"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example"
}

# Launch Docker Desktop if not running
$desktop = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
if (Get-Process "Docker Desktop" -ErrorAction SilentlyContinue) {
    Write-Host "Docker Desktop is running"
} else {
    Write-Host "Starting Docker Desktop..."
    Start-Process $desktop
}

Write-Host "Waiting for Docker engine (complete setup in Docker Desktop if prompted)..."
$ready = $false
for ($i = 1; $i -le 90; $i++) {
    $null = & $docker info 2>&1
    if ($LASTEXITCODE -eq 0) {
        $ready = $true
        Write-Host "Docker engine ready."
        break
    }
    if ($i % 6 -eq 0) { Write-Host "  still waiting... ($i/90) — open Docker Desktop and finish setup if needed" }
    Start-Sleep -Seconds 5
}

if (-not $ready) {
    Write-Host @"

Docker engine did not start. Please:
  1. Open Docker Desktop from the Start menu
  2. Accept the license / complete first-run setup
  3. Ensure WSL 2 is enabled (Settings > General > Use WSL 2)
  4. Wait until the whale icon says 'Engine running'
  5. Re-run: .\scripts\docker-up.ps1

"@
    exit 1
}

Write-Host "Starting infrastructure (postgres, redis, nats)..."
& $docker compose up -d postgres redis nats

Write-Host "Waiting for databases..."
Start-Sleep -Seconds 12

Write-Host "Building and starting all services (first run may take several minutes)..."
& $docker compose up -d --build

Write-Host ""
Write-Host "Stack status:"
& $docker compose ps

Write-Host @"

MAARA is starting:
  API Gateway:  http://localhost:8090/health
  NEXUS UI:     http://localhost:8080  (npm run dev in agent-nexus-orbit)
  Auth:         http://localhost:8088
  Grafana:      http://localhost:3001  (admin / admin)
  Prometheus:   http://localhost:9090

Run E2E test: python scripts/test_e2e.py
Frontend:     cd ../agent-nexus-orbit && npm run dev

"@

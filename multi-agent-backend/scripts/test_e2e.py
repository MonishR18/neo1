#!/usr/bin/env python3
"""End-to-end API test against running services."""

import asyncio
import os
import sys

import httpx

API = os.getenv("API_URL", "http://localhost:8090")
AUTH = os.getenv("AUTH_URL", "http://localhost:8088")
ORCH = os.getenv("ORCH_URL", "http://localhost:8081")

EMAIL = "e2e@test.maara.ai"
PASSWORD = "e2e-test-pass-123"


async def main() -> int:
    async with httpx.AsyncClient(timeout=180) as client:
        print("1. Health check (gateway)...")
        r = await client.get(f"{API}/health")
        assert r.status_code == 200, r.text
        print("   OK:", r.json())

        print("2. Register / login...")
        await client.post(
            f"{AUTH}/auth/register",
            json={"email": EMAIL, "password": PASSWORD, "full_name": "E2E", "roles": ["admin"]},
        )
        r = await client.post(f"{AUTH}/auth/token", json={"email": EMAIL, "password": PASSWORD})
        if r.status_code != 200:
            print("   FAIL login:", r.text)
            return 1
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("   OK: token received")

        print("3. Create workflow...")
        r = await client.post(
            f"{API}/api/v1/workflows",
            headers=headers,
            json={
                "name": "E2E Test",
                "goal": "Summarize multi-agent orchestration in 2 sentences.",
                "description": "automated test",
                "metadata": {},
            },
        )
        if r.status_code != 200:
            print("   FAIL:", r.status_code, r.text)
            return 1
        wf = r.json()
        wf_id = wf["id"]
        print(f"   OK: workflow {wf_id}")

        print("4. Start orchestration (may take 1-3 min with LLM)...")
        r = await client.post(
            f"{API}/api/v1/workflows/{wf_id}/start",
            headers=headers,
            json={"workflow_id": wf_id, "input_context": {"test": True}},
            timeout=300,
        )
        if r.status_code != 200:
            print("   FAIL:", r.status_code, r.text[:500])
            return 1
        result = r.json()
        print(f"   OK: status={result.get('status')} correlation={result.get('correlation_id', '')[:8]}")

        print("5. Memory search...")
        r = await client.post(
            f"{API}/api/v1/memory/search",
            headers=headers,
            json={"query": "orchestration", "top_k": 3},
        )
        print(f"   memory: {r.status_code}")

        print("\n✅ E2E test passed")
        return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))

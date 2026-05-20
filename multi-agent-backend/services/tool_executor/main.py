"""Tool Executor service — port 8087."""

from fastapi import Depends, FastAPI
from prometheus_client import make_asgi_app

from shared.models.schemas import ToolExecutionRequest, ToolExecutionResponse
from shared.observability.logging import configure_logging
from shared.observability.tracing import instrument_fastapi
from shared.security.auth import get_current_user
from services.tool_executor.sandbox import ToolSandbox

configure_logging("tool-executor")
app = FastAPI(title="Tool Executor", version="1.0.0")
instrument_fastapi(app, "tool-executor")
app.mount("/metrics", make_asgi_app())
sandbox = ToolSandbox()


@app.post("/tools/execute", response_model=ToolExecutionResponse)
async def execute_tool(req: ToolExecutionRequest, user: dict = Depends(get_current_user)):
    return await sandbox.execute(
        tool_type=req.tool_type,
        payload=req.payload,
        agent_id=req.agent_id,
        workflow_id=req.workflow_id,
        permissions=req.permissions or user.get("roles", []),
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8087)

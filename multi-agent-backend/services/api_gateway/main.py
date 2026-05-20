"""API Gateway — REST, GraphQL, WebSocket proxy, rate limiting — port 8080."""

from contextlib import asynccontextmanager
from typing import Any

import httpx
import strawberry
from fastapi import Depends, FastAPI, HTTPException, Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app
from strawberry.fastapi import GraphQLRouter

from shared.config import get_settings
from shared.models.schemas import (
    AuthTokenRequest,
    AuthTokenResponse,
    RAGQueryRequest,
    WorkflowCreate,
    WorkflowStartRequest,
)
from shared.observability.logging import configure_logging
from shared.observability.tracing import instrument_fastapi
from shared.redis_client import RedisKeys, get_redis
from shared.security.auth import get_current_user

configure_logging("api-gateway")
settings = get_settings()


async def _proxy(method: str, url: str, json: dict | None = None, headers: dict | None = None) -> Any:
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.request(method, url, json=json, headers=headers)
        if resp.status_code >= 400:
            raise HTTPException(status_code=resp.status_code, detail=resp.text)
        return resp.json()


async def rate_limit(request: Request, user: dict | None = None) -> None:
    redis = await get_redis()
    key_id = str(user["user_id"]) if user else request.client.host if request.client else "anon"
    key = RedisKeys.RATE_LIMIT.format(user_id=key_id)
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, settings.rate_limit_window_seconds)
    if count > settings.rate_limit_requests:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="Multi-Agent AI Research Assistant — API Gateway",
    version="1.0.0",
    lifespan=lifespan,
)
instrument_fastapi(app, "api-gateway")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/metrics", make_asgi_app())


def _auth_headers(user: dict) -> dict:
    return {"X-User-Id": str(user["user_id"]), "X-Roles": ",".join(user["roles"])}


# --- REST API aggregation ---

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "api-gateway"}


@app.post("/api/v1/auth/token", response_model=AuthTokenResponse)
async def auth_token(req: AuthTokenRequest):
    return await _proxy("POST", f"{settings.auth_service_url}/auth/token", req.model_dump())


def _forward_headers(request: Request, user: dict) -> dict:
    headers = _auth_headers(user)
    if auth := request.headers.get("Authorization"):
        headers["Authorization"] = auth
    return headers


@app.post("/api/v1/workflows")
async def create_workflow(
    req: WorkflowCreate,
    request: Request,
    user: dict = Depends(get_current_user),
):
    await rate_limit(request, user)
    return await _proxy(
        "POST",
        f"{settings.workflow_engine_url}/workflows",
        req.model_dump(),
        _forward_headers(request, user),
    )


@app.post("/api/v1/workflows/{workflow_id}/start")
async def start_workflow(
    workflow_id: str,
    req: WorkflowStartRequest,
    request: Request,
    user: dict = Depends(get_current_user),
):
    await rate_limit(request, user)
    from uuid import UUID

    req.workflow_id = UUID(workflow_id)
    body = req.model_dump(mode="json")
    body["workflow_id"] = workflow_id
    if req.agent_roles:
        body["agent_roles"] = [r.value if hasattr(r, "value") else r for r in req.agent_roles]
    return await _proxy(
        "POST",
        f"{settings.orchestrator_url}/orchestrate/start",
        body,
        _forward_headers(request, user),
    )


@app.post("/api/v1/rag/query")
async def rag_query(req: RAGQueryRequest, user: dict = Depends(get_current_user)):
    return await _proxy("POST", f"{settings.rag_engine_url}/rag/query", req.model_dump())


@app.post("/api/v1/memory/search")
async def memory_search(body: dict, user: dict = Depends(get_current_user)):
    return await _proxy("POST", f"{settings.memory_engine_url}/memory/search", body)


@app.post("/api/v1/tools/execute")
async def tool_execute(body: dict, user: dict = Depends(get_current_user)):
    return await _proxy("POST", f"{settings.tool_executor_url}/tools/execute", body)


@app.websocket("/ws/stream/{workflow_id}")
async def websocket_stream(websocket: WebSocket, workflow_id: str):
    """Proxy websocket to realtime engine."""
    await websocket.accept()
    import socketio

    sio_client = socketio.AsyncClient()
    try:
        await sio_client.connect(settings.realtime_engine_url)
        await sio_client.emit("subscribe_workflow", {"workflow_id": workflow_id})

        @sio_client.on("*")
        async def forward(event, data):
            await websocket.send_json({"event": event, "data": data})

        while True:
            msg = await websocket.receive_json()
            await sio_client.emit(msg.get("event", "message"), msg.get("data", {}))
    except Exception:
        await websocket.close()


# --- GraphQL gateway ---

@strawberry.type
class WorkflowType:
    id: str
    name: str
    status: str
    goal: str


@strawberry.type
class Query:
    @strawberry.field
    async def health(self) -> str:
        return "ok"

    @strawberry.field
    async def workflow(self, id: str, info: strawberry.Info) -> WorkflowType | None:
        user = info.context.get("user")
        if not user:
            raise Exception("Unauthorized")
        data = await _proxy("GET", f"{settings.workflow_engine_url}/workflows/{id}")
        return WorkflowType(id=data["id"], name=data["name"], status=data["status"], goal=data["goal"])


@strawberry.type
class Mutation:
    @strawberry.mutation
    async def start_workflow(self, workflow_id: str, info: strawberry.Info) -> str:
        user = info.context.get("user")
        if not user:
            raise Exception("Unauthorized")
        result = await _proxy(
            "POST",
            f"{settings.orchestrator_url}/orchestrate/start",
            {"workflow_id": workflow_id, "input_context": {}},
            _auth_headers(user),
        )
        return result.get("correlation_id", "started")


async def get_graphql_context(request: Request) -> dict:
    try:
        from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

        bearer = HTTPBearer(auto_error=False)
        creds = await bearer(request)
        if creds:
            from shared.security.auth import decode_token

            payload = decode_token(creds.credentials)
            return {"user": {"user_id": payload.sub, "roles": payload.roles}}
    except Exception:
        pass
    return {}


schema = strawberry.Schema(query=Query, mutation=Mutation)
app.include_router(GraphQLRouter(schema, context_getter=get_graphql_context), prefix="/graphql")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)

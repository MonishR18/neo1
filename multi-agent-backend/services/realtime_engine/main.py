"""Realtime Streaming Engine — Socket.IO + async streams — port 8086."""

import socketio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app

from shared.observability.logging import configure_logging
from shared.observability.tracing import instrument_fastapi
from shared.redis_client import RedisKeys, get_redis

configure_logging("realtime-engine")

sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")
socket_app = socketio.ASGIApp(sio)
app = FastAPI(title="Realtime Engine", version="1.0.0")
instrument_fastapi(app, "realtime-engine")
app.mount("/metrics", make_asgi_app())
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.mount("/socket.io", socket_app)


@sio.event
async def connect(sid, environ, auth):
    redis = await get_redis()
    await redis.set(RedisKeys.WEBSOCKET_SESSION.format(session_id=sid), "connected", ex=3600)
    await sio.emit("connected", {"session_id": sid}, to=sid)


@sio.event
async def disconnect(sid):
    redis = await get_redis()
    await redis.delete(RedisKeys.WEBSOCKET_SESSION.format(session_id=sid))


@sio.event
async def subscribe_workflow(sid, data):
    workflow_id = data.get("workflow_id")
    await sio.enter_room(sid, f"workflow:{workflow_id}")
    await sio.emit("subscribed", {"workflow_id": workflow_id}, to=sid)


async def broadcast_workflow_event(workflow_id: str, event_type: str, payload: dict):
    """Called by orchestrator/agents to push realtime updates."""
    await sio.emit(event_type, payload, room=f"workflow:{workflow_id}")


async def stream_agent_reasoning(workflow_id: str, agent_role: str, chunk: str):
    await sio.emit(
        "agent.reasoning",
        {"agent_role": agent_role, "chunk": chunk},
        room=f"workflow:{workflow_id}",
    )


async def stream_ai_response(workflow_id: str, token: str, done: bool = False):
    redis = await get_redis()
    key = RedisKeys.STREAM_BUFFER.format(workflow_id=workflow_id)
    await redis.append(key, token)
    await sio.emit("ai.stream", {"token": token, "done": done}, room=f"workflow:{workflow_id}")


@app.get("/realtime/health")
async def health():
    return {"status": "ok", "transport": "socket.io"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8086)

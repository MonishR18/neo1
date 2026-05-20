"""Redis client for queues, cache, and websocket state."""

from redis.asyncio import Redis

from shared.config import get_settings

_redis: Redis | None = None


async def get_redis() -> Redis:
    global _redis
    if _redis is None:
        settings = get_settings()
        _redis = Redis.from_url(settings.redis_url, decode_responses=True)
    return _redis


class RedisKeys:
    ORCHESTRATION = "orch:{workflow_id}"
    WEBSOCKET_SESSION = "ws:{session_id}"
    RATE_LIMIT = "rl:{user_id}"
    STREAM_BUFFER = "stream:{workflow_id}"
    TASK_QUEUE = "queue:tasks"
    MEMORY_CACHE = "mem:{memory_id}"

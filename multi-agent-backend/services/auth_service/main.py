"""Authentication service — JWT, RBAC, audit — port 8088."""

from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, status
from prometheus_client import make_asgi_app
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.db.session import get_db, init_db
from shared.models.database import User
from shared.models.schemas import AuthTokenRequest, AuthTokenResponse, UserCreate, UserResponse
from shared.observability.logging import configure_logging
from shared.observability.tracing import instrument_fastapi
from shared.security.auth import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
    hash_password,
    verify_password,
)

configure_logging("auth-service")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="Auth Service", version="1.0.0", lifespan=lifespan)
instrument_fastapi(app, "auth-service")
app.mount("/metrics", make_asgi_app())


@app.post("/auth/register", response_model=UserResponse)
async def register(req: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == req.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(
        email=req.email,
        hashed_password=hash_password(req.password),
        full_name=req.full_name,
        roles=req.roles,
    )
    db.add(user)
    await db.flush()
    return user


@app.post("/auth/token", response_model=AuthTokenResponse)
async def login(req: AuthTokenRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")
    from shared.config import get_settings

    settings = get_settings()
    return AuthTokenResponse(
        access_token=create_access_token(user.id, user.roles),
        refresh_token=create_refresh_token(user.id),
        expires_in=settings.jwt_expire_minutes * 60,
    )


@app.post("/auth/refresh", response_model=AuthTokenResponse)
async def refresh(token: str, db: AsyncSession = Depends(get_db)):
    payload = decode_token(token)
    if payload.type != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    from uuid import UUID

    from shared.config import get_settings

    user = await db.get(User, UUID(payload.sub))
    if not user:
        raise HTTPException(status_code=401)
    settings = get_settings()
    return AuthTokenResponse(
        access_token=create_access_token(user.id, user.roles),
        refresh_token=create_refresh_token(user.id),
        expires_in=settings.jwt_expire_minutes * 60,
    )


@app.get("/auth/me", response_model=UserResponse)
async def me(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    record = await db.get(User, user["user_id"])
    if not record:
        raise HTTPException(status_code=404)
    return record


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8088)

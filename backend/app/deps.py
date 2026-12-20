"""FastAPI dependencies: settings, repository, services and the current user."""

from datetime import datetime, timezone

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import Settings
from app.db.base import Repository
from app.security import decode_access_token

_bearer = HTTPBearer(auto_error=False)


def get_settings_dep(request: Request) -> Settings:
    return request.app.state.settings


def get_repo(request: Request) -> Repository:
    return request.app.state.repo


def _decode(request: Request, creds: HTTPAuthorizationCredentials | None) -> dict:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token", headers={"WWW-Authenticate": "Bearer"})
    try:
        return decode_access_token(request.app.state.settings, creds.credentials)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token expired", headers={"WWW-Authenticate": "Bearer"})
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token", headers={"WWW-Authenticate": "Bearer"})


async def get_current_user_id(
    request: Request,
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    repo: Repository = Depends(get_repo),
) -> str:
    payload = _decode(request, creds)
    if payload.get("role") != "user":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "User token required")
    user_id = payload["sub"]
    if await repo.get_user(user_id) is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown user")
    await repo.touch_user(user_id, datetime.now(timezone.utc))
    return user_id


async def require_admin(request: Request, creds: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> str:
    payload = _decode(request, creds)
    if payload.get("role") != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin token required")
    return payload["sub"]

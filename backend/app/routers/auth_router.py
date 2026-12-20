"""Anonymous sessions (FR-01, FR-02) and optional email accounts (FR-03)."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.config import Settings
from app.db.base import Repository
from app.deps import get_current_user_id, get_repo, get_settings_dep
from app.models import AnonymousSessionRequest, LoginRequest, RegisterRequest, TokenResponse
from app.security import create_access_token, hash_email, hash_password, is_uuid4, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


def _token_response(settings: Settings, user_id: str, is_registered: bool) -> TokenResponse:
    return TokenResponse(
        access_token=create_access_token(settings, user_id),
        expires_in=settings.jwt_expire_hours * 3600,
        user_id=user_id,
        is_registered=is_registered,
    )


@router.post("/anonymous", response_model=TokenResponse)
async def start_anonymous_session(
    body: AnonymousSessionRequest,
    settings: Settings = Depends(get_settings_dep),
    repo: Repository = Depends(get_repo),
):
    """The app generates a UUID v4 on first launch and exchanges it for a 24h token.
    Calling again with the same UUID simply refreshes the token."""
    if not is_uuid4(body.user_id):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "user_id must be a lowercase UUID v4")
    user = await repo.upsert_anonymous_user(body.user_id, body.device_type, datetime.now(timezone.utc))
    return _token_response(settings, body.user_id, bool(user.get("is_registered")))


@router.post("/register", response_model=TokenResponse)
async def register(
    body: RegisterRequest,
    user_id: str = Depends(get_current_user_id),
    settings: Settings = Depends(get_settings_dep),
    repo: Repository = Depends(get_repo),
):
    """Attach an email + password to the current anonymous user for cross-device sync.
    Only a keyed hash of the email is stored."""
    user = await repo.get_user(user_id)
    if user and user.get("is_registered"):
        raise HTTPException(status.HTTP_409_CONFLICT, "This user already has an account")
    email_hash = hash_email(settings, body.email)
    if await repo.get_user_by_email_hash(email_hash):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")
    await repo.register_user(user_id, email_hash, hash_password(body.password))
    return _token_response(settings, user_id, True)


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    settings: Settings = Depends(get_settings_dep),
    repo: Repository = Depends(get_repo),
):
    user = await repo.get_user_by_email_hash(hash_email(settings, body.email))
    if not user or not verify_password(body.password, user.get("password_hash", "")):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    await repo.touch_user(user["_id"], datetime.now(timezone.utc))
    return _token_response(settings, user["_id"], True)

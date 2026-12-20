import uuid
from datetime import datetime, timedelta, timezone

import jwt

from app.security import create_access_token, decode_access_token, hash_password, is_uuid4, verify_password


def test_anonymous_session_requires_uuid4(client):
    assert client.post("/api/v1/auth/anonymous", json={"user_id": "not-a-uuid"}).status_code == 422
    assert client.post("/api/v1/auth/anonymous", json={"user_id": str(uuid.uuid1())}).status_code == 422


def test_anonymous_session_creates_user_without_pii(client, repo):
    user_id = str(uuid.uuid4())
    r = client.post("/api/v1/auth/anonymous", json={"user_id": user_id})
    assert r.status_code == 200
    body = r.json()
    assert body["user_id"] == user_id and body["is_registered"] is False
    assert set(repo.users[user_id]) == {"_id", "created_at", "is_registered", "device_type", "last_active"}


def test_uuid_generation_unique_1000():
    ids = {str(uuid.uuid4()) for _ in range(1000)}
    assert len(ids) == 1000 and all(is_uuid4(i) for i in ids)


def test_jwt_expires_after_24h(settings):
    token = create_access_token(settings, "u1")
    payload = decode_access_token(settings, token)
    assert payload["exp"] - payload["iat"] == 24 * 3600


def test_expired_token_rejected(client, settings):
    past = datetime.now(timezone.utc) - timedelta(hours=25)
    token = jwt.encode({"sub": "x", "role": "user", "iat": past, "exp": past + timedelta(hours=24)}, settings.jwt_secret, algorithm="HS256")
    r = client.get("/api/v1/mood", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401 and r.json()["detail"] == "Token expired"


def test_missing_token_rejected(client):
    assert client.get("/api/v1/mood").status_code == 401


def test_register_and_login_store_only_hashes(client, repo, auth):
    user_id, headers = auth()
    r = client.post("/api/v1/auth/register", json={"email": "Test@Example.com", "password": "longpassword"}, headers=headers)
    assert r.status_code == 200 and r.json()["is_registered"] is True
    stored = repo.users[user_id]
    assert "test@example.com" not in str(stored).lower()
    assert stored["password_hash"].startswith("scrypt$")

    r = client.post("/api/v1/auth/login", json={"email": "test@example.com", "password": "longpassword"})
    assert r.status_code == 200 and r.json()["user_id"] == user_id
    assert client.post("/api/v1/auth/login", json={"email": "test@example.com", "password": "wrong-pass"}).status_code == 401


def test_duplicate_email_rejected(client, auth):
    _, h1 = auth()
    _, h2 = auth()
    body = {"email": "dup@example.com", "password": "longpassword"}
    assert client.post("/api/v1/auth/register", json=body, headers=h1).status_code == 200
    assert client.post("/api/v1/auth/register", json=body, headers=h2).status_code == 409


def test_password_hashing_roundtrip():
    h = hash_password("secret-pass")
    assert verify_password("secret-pass", h) and not verify_password("other", h)

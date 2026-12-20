import uuid

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.db.memory import InMemoryRepository
from app.main import create_app


class FakeLLM:
    """Records what the chat pipeline sends to the LLM."""

    def __init__(self):
        self.calls = []

    async def generate(self, system_prompt, messages, language):
        self.calls.append({"system_prompt": system_prompt, "messages": messages, "language": language})
        return "fake reply", "fake"

    async def close(self):
        pass


@pytest.fixture
def settings():
    return Settings(_env_file=None, env="test", db_backend="memory", llm_provider="offline", llm_fallback_provider="offline",
                    emotion_model_dir="", embedding_model_dir="")  # keyword baseline: tests stay deterministic


@pytest.fixture
def repo():
    return InMemoryRepository()


@pytest.fixture
def llm():
    return FakeLLM()


@pytest.fixture
def client(settings, repo, llm):
    app = create_app(settings=settings, repo=repo, llm=llm)
    with TestClient(app) as c:
        yield c


@pytest.fixture
def auth(client):
    """Returns (user_id, headers) for a fresh anonymous user."""
    def _make():
        user_id = str(uuid.uuid4())
        r = client.post("/api/v1/auth/anonymous", json={"user_id": user_id, "device_type": "android"})
        assert r.status_code == 200, r.text
        return user_id, {"Authorization": f"Bearer {r.json()['access_token']}"}
    return _make

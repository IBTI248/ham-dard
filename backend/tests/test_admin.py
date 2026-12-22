from app.routers.chat_router import _ai_kind
from app.security import create_access_token
from tests.test_chat import FixedProbClassifier


def _admin(settings):
    return {"Authorization": f"Bearer {create_access_token(settings, 'admin:test', role='admin')}"}


def test_admin_requires_admin_token(client, auth):
    _, h = auth()
    assert client.get("/api/v1/admin/stats").status_code == 401
    assert client.get("/api/v1/admin/stats", headers=h).status_code == 403


def test_admin_stats_are_aggregates_only(client, auth, settings):
    user_id, h = auth()
    client.post("/api/v1/mood", json={"emotion": "sad", "intensity": 2}, headers=h)
    client.post("/api/v1/chat", json={"message": "I want to die"}, headers=h)
    admin = {"Authorization": f"Bearer {create_access_token(settings, 'admin:test', role='admin')}"}
    r = client.get("/api/v1/admin/stats", headers=admin)
    assert r.status_code == 200
    body = r.json()
    assert body["total_users"] == 1 and body["crisis_events"] == 1 and body["chat_sessions"] == 1
    assert body["crisis_events_by_trigger"] == {"keyword": 1}
    assert body["mood_distribution"] == {"sad": 1}
    assert user_id not in r.text


def test_admin_token_cannot_use_user_routes(client, settings):
    admin = {"Authorization": f"Bearer {create_access_token(settings, 'admin:test', role='admin')}"}
    assert client.get("/api/v1/mood", headers=admin).status_code == 403


def test_system_info(client, settings):
    admin = {"Authorization": f"Bearer {create_access_token(settings, 'admin:test', role='admin')}"}
    body = client.get("/api/v1/admin/system", headers=admin).json()
    assert body["rag_backend"] == "keyword-fallback" and body["emotion_classifier"] == "lexicon-baseline"


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_stats_count_check_ins_ai_and_mood_sources(client, auth, settings, llm):
    _, h = auth()
    client.post("/api/v1/chat", json={"message": "hello there"}, headers=h)
    handler = client.app.state.crisis_handler
    real, handler.classifier = handler.classifier, FixedProbClassifier(0.99)
    client.post("/api/v1/chat", json={"message": "I'm sad"}, headers=h)  # gentle check-in
    handler.classifier = real

    async def offline(system_prompt, messages, language):
        return "offline text", "offline"
    llm.generate = offline
    client.post("/api/v1/chat", json={"message": "how are you"}, headers=h)
    client.post("/api/v1/mood", json={"emotion": "happy", "intensity": 4, "source": "game"}, headers=h)
    client.post("/api/v1/mood", json={"emotion": "sad", "intensity": 2}, headers=h)

    body = client.get("/api/v1/admin/stats?days=7", headers=_admin(settings)).json()
    assert body["check_ins"] == 1 and body["crisis_events"] == 0
    assert body["ai"]["replies"] == 3 and body["ai"]["offline"] == 1 and body["ai"]["avg_reply_seconds"] is not None
    assert body["mood_by_source"] == {"game": 1, "journal": 1}
    assert len(body["daily"]) == 7
    today = body["daily"][-1]
    assert today["replies"] == 3 and today["check_ins"] == 1 and today["moods"] == {"happy": 1, "sad": 1}


def test_ai_kind_labels(settings):
    settings = settings.model_copy(update={"llm_provider": "gemini", "llm_fallback_provider": "groq"})
    assert _ai_kind("offline", settings) == "offline_ai"
    assert _ai_kind(f"gemini:{settings.gemini_model}", settings) == "main_ai"
    assert _ai_kind("gemini:some-other-model", settings) == "backup_ai"
    assert _ai_kind("groq", settings) == "backup_ai"


def test_daily_totals_never_break_chat(client, auth, repo):
    async def broken(day, counts):
        raise RuntimeError("db down")
    repo.add_daily_stats = broken
    _, h = auth()
    assert client.post("/api/v1/chat", json={"message": "hello"}, headers=h).status_code == 200


def test_system_reports_backup_ai(client, settings):
    body = client.get("/api/v1/admin/system", headers=_admin(settings)).json()
    assert body["llm_ready"] is False and body["llm_fallback_ready"] is False
    assert body["uptime_seconds"] >= 0


def test_admin_page_is_served_with_security_headers(client):
    r = client.get("/admin", follow_redirects=False)
    assert r.status_code in (301, 302, 307) and r.headers["location"] == "/admin/"
    r = client.get("/admin/")
    assert r.status_code == 200 and "Ham-Dard Admin" in r.text
    assert "frame-ancestors 'none'" in r.headers["content-security-policy"]
    assert r.headers["x-frame-options"] == "DENY" and r.headers["cache-control"] == "no-store"
    assert client.get("/admin/admin.js").status_code == 200
    # The page itself holds no data; the API still needs the admin token.
    assert client.get("/api/v1/admin/stats").status_code == 401

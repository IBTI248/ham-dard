from app.security import create_access_token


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

from datetime import datetime, timedelta, timezone

from app.security import create_access_token


def _admin(settings):
    return {"Authorization": f"Bearer {create_access_token(settings, 'admin:test', role='admin')}"}


def test_feedback_is_saved_without_the_user_id(client, auth, repo):
    user_id, h = auth()
    r = client.post("/api/v1/feedback", json={"kind": "bug", "message": "  The chart is empty  ", "rating": 3,
                                              "app_version": "1.2.0", "platform": "android"}, headers=h)
    assert r.status_code == 201
    assert r.json() == {"received": True, "urgent": False, "helplines": []}
    [item] = repo.feedback
    assert item["message"] == "The chart is empty" and item["status"] == "new" and item["rating"] == 3
    assert user_id not in str(item)


def test_feedback_needs_a_user_token(client):
    assert client.post("/api/v1/feedback", json={"kind": "bug", "message": "x"}).status_code == 401


def test_feedback_is_validated(client, auth):
    _, h = auth()
    for body in (
        {"kind": "bug", "message": ""},
        {"kind": "bug", "message": "   "},
        {"kind": "bug", "message": "x" * 1001},
        {"kind": "spam", "message": "hi"},
        {"kind": "bug", "message": "hi", "rating": 6},
    ):
        assert client.post("/api/v1/feedback", json=body, headers=h).status_code == 422, body


def test_feedback_in_danger_shows_helplines_and_is_urgent(client, auth, repo):
    _, h = auth()
    body = client.post("/api/v1/feedback", json={"kind": "other", "message": "main khudkushi karna chahta hoon"},
                       headers=h).json()
    assert body["urgent"] is True and len(body["helplines"]) > 0
    assert repo.feedback[0]["urgent"] is True


def test_feedback_daily_limit(client, auth, settings):
    _, h = auth()
    for _ in range(settings.feedback_per_day):
        assert client.post("/api/v1/feedback", json={"kind": "suggestion", "message": "idea"}, headers=h).status_code == 201
    assert client.post("/api/v1/feedback", json={"kind": "suggestion", "message": "idea"}, headers=h).status_code == 429
    _, other = auth()
    assert client.post("/api/v1/feedback", json={"kind": "suggestion", "message": "idea"}, headers=other).status_code == 201


def test_admin_inbox_status_and_delete(client, auth, settings, repo):
    _, h = auth()
    client.post("/api/v1/feedback", json={"kind": "bug", "message": "first"}, headers=h)
    client.post("/api/v1/feedback", json={"kind": "suggestion", "message": "second"}, headers=h)
    assert client.get("/api/v1/admin/feedback", headers=h).status_code == 403

    admin = _admin(settings)
    items = client.get("/api/v1/admin/feedback", headers=admin).json()["items"]
    assert [i["message"] for i in items] == ["second", "first"]
    assert client.get("/api/v1/admin/stats", headers=admin).json()["feedback_new"] == 2

    fid = items[0]["id"]
    assert client.patch(f"/api/v1/admin/feedback/{fid}", json={"status": "done"}, headers=admin).status_code == 200
    assert client.patch(f"/api/v1/admin/feedback/{fid}", json={"status": "bogus"}, headers=admin).status_code == 422
    assert client.get("/api/v1/admin/stats", headers=admin).json()["feedback_new"] == 1

    assert client.delete(f"/api/v1/admin/feedback/{fid}", headers=admin).status_code == 204
    assert client.delete(f"/api/v1/admin/feedback/{fid}", headers=admin).status_code == 404
    assert len(repo.feedback) == 1


def test_old_feedback_is_not_listed(client, auth, settings, repo):
    repo.feedback.append({"_id": "old", "kind": "bug", "message": "old", "status": "new", "urgent": False,
                          "created_at": datetime.now(timezone.utc) - timedelta(days=91)})
    items = client.get("/api/v1/admin/feedback", headers=_admin(settings)).json()["items"]
    assert items == []

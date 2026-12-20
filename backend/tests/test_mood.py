from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from app.services.insights import build_trend, build_weekly_insight


def test_log_and_list_mood(client, auth):
    _, h = auth()
    r = client.post("/api/v1/mood", json={"emotion": "anxious", "intensity": 4}, headers=h)
    assert r.status_code == 201 and r.json()["source"] == "journal"
    entries = client.get("/api/v1/mood", headers=h).json()
    assert len(entries) == 1 and entries[0]["emotion"] == "anxious"


def test_invalid_mood_rejected(client, auth):
    _, h = auth()
    assert client.post("/api/v1/mood", json={"emotion": "bored", "intensity": 3}, headers=h).status_code == 422
    assert client.post("/api/v1/mood", json={"emotion": "sad", "intensity": 6}, headers=h).status_code == 422


def test_journal_limited_to_three_per_day(client, auth):
    _, h = auth()
    for _ in range(3):
        assert client.post("/api/v1/mood", json={"emotion": "okay", "intensity": 3}, headers=h).status_code == 201
    assert client.post("/api/v1/mood", json={"emotion": "okay", "intensity": 3}, headers=h).status_code == 429
    # game/chat entries are not limited
    assert client.post("/api/v1/mood", json={"emotion": "happy", "intensity": 3, "source": "game"}, headers=h).status_code == 201


def test_users_cannot_see_or_delete_each_others_entries(client, auth):
    _, h1 = auth()
    _, h2 = auth()
    entry = client.post("/api/v1/mood", json={"emotion": "sad", "intensity": 2}, headers=h1).json()
    assert client.get("/api/v1/mood", headers=h2).json() == []
    assert client.delete(f"/api/v1/mood/{entry['entry_id']}", headers=h2).status_code == 404
    assert client.delete(f"/api/v1/mood/{entry['entry_id']}", headers=h1).status_code == 204


def test_trend_endpoint_returns_30_days(client, auth):
    _, h = auth()
    client.post("/api/v1/mood", json={"emotion": "happy", "intensity": 5}, headers=h)
    trend = client.get("/api/v1/mood/trend", headers=h).json()
    assert len(trend) == 30
    assert trend[-1]["count"] == 1 and trend[-1]["dominant_emotion"] == "happy"
    assert all(d["count"] == 0 for d in trend[:-1])


TZ = ZoneInfo("Asia/Karachi")


def _e(emotion, intensity, ts, source="journal"):
    return {"emotion": emotion, "intensity": intensity, "timestamp": ts, "source": source}


def test_trend_uses_pakistan_days():
    # 20:00 UTC on Jan 1 is 01:00 on Jan 2 in Pakistan.
    ts = datetime(2026, 1, 1, 20, 0, tzinfo=timezone.utc)
    trend = build_trend([_e("sad", 2, ts)], date(2026, 1, 2), 7, TZ)
    assert trend[-1].date == date(2026, 1, 2) and trend[-1].count == 1


def test_weekly_insight_summary():
    monday = date(2026, 3, 2)
    base = datetime(2026, 3, 2, 6, tzinfo=timezone.utc)
    entries = [
        _e("anxious", 4, base), _e("anxious", 3, base + timedelta(days=1)),
        _e("sad", 2, base + timedelta(days=1)), _e("happy", 5, base + timedelta(days=3), "game"),
    ]
    insight = build_weekly_insight(entries, monday, TZ)
    assert insight.check_in_count == 4 and insight.days_checked_in == 3
    assert insight.dominant_emotions[0].value == "anxious"
    assert insight.average_intensity == 3.5
    assert insight.sources == {"journal": 3, "game": 1}
    assert insight.week_end == date(2026, 3, 8)


def test_weekly_insight_empty():
    insight = build_weekly_insight([], date(2026, 3, 2), TZ)
    assert insight.check_in_count == 0 and insight.average_intensity is None


def test_weekly_endpoint(client, auth):
    _, h = auth()
    client.post("/api/v1/mood", json={"emotion": "stressed", "intensity": 4}, headers=h)
    r = client.get("/api/v1/mood/insights/weekly", headers=h)
    assert r.status_code == 200 and r.json()["check_in_count"] == 1

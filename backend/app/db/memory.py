"""In-memory implementation for tests and running without a database."""

import copy
from datetime import datetime
from typing import Any


class InMemoryRepository:
    def __init__(self) -> None:
        self.users: dict[str, dict[str, Any]] = {}
        self.mood: list[dict[str, Any]] = []
        self.sessions: dict[str, dict[str, Any]] = {}
        self.crisis: list[dict[str, Any]] = []
        self.daily: dict[str, dict[str, Any]] = {}
        self.feedback: list[dict[str, Any]] = []

    async def init(self) -> None:
        return None

    async def close(self) -> None:
        return None

    # users
    async def upsert_anonymous_user(self, user_id: str, device_type: str, now: datetime) -> dict[str, Any]:
        user = self.users.setdefault(user_id, {"_id": user_id, "created_at": now, "is_registered": False})
        user.update(device_type=device_type, last_active=now)
        return copy.deepcopy(user)

    async def get_user(self, user_id: str) -> dict[str, Any] | None:
        user = self.users.get(user_id)
        return copy.deepcopy(user) if user else None

    async def get_user_by_email_hash(self, email_hash: str) -> dict[str, Any] | None:
        for user in self.users.values():
            if user.get("email_hash") == email_hash:
                return copy.deepcopy(user)
        return None

    async def register_user(self, user_id: str, email_hash: str, password_hash: str) -> None:
        self.users[user_id].update(email_hash=email_hash, password_hash=password_hash, is_registered=True)

    async def touch_user(self, user_id: str, now: datetime) -> None:
        if user_id in self.users:
            self.users[user_id]["last_active"] = now

    # mood
    async def add_mood_entry(self, entry: dict[str, Any]) -> None:
        self.mood.append(copy.deepcopy(entry))

    async def list_mood_entries(self, user_id: str, since: datetime, until: datetime | None = None) -> list[dict[str, Any]]:
        rows = [
            e for e in self.mood
            if e["user_id"] == user_id and e["timestamp"] >= since and (until is None or e["timestamp"] < until)
        ]
        return sorted(copy.deepcopy(rows), key=lambda e: e["timestamp"])

    async def count_mood_entries(self, user_id: str, since: datetime, source: str | None = None) -> int:
        return sum(
            1 for e in self.mood
            if e["user_id"] == user_id and e["timestamp"] >= since and (source is None or e["source"] == source)
        )

    async def delete_mood_entry(self, user_id: str, entry_id: str) -> bool:
        before = len(self.mood)
        self.mood = [e for e in self.mood if not (e["_id"] == entry_id and e["user_id"] == user_id)]
        return len(self.mood) < before

    # chat sessions
    async def create_chat_session(self, session: dict[str, Any]) -> None:
        self.sessions[session["_id"]] = copy.deepcopy(session)

    async def get_chat_session(self, session_id: str) -> dict[str, Any] | None:
        session = self.sessions.get(session_id)
        return copy.deepcopy(session) if session else None

    async def update_chat_session(self, session_id: str, fields: dict[str, Any]) -> None:
        self.sessions[session_id].update(copy.deepcopy(fields))

    async def increment_session_emotion(self, session_id: str, emotion: str) -> None:
        counts = self.sessions[session_id].setdefault("emotion_counts", {})
        counts[emotion] = counts.get(emotion, 0) + 1

    # crisis
    async def add_crisis_event(self, event: dict[str, Any]) -> None:
        self.crisis.append(copy.deepcopy(event))

    # admin
    async def count_users(self) -> int:
        return len(self.users)

    async def count_active_users(self, since: datetime) -> int:
        return sum(1 for u in self.users.values() if u.get("last_active") and u["last_active"] >= since)

    async def count_chat_sessions(self, since: datetime) -> int:
        return sum(1 for s in self.sessions.values() if s["started_at"] >= since)

    async def list_crisis_events(self, since: datetime) -> list[dict[str, Any]]:
        return [copy.deepcopy(e) for e in self.crisis if e["timestamp"] >= since]

    async def list_all_mood_entries(self, since: datetime) -> list[dict[str, Any]]:
        return [
            {"emotion": e["emotion"], "source": e.get("source"), "timestamp": e["timestamp"]}
            for e in self.mood if e["timestamp"] >= since
        ]

    async def add_daily_stats(self, day: str, counts: dict[str, int]) -> None:
        row = self.daily.setdefault(day, {"_id": day})
        for key, n in counts.items():
            row[key] = row.get(key, 0) + n

    async def list_daily_stats(self, since_day: str) -> list[dict[str, Any]]:
        return [copy.deepcopy(r) for d, r in sorted(self.daily.items()) if d >= since_day]

    # feedback
    async def add_feedback(self, item: dict[str, Any]) -> None:
        self.feedback.append(copy.deepcopy(item))

    async def list_feedback(self, since: datetime, limit: int = 200) -> list[dict[str, Any]]:
        rows = [f for f in self.feedback if f["created_at"] >= since]
        return copy.deepcopy(sorted(rows, key=lambda f: f["created_at"], reverse=True)[:limit])

    async def update_feedback_status(self, feedback_id: str, status: str) -> bool:
        for f in self.feedback:
            if f["_id"] == feedback_id:
                f["status"] = status
                return True
        return False

    async def delete_feedback(self, feedback_id: str) -> bool:
        before = len(self.feedback)
        self.feedback = [f for f in self.feedback if f["_id"] != feedback_id]
        return len(self.feedback) < before

"""MongoDB Atlas implementation using PyMongo's native async client."""

from datetime import datetime
from typing import Any

from pymongo import ASCENDING, DESCENDING, AsyncMongoClient, ReturnDocument

from app.db.base import FEEDBACK_KEEP_DAYS


class MongoRepository:
    def __init__(self, uri: str, db_name: str):
        self._client = AsyncMongoClient(uri, tz_aware=True, uuidRepresentation="standard")
        self._db = self._client[db_name]
        self.users = self._db["users"]
        self.mood = self._db["mood_entries"]
        self.sessions = self._db["chat_sessions"]
        self.crisis = self._db["crisis_events"]
        self.daily = self._db["daily_stats"]
        self.feedback = self._db["feedback"]

    async def init(self) -> None:
        await self.mood.create_index([("user_id", ASCENDING), ("timestamp", ASCENDING)])
        await self.users.create_index("email_hash", unique=True, sparse=True)
        await self.users.create_index("last_active")
        await self.sessions.create_index("started_at")
        await self.crisis.create_index("timestamp")
        # MongoDB deletes feedback by itself once it is FEEDBACK_KEEP_DAYS old.
        await self.feedback.create_index("created_at", expireAfterSeconds=FEEDBACK_KEEP_DAYS * 24 * 3600)

    async def close(self) -> None:
        await self._client.close()

    # users
    async def upsert_anonymous_user(self, user_id: str, device_type: str, now: datetime) -> dict[str, Any]:
        return await self.users.find_one_and_update(
            {"_id": user_id},
            {
                "$setOnInsert": {"created_at": now, "is_registered": False},
                "$set": {"device_type": device_type, "last_active": now},
            },
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )

    async def get_user(self, user_id: str) -> dict[str, Any] | None:
        return await self.users.find_one({"_id": user_id})

    async def get_user_by_email_hash(self, email_hash: str) -> dict[str, Any] | None:
        return await self.users.find_one({"email_hash": email_hash})

    async def register_user(self, user_id: str, email_hash: str, password_hash: str) -> None:
        await self.users.update_one(
            {"_id": user_id},
            {"$set": {"email_hash": email_hash, "password_hash": password_hash, "is_registered": True}},
        )

    async def touch_user(self, user_id: str, now: datetime) -> None:
        await self.users.update_one({"_id": user_id}, {"$set": {"last_active": now}})

    # mood
    async def add_mood_entry(self, entry: dict[str, Any]) -> None:
        await self.mood.insert_one(dict(entry))

    async def list_mood_entries(self, user_id: str, since: datetime, until: datetime | None = None) -> list[dict[str, Any]]:
        query: dict[str, Any] = {"user_id": user_id, "timestamp": {"$gte": since}}
        if until is not None:
            query["timestamp"]["$lt"] = until
        return await self.mood.find(query).sort("timestamp", ASCENDING).to_list(None)

    async def count_mood_entries(self, user_id: str, since: datetime, source: str | None = None) -> int:
        query: dict[str, Any] = {"user_id": user_id, "timestamp": {"$gte": since}}
        if source:
            query["source"] = source
        return await self.mood.count_documents(query)

    async def delete_mood_entry(self, user_id: str, entry_id: str) -> bool:
        result = await self.mood.delete_one({"_id": entry_id, "user_id": user_id})
        return result.deleted_count == 1

    # chat sessions
    async def create_chat_session(self, session: dict[str, Any]) -> None:
        await self.sessions.insert_one(dict(session))

    async def get_chat_session(self, session_id: str) -> dict[str, Any] | None:
        return await self.sessions.find_one({"_id": session_id})

    async def update_chat_session(self, session_id: str, fields: dict[str, Any]) -> None:
        await self.sessions.update_one({"_id": session_id}, {"$set": fields})

    async def increment_session_emotion(self, session_id: str, emotion: str) -> None:
        await self.sessions.update_one({"_id": session_id}, {"$inc": {f"emotion_counts.{emotion}": 1}})

    # crisis
    async def add_crisis_event(self, event: dict[str, Any]) -> None:
        await self.crisis.insert_one(dict(event))

    # admin
    async def count_users(self) -> int:
        return await self.users.count_documents({})

    async def count_active_users(self, since: datetime) -> int:
        return await self.users.count_documents({"last_active": {"$gte": since}})

    async def count_chat_sessions(self, since: datetime) -> int:
        return await self.sessions.count_documents({"started_at": {"$gte": since}})

    async def list_crisis_events(self, since: datetime) -> list[dict[str, Any]]:
        return await self.crisis.find({"timestamp": {"$gte": since}}).to_list(None)

    async def list_all_mood_entries(self, since: datetime) -> list[dict[str, Any]]:
        return await self.mood.find({"timestamp": {"$gte": since}}, {"emotion": 1, "source": 1, "timestamp": 1}).to_list(None)

    async def add_daily_stats(self, day: str, counts: dict[str, int]) -> None:
        await self.daily.update_one({"_id": day}, {"$inc": counts}, upsert=True)

    async def list_daily_stats(self, since_day: str) -> list[dict[str, Any]]:
        return await self.daily.find({"_id": {"$gte": since_day}}).sort("_id", ASCENDING).to_list(None)

    # feedback
    async def add_feedback(self, item: dict[str, Any]) -> None:
        await self.feedback.insert_one(dict(item))

    async def list_feedback(self, since: datetime, limit: int = 200) -> list[dict[str, Any]]:
        cursor = self.feedback.find({"created_at": {"$gte": since}}).sort("created_at", DESCENDING).limit(limit)
        return await cursor.to_list(None)

    async def update_feedback_status(self, feedback_id: str, status: str) -> bool:
        result = await self.feedback.update_one({"_id": feedback_id}, {"$set": {"status": status}})
        return result.matched_count == 1

    async def delete_feedback(self, feedback_id: str) -> bool:
        result = await self.feedback.delete_one({"_id": feedback_id})
        return result.deleted_count == 1

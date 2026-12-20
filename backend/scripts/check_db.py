"""Check the MongoDB connection configured in .env.

Usage (from backend/):  .venv/bin/python -m scripts.check_db

Pings the cluster, creates the app's indexes, does a write/read/delete on a
throwaway collection, and prints what it finds. Never prints the URI/password.
"""

import asyncio
import sys
import uuid
from datetime import datetime, timezone

from pymongo.errors import ConfigurationError, OperationFailure, ServerSelectionTimeoutError

from app.config import get_settings
from app.db.mongo import MongoRepository


async def main() -> int:
    s = get_settings()
    if s.db_backend != "mongo":
        print("DB_BACKEND is not 'mongo' in .env — nothing to check.")
        return 1
    if "<user>" in s.mongodb_uri or "<password>" in s.mongodb_uri:
        print("MONGODB_URI still has the <user>/<password> placeholders. Paste your Atlas connection string into .env.")
        return 1

    try:
        repo = MongoRepository(s.mongodb_uri, s.mongodb_db)
    except ConfigurationError as exc:
        print(f"Bad connection string: {exc}")
        return 1
    try:
        await repo._db.command("ping")
        print(f"✓ Connected to Atlas, database '{s.mongodb_db}'")
        await repo.init()
        print("✓ Indexes created")

        probe = repo._db["_connection_check"]
        doc_id = str(uuid.uuid4())
        await probe.insert_one({"_id": doc_id, "at": datetime.now(timezone.utc)})
        found = await probe.find_one({"_id": doc_id})
        await probe.drop()
        print(f"✓ Write/read/delete works (timezone-aware: {found['at'].tzinfo is not None})")

        for name in ("users", "mood_entries", "chat_sessions", "crisis_events"):
            print(f"  {name}: {await repo._db[name].count_documents({})} docs")
        return 0
    except ServerSelectionTimeoutError:
        print("✗ Could not reach the cluster. Usually: your IP is not in Atlas Network Access, or no internet.")
        return 1
    except OperationFailure as exc:
        if exc.code == 18 or "auth" in str(exc).lower():
            print("✗ Authentication failed: check the database user's username/password in MONGODB_URI.")
            print("  (Special characters like @ : / ? # in the password must be URL-encoded.)")
        else:
            print(f"✗ MongoDB error: {exc.details.get('errmsg') if exc.details else exc}")
        return 1
    finally:
        await repo.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))

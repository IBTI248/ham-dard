from app.config import Settings
from app.db.base import Repository


def create_repository(settings: Settings) -> Repository:
    if settings.db_backend == "mongo":
        from app.db.mongo import MongoRepository

        return MongoRepository(settings.mongodb_uri, settings.mongodb_db)
    from app.db.memory import InMemoryRepository

    return InMemoryRepository()

from typing import Optional
import asyncio
import logging
import motor.motor_asyncio
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "notes_api"


@lru_cache
def get_settings() -> Settings:
    return Settings()


class Database:
    def __init__(self, uri: str, db_name: str):
        self.client = motor.motor_asyncio.AsyncIOMotorClient(uri)
        self.db = self.client[db_name]

    @property
    def organizations(self):
        return self.db["organizations"]

    @property
    def users(self):
        return self.db["users"]

    @property
    def notes(self):
        return self.db["notes"]


_db: Optional[Database] = None


def get_db() -> Database:
    global _db
    if _db is None:
        s = get_settings()
        _db = Database(s.mongodb_uri, s.mongodb_db)
    return _db


async def ensure_indexes():
    """Ensure MongoDB is reachable and indexes exist.

    This function now pings MongoDB with retries to avoid unhandled
    ServerSelectionTimeoutError when the DB isn't ready at app startup.
    """
    logger = logging.getLogger("app.db")
    db = get_db()

    # Wait for MongoDB to be ready with exponential backoff
    attempts = 0
    max_attempts = 30
    delay = 1.0
    while attempts < max_attempts:
        attempts += 1
        try:
            await db.client.admin.command("ping")
            break
        except Exception as e:
            if attempts >= max_attempts:
                logger.error(
                    "MongoDB not available after %s attempts: %s", attempts, e
                )
                return
            logger.warning(
                "MongoDB not ready (attempt %s/%s): %s; retrying in %.1fs",
                attempts,
                max_attempts,
                e,
                delay,
            )
            await asyncio.sleep(delay)
            delay = min(delay * 1.5, 5.0)

    try:
        await db.organizations.create_index("name", unique=True)
        await db.users.create_index([("org_id", 1), ("role", 1)])
        await db.users.create_index([("org_id", 1), ("_id", 1)])
        await db.notes.create_index([("org_id", 1), ("created_at", -1)])
        await db.notes.create_index([("org_id", 1), ("author_id", 1)])
        logger.info("MongoDB indexes ensured")
    except Exception as e:
        logger.exception("Failed to ensure indexes: %s", e)

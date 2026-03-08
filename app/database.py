from __future__ import annotations
import logging
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import get_settings

logger = logging.getLogger(__name__)
_client: AsyncIOMotorClient | None = None

async def connect_db() -> None:
    global _client
    settings = get_settings()
    _client = AsyncIOMotorClient(settings.mongo_uri)
    await _client.admin.command("ping")
    logger.info("MongoDB connected")

async def close_db() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None

def get_database() -> AsyncIOMotorDatabase:
    if _client is None:
        raise RuntimeError("Database not initialised.")
    return _client[get_settings().mongo_db_name]

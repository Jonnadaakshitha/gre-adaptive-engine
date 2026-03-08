from __future__ import annotations
import logging
from typing import Any
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.schemas import QuestionCreate, QuestionDB

logger = logging.getLogger(__name__)
COLLECTION = "questions"

class QuestionService:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._col = db[COLLECTION]

    async def create(self, payload: QuestionCreate) -> QuestionDB:
        doc = payload.model_dump()
        result = await self._col.insert_one(doc)
        doc["_id"] = result.inserted_id
        return QuestionDB(**doc)

    async def seed_many(self, payloads: list[QuestionCreate]) -> list[str]:
        docs = [p.model_dump() for p in payloads]
        result = await self._col.insert_many(docs)
        return [str(oid) for oid in result.inserted_ids]

    async def get_by_id(self, question_id: str) -> QuestionDB | None:
        doc = await self._col.find_one({"_id": ObjectId(question_id)})
        return QuestionDB(**doc) if doc else None

    async def find_nearest_difficulty(self, target_difficulty: float, exclude_ids: list[str]) -> QuestionDB | None:
        exclude_oids = [ObjectId(eid) for eid in exclude_ids if ObjectId.is_valid(eid)]
        pipeline: list[dict[str, Any]] = [
            {"$match": {"_id": {"$nin": exclude_oids}}},
            {"$addFields": {"_diff_distance": {"$abs": {"$subtract": ["$difficulty", target_difficulty]}}}},
            {"$sort": {"_diff_distance": 1}},
            {"$limit": 1},
            {"$project": {"_diff_distance": 0}},
        ]
        async for doc in self._col.aggregate(pipeline):
            return QuestionDB(**doc)
        return None

    async def count(self) -> int:
        return await self._col.count_documents({})

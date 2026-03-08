from __future__ import annotations
import logging
from datetime import datetime, timezone
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.config import get_settings
from app.models.schemas import ResponseRecord, UserSessionDB
from app.services.irt_engine import IRTEngine
from app.services.question_service import QuestionService

logger = logging.getLogger(__name__)
COLLECTION = "sessions"

class SessionService:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._col = db[COLLECTION]
        self._question_svc = QuestionService(db)
        self._irt = IRTEngine()
        self._settings = get_settings()

    async def create_session(self, user_id: str | None = None) -> UserSessionDB:
        doc = {
            "user_id": user_id,
            "theta": self._settings.irt_theta_init,
            "responses": [],
            "is_active": True,
            "started_at": datetime.now(timezone.utc),
            "completed_at": None,
            "report": None,
        }
        result = await self._col.insert_one(doc)
        doc["_id"] = result.inserted_id
        return UserSessionDB(**doc)

    async def get_session(self, session_id: str) -> UserSessionDB | None:
        if not ObjectId.is_valid(session_id):
            return None
        doc = await self._col.find_one({"_id": ObjectId(session_id)})
        return UserSessionDB(**doc) if doc else None

    async def get_next_question(self, session: UserSessionDB):
        answered_ids = [r.question_id for r in session.responses]
        target_difficulty = self._irt.select_difficulty(session.theta)
        return await self._question_svc.find_nearest_difficulty(target_difficulty, answered_ids)

    async def submit_answer(self, session: UserSessionDB, question_id: str, student_answer: str):
        question = await self._question_svc.get_by_id(question_id)
        if question is None:
            raise ValueError(f"Question {question_id!r} not found.")

        is_correct = student_answer.strip() == question.correct_answer.strip()
        theta_before = session.theta
        theta_after = self._irt.update_theta(theta_before, question.difficulty, is_correct)

        record = ResponseRecord(
            question_id=question_id,
            topic=question.topic,
            difficulty=question.difficulty,
            is_correct=is_correct,
            theta_before=theta_before,
            theta_after=theta_after,
        )

        questions_answered = len(session.responses) + 1
        session_complete = questions_answered >= self._settings.irt_session_length

        update_payload: dict = {
            "$set": {"theta": theta_after},
            "$push": {"responses": record.model_dump()},
        }
        if session_complete:
            update_payload["$set"]["is_active"] = False
            update_payload["$set"]["completed_at"] = datetime.now(timezone.utc)

        await self._col.update_one({"_id": ObjectId(str(session.id))}, update_payload)
        updated_session = await self.get_session(str(session.id))
        assert updated_session is not None
        return updated_session, is_correct

    async def attach_report(self, session_id: str, report_text: str) -> None:
        await self._col.update_one(
            {"_id": ObjectId(session_id)},
            {"$set": {"report": report_text}},
        )

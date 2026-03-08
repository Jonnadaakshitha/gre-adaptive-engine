from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database import get_database
from app.services.ai_service import AIService
from app.services.question_service import QuestionService
from app.services.session_service import SessionService

def get_db() -> AsyncIOMotorDatabase:
    return get_database()

def get_question_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> QuestionService:
    return QuestionService(db)

def get_session_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> SessionService:
    return SessionService(db)

def get_ai_service() -> AIService:
    return AIService()

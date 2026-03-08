from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, status
from app.api.dependencies import get_question_service
from app.models.schemas import QuestionCreate, QuestionDB
from app.services.question_service import QuestionService

router = APIRouter(prefix="/questions", tags=["Questions"])

@router.post("/", response_model=QuestionDB, status_code=201)
async def create_question(payload: QuestionCreate, svc: QuestionService = Depends(get_question_service)) -> QuestionDB:
    return await svc.create(payload)

@router.post("/seed", response_model=list[str], status_code=201)
async def seed_questions(payloads: list[QuestionCreate], svc: QuestionService = Depends(get_question_service)) -> list[str]:
    if not payloads:
        raise HTTPException(status_code=422, detail="Payload list must not be empty.")
    return await svc.seed_many(payloads)

@router.get("/{question_id}", response_model=QuestionDB)
async def get_question(question_id: str, svc: QuestionService = Depends(get_question_service)) -> QuestionDB:
    question = await svc.get_by_id(question_id)
    if question is None:
        raise HTTPException(status_code=404, detail=f"Question '{question_id}' not found.")
    return question

@router.get("/", response_model=dict)
async def question_stats(svc: QuestionService = Depends(get_question_service)) -> dict:
    return {"total_questions": await svc.count()}

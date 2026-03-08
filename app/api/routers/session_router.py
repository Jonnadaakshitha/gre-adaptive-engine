from __future__ import annotations
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from app.api.dependencies import get_ai_service, get_session_service
from app.config import get_settings
from app.models.schemas import (
    NextQuestionResponse, ReportResponse, SessionStartResponse,
    SubmitAnswerRequest, SubmitAnswerResponse, UserSessionCreate,
)
from app.services.ai_service import AIService
from app.services.session_service import SessionService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/session", tags=["Session"])

async def _get_active_session(session_id: str, svc: SessionService):
    session = await svc.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found.")
    return session

@router.post("/start", response_model=SessionStartResponse, status_code=201)
async def start_session(
    payload: UserSessionCreate = UserSessionCreate(),
    svc: SessionService = Depends(get_session_service),
) -> SessionStartResponse:
    session = await svc.create_session(user_id=payload.user_id)
    return SessionStartResponse(
        session_id=str(session.id),
        theta=session.theta,
        message="Session started. Call GET /session/{id}/next for your first question.",
    )

@router.get("/{session_id}/next", response_model=NextQuestionResponse)
async def get_next_question(
    session_id: str,
    svc: SessionService = Depends(get_session_service),
) -> NextQuestionResponse:
    settings = get_settings()
    session = await _get_active_session(session_id, svc)
    if not session.is_active:
        raise HTTPException(status_code=410, detail=f"Session complete. Call GET /session/{session_id}/report.")
    question = await svc.get_next_question(session)
    if question is None:
        raise HTTPException(status_code=404, detail="No more questions available.")
    questions_answered = len(session.responses)
    return NextQuestionResponse(
        question_id=str(question.id),
        text=question.text,
        options=question.options,
        topic=question.topic,
        difficulty=question.difficulty,
        questions_answered=questions_answered,
        questions_remaining=settings.irt_session_length - questions_answered,
    )

@router.post("/{session_id}/submit", response_model=SubmitAnswerResponse)
async def submit_answer(
    session_id: str,
    body: SubmitAnswerRequest,
    svc: SessionService = Depends(get_session_service),
) -> SubmitAnswerResponse:
    session = await _get_active_session(session_id, svc)
    if not session.is_active:
        raise HTTPException(status_code=410, detail="Session already complete.")
    try:
        updated_session, is_correct = await svc.submit_answer(
            session=session, question_id=body.question_id, student_answer=body.answer,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return SubmitAnswerResponse(
        is_correct=is_correct,
        theta_before=session.theta,
        theta_after=updated_session.theta,
        questions_answered=len(updated_session.responses),
        session_complete=not updated_session.is_active,
    )

@router.get("/{session_id}/report", response_model=ReportResponse)
async def get_report(
    session_id: str,
    svc: SessionService = Depends(get_session_service),
    ai_svc: AIService = Depends(get_ai_service),
) -> ReportResponse:
    settings = get_settings()
    session = await _get_active_session(session_id, svc)
    if len(session.responses) < settings.irt_session_length:
        raise HTTPException(
            status_code=403,
            detail=f"{settings.irt_session_length - len(session.responses)} question(s) remaining before report is available.",
        )
    study_plan = session.report
    if not study_plan:
        study_plan = await ai_svc.generate_study_plan(session)
        await svc.attach_report(session_id, study_plan)
    correct = sum(1 for r in session.responses if r.is_correct)
    accuracy = round(correct / len(session.responses), 4)
    return ReportResponse(
        session_id=session_id,
        theta_final=session.theta,
        questions_answered=len(session.responses),
        accuracy=accuracy,
        study_plan=study_plan,
    )

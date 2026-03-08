from __future__ import annotations
from datetime import datetime, timezone
from typing import Any
from bson import ObjectId
from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import core_schema

class PyObjectId(str):
    @classmethod
    def validate(cls, value: Any) -> str:
        if isinstance(value, ObjectId):
            return str(value)
        if ObjectId.is_valid(value):
            return str(value)
        raise ValueError(f"Invalid ObjectId: {value!r}")

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        return core_schema.no_info_plain_validator_function(
            cls.validate,
            serialization=core_schema.to_string_ser_schema(),
        )

    @classmethod
    def __get_pydantic_json_schema__(cls, schema, handler) -> JsonSchemaValue:
        return {"type": "string", "example": "507f1f77bcf86cd799439011"}

class QuestionCreate(BaseModel):
    text: str = Field(..., min_length=10)
    options: list[str] = Field(..., min_length=2, max_length=6)
    correct_answer: str
    topic: str
    tags: list[str] = Field(default_factory=list)
    difficulty: float = Field(..., ge=0.1, le=1.0)

    @field_validator("correct_answer")
    @classmethod
    def correct_answer_in_options(cls, v: str, info) -> str:
        options = info.data.get("options", [])
        if options and v not in options:
            raise ValueError("`correct_answer` must be one of the provided `options`.")
        return v

class QuestionDB(QuestionCreate):
    id: PyObjectId = Field(alias="_id")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    model_config = ConfigDict(populate_by_name=True)

class ResponseRecord(BaseModel):
    question_id: str
    topic: str
    difficulty: float
    is_correct: bool
    theta_before: float
    theta_after: float
    answered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserSessionCreate(BaseModel):
    user_id: str | None = None

class UserSessionDB(BaseModel):
    id: PyObjectId = Field(alias="_id")
    user_id: str | None = None
    theta: float
    responses: list[ResponseRecord] = Field(default_factory=list)
    is_active: bool = True
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None
    report: str | None = None
    model_config = ConfigDict(populate_by_name=True)

class SessionStartResponse(BaseModel):
    session_id: str
    theta: float
    message: str

class NextQuestionResponse(BaseModel):
    question_id: str
    text: str
    options: list[str]
    topic: str
    difficulty: float
    questions_answered: int
    questions_remaining: int

class SubmitAnswerRequest(BaseModel):
    question_id: str
    answer: str

class SubmitAnswerResponse(BaseModel):
    is_correct: bool
    theta_before: float
    theta_after: float
    questions_answered: int
    session_complete: bool

class ReportResponse(BaseModel):
    session_id: str
    theta_final: float
    questions_answered: int
    accuracy: float
    study_plan: str

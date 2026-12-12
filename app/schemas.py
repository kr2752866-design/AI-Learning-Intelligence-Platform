
from pydantic import BaseModel, Field


class StudyPlanRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)
    days: int = Field(default=7, ge=1, le=60)
    daily_hours: float = Field(default=2.0, gt=0.25, le=12.0)


class StudyPlanResponse(BaseModel):
    topic: str
    days: int
    daily_hours: float
    plan_markdown: str


class QuizGenerateRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)
    num_questions: int = Field(default=5, ge=1, le=10)


class QuizSubmitRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)
    score: int = Field(..., ge=0)
    total_questions: int = Field(..., ge=1)


class DoubtRequest(BaseModel):
    doubt: str = Field(..., min_length=3, max_length=2000)
    context: str = Field(default="", max_length=1500)
    topic: str = Field(default="General", max_length=200)


class DoubtResponse(BaseModel):
    topic: str
    answer: str
    
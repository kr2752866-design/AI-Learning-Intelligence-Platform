from fastapi import Depends, FastAPI, Header, HTTPException, status
from app.analytics import get_performance_analytics, save_quiz_result
from app.ai_engine import generate_quiz, generate_study_plan, solve_doubt
from app.config import get_settings
from app.database import init_db
from app.schemas import (
    DoubtRequest,
    DoubtResponse,
    QuizGenerateRequest,
    QuizSubmitRequest,
    StudyPlanRequest,
    StudyPlanResponse,
)

app = FastAPI(title="LearnOS API", version="1.0.0")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


def verify_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> None:
    settings = get_settings()
    if not settings.LEARNOS_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Server API key configured nahi hai.",
        )
    if x_api_key != settings.LEARNOS_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid ya missing X-API-Key header.",
        )


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "LearnOS"}


@app.post("/study-plan", response_model=StudyPlanResponse, dependencies=[Depends(verify_api_key)])
def create_study_plan(payload: StudyPlanRequest) -> StudyPlanResponse:
    plan = generate_study_plan(
        topic=payload.topic,
        days=payload.days,
        daily_hours=payload.daily_hours,
    )
    return StudyPlanResponse(
        topic=payload.topic,
        days=payload.days,
        daily_hours=payload.daily_hours,
        plan_markdown=plan,
    )


@app.post("/quiz/generate", dependencies=[Depends(verify_api_key)])
def create_quiz(payload: QuizGenerateRequest) -> dict:
    questions = generate_quiz(topic=payload.topic, num_questions=payload.num_questions)
    return {"topic": payload.topic, "questions": questions}


@app.post("/quiz/submit", dependencies=[Depends(verify_api_key)])
def submit_quiz(payload: QuizSubmitRequest) -> dict:
    if payload.score > payload.total_questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Score total_questions se bada nahi ho sakta.",
        )
    accuracy = save_quiz_result(
        topic=payload.topic,
        score=payload.score,
        total_questions=payload.total_questions,
    )
    return {"status": "saved", "accuracy_pct": accuracy}


@app.post("/doubt/solve", response_model=DoubtResponse, dependencies=[Depends(verify_api_key)])
def ask_doubt(payload: DoubtRequest) -> DoubtResponse:
    answer = solve_doubt(doubt=payload.doubt, context=payload.context)
    return DoubtResponse(topic=payload.topic, answer=answer)


@app.get("/analytics", dependencies=[Depends(verify_api_key)])
def analytics_overview() -> dict:
    return get_performance_analytics()

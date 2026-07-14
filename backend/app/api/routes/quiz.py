from fastapi import APIRouter, Query

from app.models.schemas import QuizResponse
from app.services.quiz_service import generate_quiz

router = APIRouter()


@router.get("/quiz", response_model=QuizResponse)
async def get_quiz(paper_id: str = Query(..., min_length=1)) -> QuizResponse:
    return await generate_quiz(paper_id)


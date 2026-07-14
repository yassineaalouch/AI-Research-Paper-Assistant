from fastapi import APIRouter, Query

from app.models.schemas import KeywordsResponse
from app.services.keywords_service import extract_keywords

router = APIRouter()


@router.get("/keywords", response_model=KeywordsResponse)
async def get_keywords(paper_id: str = Query(..., min_length=1)) -> KeywordsResponse:
    return await extract_keywords(paper_id)


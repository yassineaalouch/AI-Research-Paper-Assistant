from fastapi import APIRouter, Query

from app.models.schemas import ResearchIdeasResponse
from app.services.research_ideas_service import generate_research_ideas

router = APIRouter()


@router.get("/research-ideas", response_model=ResearchIdeasResponse)
async def get_research_ideas(
    paper_id: str = Query(..., min_length=1),
) -> ResearchIdeasResponse:
    return await generate_research_ideas(paper_id)


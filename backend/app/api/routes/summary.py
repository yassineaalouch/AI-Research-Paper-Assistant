from fastapi import APIRouter, Query

from app.models.schemas import SummaryResponse
from app.services.summary_service import build_summary

router = APIRouter()


@router.get("/summary", response_model=SummaryResponse)
async def get_summary(paper_id: str = Query(..., min_length=1)) -> SummaryResponse:
    return await build_summary(paper_id)


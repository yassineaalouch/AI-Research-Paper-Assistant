from fastapi import APIRouter, Query
from sse_starlette import EventSourceResponse

from app.models.schemas import ChatHistoryResponse, ChatRequest
from app.services.chat_history_service import get_chat_history
from app.services.chat_service import stream_chat_response

router = APIRouter()


@router.post("/chat")
async def chat_with_paper(payload: ChatRequest) -> EventSourceResponse:
    return EventSourceResponse(stream_chat_response(payload))


@router.get("/chat/history", response_model=ChatHistoryResponse)
async def chat_history(paper_id: str = Query(..., min_length=1)) -> ChatHistoryResponse:
    return get_chat_history(paper_id)


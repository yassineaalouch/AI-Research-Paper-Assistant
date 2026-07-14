from datetime import UTC, datetime
from uuid import uuid4

from app.models.schemas import ChatHistoryItem, ChatHistoryResponse
from app.utils.artifacts import append_chat_entry, load_chat_entries
from app.utils.storage import ensure_paper_exists


def save_chat_message(
    paper_id: str,
    question: str,
    answer: str,
    citations: list[dict],
) -> ChatHistoryItem:
    paper_dir = ensure_paper_exists(paper_id)
    item = ChatHistoryItem(
        id=str(uuid4()),
        question=question,
        answer=answer,
        citations=citations,
        created_at=datetime.now(UTC),
    )
    append_chat_entry(paper_dir, item.model_dump(mode="json"))
    return item


def get_chat_history(paper_id: str) -> ChatHistoryResponse:
    paper_dir = ensure_paper_exists(paper_id)
    entries = load_chat_entries(paper_dir)
    messages = [ChatHistoryItem.model_validate(entry) for entry in entries]
    return ChatHistoryResponse(paper_id=paper_id, messages=messages)

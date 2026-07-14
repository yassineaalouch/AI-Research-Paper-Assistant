from app.models.schemas import QuizItem, QuizResponse
from app.prompts.templates import QUIZ_PROMPT
from app.services.llm.client import generate_json
from app.utils.artifacts import load_artifact, save_artifact
from app.utils.paper_context import load_full_text
from app.utils.storage import ensure_paper_exists
from app.utils.text import coerce_str_list


async def generate_quiz(paper_id: str) -> QuizResponse:
    paper_dir = ensure_paper_exists(paper_id)
    cached = load_artifact(paper_dir, "quiz", QuizResponse)
    if cached:
        return cached

    paper_text = load_full_text(paper_dir)
    payload = await generate_json(QUIZ_PROMPT.format(paper_text=paper_text[:30000]), list_key="items")
    raw_items = payload.get("items", [])
    if not isinstance(raw_items, list):
        raw_items = []
    items = [
        QuizItem(
            question=str(item.get("question", "")),
            options=coerce_str_list(item.get("options")),
            answer=str(item.get("answer", "")),
            explanation=str(item.get("explanation", "")),
        )
        for item in raw_items[:10]
        if isinstance(item, dict)
    ]
    response = QuizResponse(paper_id=paper_id, items=items)
    save_artifact(paper_dir, "quiz", response)
    return response

from app.models.schemas import ChatHistoryItem, ChatHistoryResponse, KeywordsResponse
from app.prompts.templates import KEYWORDS_PROMPT
from app.services.llm.client import generate_json
from app.utils.artifacts import load_artifact, save_artifact
from app.utils.paper_context import load_full_text
from app.utils.storage import ensure_paper_exists
from app.utils.text import coerce_str_list


async def extract_keywords(paper_id: str) -> KeywordsResponse:
    paper_dir = ensure_paper_exists(paper_id)
    cached = load_artifact(paper_dir, "keywords", KeywordsResponse)
    if cached:
        return cached

    paper_text = load_full_text(paper_dir)
    payload = await generate_json(
        KEYWORDS_PROMPT.format(paper_text=paper_text[:30000]),
        list_key="keywords",
    )
    response = KeywordsResponse(
        paper_id=paper_id,
        authors=coerce_str_list(payload.get("authors")),
        institution=coerce_str_list(payload.get("institution")),
        datasets=coerce_str_list(payload.get("datasets")),
        models=coerce_str_list(payload.get("models")),
        metrics=coerce_str_list(payload.get("metrics")),
        keywords=coerce_str_list(payload.get("keywords")),
    )
    save_artifact(paper_dir, "keywords", response)
    return response

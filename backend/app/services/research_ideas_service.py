from app.models.schemas import ResearchIdeasResponse
from app.prompts.templates import RESEARCH_IDEAS_PROMPT
from app.services.llm.client import generate_json
from app.utils.artifacts import load_artifact, save_artifact
from app.utils.paper_context import load_full_text
from app.utils.storage import ensure_paper_exists


async def generate_research_ideas(paper_id: str) -> ResearchIdeasResponse:
    paper_dir = ensure_paper_exists(paper_id)
    cached = load_artifact(paper_dir, "research_ideas", ResearchIdeasResponse)
    if cached:
        return cached

    paper_text = load_full_text(paper_dir)
    payload = await generate_json(
        RESEARCH_IDEAS_PROMPT.format(paper_text=paper_text[:30000]),
        list_key="ideas",
    )
    ideas = payload.get("ideas", [])
    if isinstance(ideas, str):
        ideas = [ideas]
    response = ResearchIdeasResponse(
        paper_id=paper_id,
        ideas=[str(item) for item in ideas][:5],
    )
    save_artifact(paper_dir, "research_ideas", response)
    return response

from app.models.schemas import SummaryResponse, SummarySection
from app.prompts.templates import SUMMARY_PROMPT
from app.services.llm.client import generate_json
from app.utils.artifacts import load_artifact, save_artifact
from app.utils.paper_context import load_full_text
from app.utils.storage import ensure_paper_exists
from app.utils.text import coerce_text


async def build_summary(paper_id: str) -> SummaryResponse:
    paper_dir = ensure_paper_exists(paper_id)
    cached = load_artifact(paper_dir, "summary", SummaryResponse)
    if cached:
        return cached

    paper_text = load_full_text(paper_dir)
    payload = await generate_json(SUMMARY_PROMPT.format(paper_text=paper_text[:30000]))

    section_keys = [
        ("Abstract Summary", "abstract_summary"),
        ("Main Contributions", "main_contributions"),
        ("Methodology", "methodology"),
        ("Experiments", "experiments"),
        ("Results", "results"),
        ("Limitations", "limitations"),
        ("Future Work", "future_work"),
    ]
    sections = [
        SummarySection(title=title, content=coerce_text(payload.get(key)))
        for title, key in section_keys
    ]
    markdown = "\n\n".join(f"## {item.title}\n{item.content}" for item in sections)
    response = SummaryResponse(paper_id=paper_id, sections=sections, markdown=markdown)
    save_artifact(paper_dir, "summary", response)
    return response

import json
from collections.abc import AsyncGenerator

from app.core.errors import APIError
from app.models.schemas import ChatRequest, Citation
from app.prompts.templates import CHAT_PROMPT
from app.services.chat_history_service import save_chat_message
from app.services.llm.client import stream_text
from app.utils.paper_context import build_context_for_paper
from app.utils.storage import ensure_paper_exists


async def stream_chat_response(payload: ChatRequest) -> AsyncGenerator[dict[str, str], None]:
    paper_dir = ensure_paper_exists(payload.paper_id)
    try:
        context, docs = await build_context_for_paper(paper_dir, payload.message)
        prompt = CHAT_PROMPT.format(context=context, question=payload.message)
        answer_parts: list[str] = []
        async for token in stream_text(prompt):
            answer_parts.append(token)
            yield {"event": "token", "data": token}

        citations = [
            Citation(
                chunk_id=str(chunk.metadata.get("chunk_id", "")),
                page=int(chunk.metadata.get("page", -1)),
                score=float(chunk.metadata.get("score", 0.0)),
            ).model_dump()
            for chunk in docs
        ]
        answer = "".join(answer_parts)
        save_chat_message(payload.paper_id, payload.message, answer, citations)
        final_payload = {"answer": answer, "citations": citations}
        yield {"event": "final", "data": json.dumps(final_payload)}
    except APIError as error:
        yield {"event": "error", "data": json.dumps({"detail": error.detail})}

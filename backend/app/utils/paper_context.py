import json
from pathlib import Path

from app.core.settings import get_settings
from app.rag.documents import Chunk
from app.rag.vectorstore import search_index


async def build_context_for_paper(paper_dir: Path, question: str) -> tuple[str, list[Chunk]]:
    settings = get_settings()
    chunks = await search_index(paper_dir / "faiss", question, k=settings.retrieval_k)

    context_parts: list[str] = []
    for idx, chunk in enumerate(chunks):
        page = chunk.metadata.get("page", -1)
        chunk_id = chunk.metadata.get("chunk_id", f"chunk-{idx}")
        context_parts.append(f"[{chunk_id} | page {page}]\n{chunk.text}")

    return "\n\n".join(context_parts), chunks


def load_full_text(paper_dir: Path) -> str:
    chunks_path = paper_dir / "chunks.jsonl"
    lines = chunks_path.read_text(encoding="utf-8").splitlines()
    parts: list[str] = []
    for line in lines:
        if not line.strip():
            continue
        payload = json.loads(line)
        if payload.get("text"):
            parts.append(str(payload["text"]))
    return "\n".join(parts)

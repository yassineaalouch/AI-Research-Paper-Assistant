"""Recursive character splitting in pure Python (no langchain-text-splitters)."""

from app.core.settings import get_settings
from app.rag.documents import Chunk

SEPARATORS = ["\n\n", "\n", ". ", " ", ""]


def _split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    if len(text) <= chunk_size:
        return [text] if text.strip() else []

    # Pick the coarsest separator that actually splits this text.
    separator = SEPARATORS[-1]
    for candidate in SEPARATORS:
        if candidate and candidate in text:
            separator = candidate
            break

    if separator:
        parts = [part + separator for part in text.split(separator)]
        # Restore original tail (split adds separator to the last part too).
        parts[-1] = parts[-1][: -len(separator)] if parts[-1].endswith(separator) else parts[-1]
    else:
        parts = [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]

    pieces: list[str] = []
    current = ""
    for part in parts:
        if len(part) > chunk_size:
            if current.strip():
                pieces.append(current)
            current = ""
            pieces.extend(_split_text(part, chunk_size, overlap))
            continue
        if len(current) + len(part) > chunk_size:
            if current.strip():
                pieces.append(current)
            # Carry overlap from the end of the previous window.
            current = current[-overlap:] if overlap and current else ""
        current += part
    if current.strip():
        pieces.append(current)
    return [piece.strip() for piece in pieces if piece.strip()]


def split_chunks(page_chunks: list[Chunk]) -> list[Chunk]:
    settings = get_settings()
    result: list[Chunk] = []
    for page_chunk in page_chunks:
        for piece in _split_text(page_chunk.text, settings.chunk_size, settings.chunk_overlap):
            result.append(Chunk(text=piece, metadata=dict(page_chunk.metadata)))
    for idx, chunk in enumerate(result):
        chunk.metadata["chunk_id"] = f"chunk-{idx:05d}"
    return result

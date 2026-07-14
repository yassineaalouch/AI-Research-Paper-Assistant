"""LLM dispatcher: routes chat/vision/JSON to Claude or Gemini via LLM_PROVIDER.

Embeddings always go to Gemini (Anthropic has no embeddings API).
Import LLM functions from this module, not from the provider clients.
"""

from collections.abc import AsyncGenerator
from typing import Any

from app.core.settings import get_settings
from app.services.llm import claude_client, gemini_client
from app.services.llm.gemini_client import embed_query, embed_texts  # noqa: F401 (re-export)


def _use_claude() -> bool:
    return get_settings().llm_provider.strip().lower() == "claude"


async def stream_text(prompt: str, *, temperature: float = 0.2) -> AsyncGenerator[str, None]:
    if _use_claude():
        generator = claude_client.stream_text(prompt, temperature=temperature)
    else:
        generator = gemini_client.stream_text(prompt, temperature=temperature)
    async for token in generator:
        yield token


async def generate_text(prompt: str, *, temperature: float = 0.2) -> str:
    if _use_claude():
        return await claude_client.generate_text(prompt, temperature=temperature)
    return await gemini_client.generate_text(prompt, temperature=temperature)


async def generate_json(prompt: str, *, list_key: str = "items") -> dict[str, Any]:
    if _use_claude():
        return await claude_client.generate_json(prompt, list_key=list_key)
    return await gemini_client.generate_json(prompt, list_key=list_key)


async def generate_from_image(
    prompt: str,
    image_bytes: bytes,
    *,
    mime_type: str = "image/png",
) -> str:
    if _use_claude():
        return await claude_client.generate_from_image(prompt, image_bytes, mime_type=mime_type)
    return await gemini_client.generate_from_image(prompt, image_bytes, mime_type=mime_type)

"""Pure Anthropic SDK client for Claude (chat, JSON, vision).

Same surface as gemini_client so the dispatcher can route freely.
Note: Anthropic has no embeddings API; embeddings stay on Gemini.
"""

import base64
import json
from collections.abc import AsyncGenerator
from functools import lru_cache
from typing import Any

import anthropic

from app.core.errors import APIError
from app.core.settings import get_settings


@lru_cache
def get_client() -> anthropic.AsyncAnthropic:
    settings = get_settings()
    return anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)


def _to_api_error(error: Exception) -> APIError:
    message = str(error)
    status = getattr(error, "status_code", None)
    if status == 429:
        return APIError(
            "Claude API rate limit exceeded. Wait a moment and retry.",
            status_code=429,
        )
    if status == 401:
        return APIError(
            "Claude API key invalid or missing. Set ANTHROPIC_API_KEY in backend/.env.",
            status_code=502,
        )
    if status == 404:
        return APIError(
            f"Claude model not found. Update ANTHROPIC_MODEL in backend/.env. Details: {message}",
            status_code=502,
        )
    return APIError(f"Claude API error: {message}", status_code=502)


async def stream_text(prompt: str, *, temperature: float = 0.2) -> AsyncGenerator[str, None]:
    settings = get_settings()
    client = get_client()
    try:
        async with client.messages.stream(
            model=settings.anthropic_model,
            max_tokens=settings.anthropic_max_tokens,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            async for text in stream.text_stream:
                if text:
                    yield text
    except anthropic.APIError as error:
        raise _to_api_error(error) from error


async def generate_text(prompt: str, *, temperature: float = 0.2) -> str:
    settings = get_settings()
    client = get_client()
    try:
        response = await client.messages.create(
            model=settings.anthropic_model,
            max_tokens=settings.anthropic_max_tokens,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.APIError as error:
        raise _to_api_error(error) from error
    return "".join(block.text for block in response.content if block.type == "text")


def _parse_json_response(raw: str) -> Any:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.replace("```json", "").replace("```", "").strip()
    # Claude sometimes prefixes prose; recover the first JSON object/array.
    if not raw.startswith(("{", "[")):
        for opener in ("{", "["):
            start = raw.find(opener)
            if start != -1:
                raw = raw[start:]
                break
    try:
        return json.loads(raw)
    except json.JSONDecodeError as error:
        raise APIError("Claude returned invalid JSON.", status_code=502) from error


def normalize_json_payload(parsed: Any, *, list_key: str) -> dict[str, Any]:
    if isinstance(parsed, dict):
        return parsed
    if isinstance(parsed, list):
        return {list_key: parsed}
    return {"value": parsed}


async def generate_json(prompt: str, *, list_key: str = "items") -> dict[str, Any]:
    json_prompt = (
        f"{prompt}\n\n"
        "Respond with ONLY the raw JSON. No markdown fences, no explanations."
    )
    raw = await generate_text(json_prompt, temperature=0.1)
    parsed = _parse_json_response(raw)
    return normalize_json_payload(parsed, list_key=list_key)


async def generate_from_image(
    prompt: str,
    image_bytes: bytes,
    *,
    mime_type: str = "image/png",
) -> str:
    """Multimodal call: send a rendered PDF page screenshot to Claude vision."""
    settings = get_settings()
    client = get_client()
    try:
        response = await client.messages.create(
            model=settings.anthropic_model,
            max_tokens=settings.anthropic_max_tokens,
            temperature=0.1,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": mime_type,
                                "data": base64.standard_b64encode(image_bytes).decode("ascii"),
                            },
                        },
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        )
    except anthropic.APIError as error:
        raise _to_api_error(error) from error
    return "".join(block.text for block in response.content if block.type == "text")

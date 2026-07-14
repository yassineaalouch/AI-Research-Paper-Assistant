"""Pure google-genai client. No LangChain wrappers.

Every call goes straight through the official SDK using plain async
functions, native loops and explicit error mapping.
"""

import json
from collections.abc import AsyncGenerator
from functools import lru_cache
from typing import Any

from google import genai
from google.genai import types
from google.genai.errors import APIError as GenaiAPIError

from app.core.errors import APIError
from app.core.settings import get_settings


@lru_cache
def get_client() -> genai.Client:
    settings = get_settings()
    return genai.Client(api_key=settings.gemini_api_key)


def _to_api_error(error: Exception) -> APIError:
    message = str(error)
    code = getattr(error, "code", None)
    if code == 429 or "429" in message or "RESOURCE_EXHAUSTED" in message:
        return APIError(
            "Gemini API quota exceeded. Wait about 1 minute and retry, "
            "or switch GEMINI_MODEL to gemini-2.5-flash-lite.",
            status_code=429,
        )
    if code == 404 or "NOT_FOUND" in message:
        return APIError(
            f"Gemini model not found. Update GEMINI_MODEL in backend/.env. Details: {message}",
            status_code=502,
        )
    return APIError(f"Gemini API error: {message}", status_code=502)


async def stream_text(prompt: str, *, temperature: float = 0.2) -> AsyncGenerator[str, None]:
    settings = get_settings()
    client = get_client()
    try:
        stream = await client.aio.models.generate_content_stream(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=temperature),
        )
        async for chunk in stream:
            if chunk.text:
                yield chunk.text
    except GenaiAPIError as error:
        raise _to_api_error(error) from error


async def generate_text(prompt: str, *, temperature: float = 0.2) -> str:
    settings = get_settings()
    client = get_client()
    try:
        response = await client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=temperature),
        )
    except GenaiAPIError as error:
        raise _to_api_error(error) from error
    return response.text or ""


def _parse_json_response(raw: str) -> Any:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.replace("```json", "").replace("```", "").strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError as error:
        raise APIError("Gemini returned invalid JSON.", status_code=502) from error


def normalize_json_payload(parsed: Any, *, list_key: str) -> dict[str, Any]:
    if isinstance(parsed, dict):
        return parsed
    if isinstance(parsed, list):
        return {list_key: parsed}
    return {"value": parsed}


async def generate_json(prompt: str, *, list_key: str = "items") -> dict[str, Any]:
    settings = get_settings()
    client = get_client()
    try:
        response = await client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.1,
                response_mime_type="application/json",
            ),
        )
    except GenaiAPIError as error:
        raise _to_api_error(error) from error
    parsed = _parse_json_response(response.text or "")
    return normalize_json_payload(parsed, list_key=list_key)


async def generate_from_image(
    prompt: str,
    image_bytes: bytes,
    *,
    mime_type: str = "image/png",
) -> str:
    """Multimodal call: send a rendered PDF page screenshot to Gemini Vision."""
    settings = get_settings()
    client = get_client()
    try:
        response = await client.aio.models.generate_content(
            model=settings.gemini_vision_model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
            config=types.GenerateContentConfig(temperature=0.1),
        )
    except GenaiAPIError as error:
        raise _to_api_error(error) from error
    return response.text or ""


async def embed_texts(
    texts: list[str],
    *,
    task_type: str = "RETRIEVAL_DOCUMENT",
) -> list[list[float]]:
    """Batch-embed texts with a native while loop over batches."""
    settings = get_settings()
    client = get_client()
    vectors: list[list[float]] = []
    batch_size = settings.embedding_batch_size
    index = 0
    while index < len(texts):
        batch = texts[index : index + batch_size]
        try:
            response = await client.aio.models.embed_content(
                model=settings.gemini_embedding_model,
                contents=batch,
                config=types.EmbedContentConfig(task_type=task_type),
            )
        except GenaiAPIError as error:
            raise _to_api_error(error) from error
        for embedding in response.embeddings or []:
            vectors.append(list(embedding.values or []))
        index += batch_size
    return vectors


async def embed_query(text: str) -> list[float]:
    vectors = await embed_texts([text], task_type="RETRIEVAL_QUERY")
    if not vectors:
        raise APIError("Gemini returned no embedding for query.", status_code=502)
    return vectors[0]

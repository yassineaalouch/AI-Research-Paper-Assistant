"""Vision-augmented PDF extraction.

Strategy per page:
1. Extract native text with PyMuPDF (fast path).
2. Score page complexity: sparse text, embedded images, or dense vector
   drawings signal charts/tables/formulas that plain text extraction loses.
3. Complex pages are rendered to PNG and sent to Gemini Vision, which
   returns rich text plus structural descriptions of charts and tables.
   Vision calls run concurrently, bounded by a semaphore.
"""

import asyncio
import logging
from dataclasses import dataclass
from pathlib import Path

import fitz

from app.core.settings import get_settings
from app.rag.documents import Chunk
from app.services.llm.client import generate_from_image

logger = logging.getLogger(__name__)

VISION_PAGE_PROMPT = """You are parsing one page of a scientific research paper from a screenshot.
Extract ALL content faithfully as plain text, in reading order:
- Full body text, headings, captions and footnotes.
- Mathematical formulas transcribed in LaTeX notation.
- Tables converted to GitHub-flavored markdown tables.
- For every chart/figure: a concise structural description (axes, series, trends, key values).
Do not add commentary. Output only the extracted content."""


@dataclass
class PageRecord:
    page_number: int  # 1-based
    native_text: str
    image_count: int
    drawing_count: int
    pixmap_png: bytes | None = None
    vision_text: str = ""

    @property
    def text(self) -> str:
        if self.vision_text and self.native_text:
            return f"{self.native_text}\n\n[Visual content extracted from page]\n{self.vision_text}"
        return self.vision_text or self.native_text


def _extract_native_text(page: fitz.Page) -> str:
    text = page.get_text("text").strip()
    if text:
        return text
    blocks = page.get_text("blocks")
    return "\n".join(
        block[4].strip()
        for block in blocks
        if len(block) > 4 and isinstance(block[4], str) and block[4].strip()
    ).strip()


def _is_complex_page(record: PageRecord) -> bool:
    settings = get_settings()
    if len(record.native_text) < settings.vision_min_text_chars:
        return True
    if record.image_count > 0:
        return True
    if record.drawing_count >= settings.vision_drawings_threshold:
        return True
    return False


def _scan_pdf(pdf_path: Path) -> tuple[list[PageRecord], int]:
    """Synchronous pass: native text + complexity signals + screenshots of complex pages."""
    settings = get_settings()
    records: list[PageRecord] = []
    with fitz.open(pdf_path) as pdf:
        total_pages = pdf.page_count
        for idx, page in enumerate(pdf):
            record = PageRecord(
                page_number=idx + 1,
                native_text=_extract_native_text(page),
                image_count=len(page.get_images(full=True)),
                drawing_count=len(page.get_drawings()),
            )
            if settings.vision_parsing_enabled and _is_complex_page(record):
                zoom = settings.vision_render_dpi / 72.0
                pixmap = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
                record.pixmap_png = pixmap.tobytes("png")
            records.append(record)
    return records, total_pages


async def _run_vision_pass(records: list[PageRecord]) -> None:
    settings = get_settings()
    candidates = [record for record in records if record.pixmap_png is not None]
    # Cap the number of vision calls per document to bound cost/latency.
    candidates = candidates[: settings.vision_max_pages]
    if not candidates:
        return

    semaphore = asyncio.Semaphore(settings.vision_concurrency)

    async def parse_page(record: PageRecord) -> None:
        async with semaphore:
            try:
                assert record.pixmap_png is not None
                record.vision_text = (
                    await generate_from_image(VISION_PAGE_PROMPT, record.pixmap_png)
                ).strip()
            except Exception as error:
                # Vision is an enhancement; native text still covers the page.
                logger.warning(
                    "Vision parsing failed for page %s: %s", record.page_number, error
                )

    await asyncio.gather(*(parse_page(record) for record in candidates))
    logger.info("Vision-parsed %s complex page(s)", len(candidates))


async def extract_chunks_from_pdf(pdf_path: Path) -> tuple[list[Chunk], int]:
    """Returns one Chunk per non-empty page, plus total page count."""
    records, total_pages = await asyncio.to_thread(_scan_pdf, pdf_path)
    await _run_vision_pass(records)

    page_chunks: list[Chunk] = []
    for record in records:
        text = record.text.strip()
        if not text:
            continue
        page_chunks.append(
            Chunk(
                text=text,
                metadata={
                    "page": record.page_number,
                    "source": pdf_path.name,
                    "vision_parsed": bool(record.vision_text),
                },
            )
        )
    return page_chunks, total_pages

import json
import logging
import shutil
from datetime import datetime

from fastapi import UploadFile

from app.core.errors import APIError
from app.core.settings import get_settings
from app.models.schemas import UploadResponse
from app.rag.chunker import split_chunks
from app.rag.pdf_loader import extract_chunks_from_pdf
from app.rag.vectorstore import save_faiss_index
from app.utils.storage import create_paper_dir, utcnow_iso, write_json

logger = logging.getLogger(__name__)


async def ingest_paper(file: UploadFile) -> UploadResponse:
    settings = get_settings()
    filename = file.filename or ""
    if not filename.lower().endswith(".pdf"):
        raise APIError("Only PDF files are supported (.pdf extension required)")

    content = await file.read()
    if not content:
        raise APIError("Uploaded file is empty")

    if not content.startswith(b"%PDF"):
        raise APIError("Invalid PDF file content")

    size_mb = len(content) / (1024 * 1024)
    if size_mb > settings.max_pdf_size_mb:
        raise APIError(f"PDF exceeds {settings.max_pdf_size_mb}MB limit")

    paper_id, paper_dir = create_paper_dir()
    pdf_path = paper_dir / "source.pdf"

    try:
        pdf_path.write_bytes(content)

        page_chunks, pages = await extract_chunks_from_pdf(pdf_path)
        if not page_chunks:
            raise APIError(
                "No readable content found in uploaded PDF, even after vision parsing. "
                "The file may be corrupted or empty."
            )

        chunks = split_chunks(page_chunks)
        await save_faiss_index(chunks, paper_dir / "faiss")

        chunk_lines = [
            json.dumps(
                {
                    "chunk_id": chunk.metadata.get("chunk_id"),
                    "page": chunk.metadata.get("page", -1),
                    "vision_parsed": chunk.metadata.get("vision_parsed", False),
                    "text": chunk.text,
                },
                ensure_ascii=True,
            )
            for chunk in chunks
        ]
        (paper_dir / "chunks.jsonl").write_text("\n".join(chunk_lines), encoding="utf-8")

        created_at = utcnow_iso()
        write_json(
            paper_dir / "doc.json",
            {
                "paper_id": paper_id,
                "filename": filename,
                "pages": pages,
                "chunks": len(chunks),
                "created_at": created_at,
            },
        )
    except Exception:
        shutil.rmtree(paper_dir, ignore_errors=True)
        raise

    logger.info("Ingested paper_id=%s filename=%s chunks=%s", paper_id, filename, len(chunks))
    return UploadResponse(
        paper_id=paper_id,
        filename=filename,
        pages=pages,
        chunks=len(chunks),
        created_at=datetime.fromisoformat(created_at),
    )

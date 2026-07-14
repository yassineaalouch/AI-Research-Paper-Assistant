import json
from datetime import datetime, UTC
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.core.errors import APIError
from app.core.settings import get_settings


def get_paper_dir(paper_id: str) -> Path:
    settings = get_settings()
    return settings.data_dir / "papers" / paper_id


def create_paper_dir() -> tuple[str, Path]:
    paper_id = str(uuid4())
    paper_dir = get_paper_dir(paper_id)
    paper_dir.mkdir(parents=True, exist_ok=False)
    return paper_id, paper_dir


def ensure_paper_exists(paper_id: str) -> Path:
    paper_dir = get_paper_dir(paper_id)
    if not paper_dir.exists():
        raise APIError(f"paper_id '{paper_id}' not found", status_code=404)
    return paper_dir


def utcnow_iso() -> str:
    return datetime.now(UTC).isoformat()


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=True, indent=2), encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise APIError(f"Missing file: {path.name}", status_code=404)
    return json.loads(path.read_text(encoding="utf-8"))


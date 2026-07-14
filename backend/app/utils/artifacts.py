import json
from pathlib import Path
from typing import Any, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def artifact_path(paper_dir: Path, name: str) -> Path:
    return paper_dir / f"{name}.json"


def load_artifact(paper_dir: Path, name: str, model: type[T]) -> T | None:
    path = artifact_path(paper_dir, name)
    if not path.exists():
        return None
    payload = json.loads(path.read_text(encoding="utf-8"))
    return model.model_validate(payload)


def save_artifact(paper_dir: Path, name: str, payload: BaseModel) -> None:
    artifact_path(paper_dir, name).write_text(
        payload.model_dump_json(indent=2),
        encoding="utf-8",
    )


def append_chat_entry(paper_dir: Path, entry: dict[str, Any]) -> None:
    path = paper_dir / "chat_history.jsonl"
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(entry, ensure_ascii=True) + "\n")


def load_chat_entries(paper_dir: Path) -> list[dict[str, Any]]:
    path = paper_dir / "chat_history.jsonl"
    if not path.exists():
        return []
    entries: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            entries.append(json.loads(line))
    return entries

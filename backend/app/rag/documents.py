"""Plain chunk container. Replaces langchain_core.documents.Document."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Chunk:
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"text": self.text, "metadata": self.metadata}

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Chunk":
        return cls(
            text=str(payload.get("text", "")),
            metadata=dict(payload.get("metadata", {})),
        )

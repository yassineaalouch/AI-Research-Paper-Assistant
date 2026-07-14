from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])

    # LLM provider for chat/vision/JSON: "claude" or "gemini".
    # Embeddings always use Gemini (Anthropic has no embeddings API).
    llm_provider: str = Field(default="claude")

    anthropic_api_key: str = Field(default="")
    anthropic_model: str = Field(default="claude-opus-4-8")
    anthropic_max_tokens: int = Field(default=8192)

    gemini_api_key: str = Field(default="")
    gemini_model: str = Field(default="gemini-2.5-flash")
    gemini_vision_model: str = Field(default="gemini-2.5-flash")
    gemini_embedding_model: str = Field(default="models/gemini-embedding-001")

    max_pdf_size_mb: int = Field(default=25)
    chunk_size: int = Field(default=1200)
    chunk_overlap: int = Field(default=200)
    retrieval_k: int = Field(default=5)

    # Vision-based PDF parsing
    vision_parsing_enabled: bool = Field(default=True)
    vision_max_pages: int = Field(default=12)
    vision_concurrency: int = Field(default=3)
    vision_render_dpi: int = Field(default=150)
    vision_min_text_chars: int = Field(default=200)
    vision_drawings_threshold: int = Field(default=40)

    # Sharded FAISS storage
    faiss_shard_size: int = Field(default=256)
    faiss_cache_shards: int = Field(default=8)
    embedding_batch_size: int = Field(default=64)

    data_dir: Path = Field(default=Path("data"))


@lru_cache
def get_settings() -> Settings:
    return Settings()

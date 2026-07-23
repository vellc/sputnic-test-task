from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    postgres_user: str
    postgres_password: str
    postgres_host: str
    postgres_port: str
    postgres_db: str
    redis_url: str
    storage_dir: Path
    cors_origins: tuple[str, ...]
    suspicious_extensions: frozenset[str]
    max_clean_file_size_bytes: int
    pdf_allowed_mime_types: frozenset[str]
    storage_chunk_size: int

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    storage_dir = BASE_DIR / "storage" / "files"
    storage_dir.mkdir(parents=True, exist_ok=True)

    return Settings(
        postgres_user=os.environ.get("POSTGRES_USER", ""),
        postgres_password=os.environ.get("POSTGRES_PASSWORD", ""),
        postgres_host=os.environ.get("POSTGRES_HOST", ""),
        postgres_port=os.environ.get("PGPORT", ""),
        postgres_db=os.environ.get("POSTGRES_DB", ""),
        redis_url=os.environ.get("REDIS_URL", "redis://backend-redis:6379/0"),
        storage_dir=storage_dir,
        cors_origins=(
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ),
        suspicious_extensions=frozenset({".exe", ".bat", ".cmd", ".sh", ".js"}),
        max_clean_file_size_bytes=10 * 1024 * 1024,
        pdf_allowed_mime_types=frozenset({"application/pdf", "application/octet-stream"}),
        storage_chunk_size=1024 * 1024,
    )

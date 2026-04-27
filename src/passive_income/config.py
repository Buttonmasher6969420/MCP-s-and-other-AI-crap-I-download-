from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Config:
    anthropic_api_key: str | None
    amazon_tag: str
    site_dir: Path
    topics_file: Path
    max_daily_usd: float
    draft_model: str
    edit_model: str

    @classmethod
    def load(cls) -> Config:
        return cls(
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
            amazon_tag=os.getenv("AMAZON_ASSOCIATE_TAG", "yoursite-20"),
            site_dir=Path(os.getenv("SITE_DIR", ROOT / "site")),
            topics_file=Path(os.getenv("TOPICS_FILE", ROOT / "topics.yaml")),
            max_daily_usd=float(os.getenv("MAX_DAILY_USD", "1.50")),
            draft_model=os.getenv("DRAFT_MODEL", "claude-haiku-4-5-20251001"),
            edit_model=os.getenv("EDIT_MODEL", "claude-sonnet-4-6"),
        )

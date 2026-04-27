from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class Topic:
    keyword: str
    niche: str
    notes: str | None = None


class TopicQueue:
    def __init__(self, path: Path):
        self.path = path
        self._data = yaml.safe_load(path.read_text()) or {}
        self._data.setdefault("queue", [])
        self._data.setdefault("consumed", [])

    def peek(self) -> Topic | None:
        if not self._data["queue"]:
            return None
        item = self._data["queue"][0]
        return Topic(keyword=item["keyword"], niche=item["niche"], notes=item.get("notes"))

    def pop(self) -> Topic | None:
        if not self._data["queue"]:
            return None
        item = self._data["queue"].pop(0)
        self._data["consumed"].append(item)
        self._save()
        return Topic(keyword=item["keyword"], niche=item["niche"], notes=item.get("notes"))

    def already_consumed(self, keyword: str) -> bool:
        return any(c["keyword"] == keyword for c in self._data["consumed"])

    def _save(self) -> None:
        self.path.write_text(yaml.safe_dump(self._data, sort_keys=False))

"""Disk-backed response cache keyed by content hash + model + prompt version."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


class ResponseCache:
    def __init__(self, cache_dir: Path | None, *, enabled: bool = True) -> None:
        self.enabled = enabled and cache_dir is not None
        self.cache_dir = cache_dir
        if self.enabled and self.cache_dir is not None:
            self.cache_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def make_key(
        *,
        provider: str,
        model: str | None,
        operation: str,
        prompt_version: str,
        payload: Any,
    ) -> str:
        blob = json.dumps(
            {
                "provider": provider,
                "model": model,
                "operation": operation,
                "prompt_version": prompt_version,
                "payload": payload,
            },
            sort_keys=True,
            default=str,
        )
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()

    def get(self, key: str) -> dict[str, Any] | None:
        if not self.enabled or self.cache_dir is None:
            return None
        path = self.cache_dir / f"{key}.json"
        if not path.is_file():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    def set(self, key: str, value: dict[str, Any]) -> None:
        if not self.enabled or self.cache_dir is None:
            return
        path = self.cache_dir / f"{key}.json"
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

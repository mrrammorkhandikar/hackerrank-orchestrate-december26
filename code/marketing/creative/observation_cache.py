"""Asset-level creative observation cache keyed by content + provider + prompt."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


PROMPT_VERSION_IMAGE = "image-structured-v1"
PROMPT_VERSION_VIDEO_FRAME = "video-frame-v1"


@dataclass(frozen=True)
class ObservationCacheKey:
    content_hash: str
    provider: str
    model: str
    prompt_version: str
    params_fingerprint: str

    @property
    def digest(self) -> str:
        payload = {
            "content_hash": self.content_hash,
            "provider": self.provider,
            "model": self.model,
            "prompt_version": self.prompt_version,
            "params": self.params_fingerprint,
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def file_content_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def params_fingerprint(params: dict[str, Any] | None) -> str:
    return hashlib.sha256(
        json.dumps(params or {}, sort_keys=True, default=str).encode()
    ).hexdigest()[:24]


def make_asset_cache_key(
    *,
    content_hash: str,
    provider: str | None,
    model: str | None,
    prompt_version: str,
    params: dict[str, Any] | None = None,
) -> ObservationCacheKey:
    return ObservationCacheKey(
        content_hash=content_hash,
        provider=provider or "none",
        model=model or "none",
        prompt_version=prompt_version,
        params_fingerprint=params_fingerprint(params),
    )


class CreativeObservationCache:
    """Persist timeless asset observations; never store case-specific conclusions."""

    def __init__(self, cache_dir: Path | None, *, enabled: bool = True) -> None:
        self.cache_dir = cache_dir
        self.enabled = enabled and cache_dir is not None

    def _path(self, key: ObservationCacheKey) -> Path:
        assert self.cache_dir is not None
        return self.cache_dir / "assets" / f"{key.digest}.json"

    def get(self, key: ObservationCacheKey) -> dict[str, Any] | None:
        if not self.enabled:
            return None
        path = self._path(key)
        if not path.is_file():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        if payload.get("case_specific"):
            # Refuse to reuse case-specific conclusions across requests.
            return None
        return payload

    def set(self, key: ObservationCacheKey, observation: dict[str, Any]) -> None:
        if not self.enabled:
            return
        assert self.cache_dir is not None
        safe = dict(observation)
        safe.pop("case_specific", None)
        safe["cache_key"] = key.digest
        safe["content_hash"] = key.content_hash
        safe["provider"] = key.provider
        safe["model"] = key.model
        safe["prompt_version"] = key.prompt_version
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(safe, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

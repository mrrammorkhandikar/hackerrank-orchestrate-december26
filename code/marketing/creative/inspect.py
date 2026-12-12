"""Unified creative inspection with observation caching."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..ai.provider import AIProvider
from ..media import media_paths_for_ad, resolve_media_files
from ..paths import DatasetPaths
from .image import ImageInspection, inspect_image
from .text import TextCreativeInspection, inspect_text_creative
from .video import VideoInspection, inspect_video


@dataclass
class CreativeObservation:
    ad_id: str | None
    text: TextCreativeInspection | None = None
    assets: list[dict[str, Any]] = field(default_factory=list)
    timeless: dict[str, Any] = field(default_factory=dict)
    case_specific: dict[str, Any] = field(default_factory=dict)
    cache_key: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "ad_id": self.ad_id,
            "text": self.text.as_dict() if self.text else None,
            "assets": list(self.assets),
            "timeless": dict(self.timeless),
            "case_specific": dict(self.case_specific),
            "cache_key": self.cache_key,
        }


def _cache_path(cache_dir: Path, key: str) -> Path:
    return cache_dir / f"{key}.json"


def _load_cache(cache_dir: Path | None, key: str) -> dict[str, Any] | None:
    if cache_dir is None:
        return None
    path = _cache_path(cache_dir, key)
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _save_cache(cache_dir: Path | None, key: str, payload: dict[str, Any]) -> None:
    if cache_dir is None:
        return
    cache_dir.mkdir(parents=True, exist_ok=True)
    _cache_path(cache_dir, key).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )


def inspect_media_path(
    path: Path,
    *,
    provider: AIProvider | None = None,
    use_multimodal: bool = False,
    timestamps_ms: list[int] | None = None,
    window_ms: tuple[int, int] | None = None,
) -> dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}:
        img: ImageInspection = inspect_image(path, provider=provider, use_multimodal=use_multimodal)
        return {"kind": "image", **img.as_dict()}
    if suffix in {".mp4", ".mov", ".webm", ".mkv", ".m4v"}:
        vid: VideoInspection = inspect_video(
            path,
            timestamps_ms=timestamps_ms,
            window_ms=window_ms,
            provider=provider if use_multimodal else None,
        )
        return {"kind": "video", **vid.as_dict()}
    return {
        "kind": "unknown",
        "path": str(path),
        "exists": path.is_file(),
        "observations": [f"Unsupported or unknown media type: {suffix or '(none)'}"],
    }


def inspect_ad_creative(
    ad: dict[str, Any],
    *,
    paths: DatasetPaths,
    scope: dict[str, Any] | None = None,
    provider: AIProvider | None = None,
    use_multimodal: bool = False,
    timestamps_ms: list[int] | None = None,
    window_ms: tuple[int, int] | None = None,
    cache_dir: Path | None = None,
    case_id: str | None = None,
    as_of: str | None = None,
    prompt_version: str = "creative-v1",
    model_name: str | None = None,
) -> CreativeObservation:
    """Inspect text + ordered carousel media for an ad.

    Timeless observations are cached by media content hash / model / prompt.
    Case-specific performance reasoning stays out of the timeless cache.
    """
    text = inspect_text_creative(ad, scope=scope)
    rel_paths = media_paths_for_ad(ad.get("media_path"))
    resolved = resolve_media_files(ad.get("media_path"), dataset_dir=paths.dataset_dir)

    # Build cache key from hashes of existing files + model + prompt + params.
    hash_bits: list[str] = []
    for rp in resolved:
        if rp.is_file():
            h = hashlib.sha256(rp.read_bytes() if rp.stat().st_size < 2_000_000 else rp.name.encode()).hexdigest()
            hash_bits.append(h)
        else:
            hash_bits.append(f"missing:{rp}")
    key_payload = {
        "ad_id": ad.get("ad_id"),
        "hashes": hash_bits,
        "model": model_name or (provider.config.model if provider else None),
        "prompt_version": prompt_version,
        "use_multimodal": use_multimodal,
        "timestamps_ms": timestamps_ms,
        "window_ms": window_ms,
    }
    cache_key = hashlib.sha256(json.dumps(key_payload, sort_keys=True, default=str).encode()).hexdigest()
    cached = _load_cache(cache_dir, cache_key)
    if cached is not None:
        obs = CreativeObservation(
            ad_id=ad.get("ad_id"),
            text=text,
            assets=list(cached.get("assets") or []),
            timeless=dict(cached.get("timeless") or {}),
            case_specific={"case_id": case_id, "as_of": as_of},
            cache_key=cache_key,
        )
        return obs

    assets: list[dict[str, Any]] = []
    for idx, (rel, abs_path) in enumerate(zip(rel_paths, resolved)):
        # Preserve carousel order.
        info = inspect_media_path(
            abs_path,
            provider=provider,
            use_multimodal=use_multimodal,
            timestamps_ms=timestamps_ms,
            window_ms=window_ms,
        )
        info["order"] = idx
        info["media_relpath"] = rel
        assets.append(info)

    timeless = {
        "ad_id": ad.get("ad_id"),
        "cta": text.cta,
        "headline_or_offer": text.headline_or_offer,
        "language_guess": text.language_guess,
        "asset_count": len(assets),
        "asset_kinds": [a.get("kind") for a in assets],
    }
    payload = {"assets": assets, "timeless": timeless}
    _save_cache(cache_dir, cache_key, payload)
    return CreativeObservation(
        ad_id=ad.get("ad_id"),
        text=text,
        assets=assets,
        timeless=timeless,
        case_specific={"case_id": case_id, "as_of": as_of},
        cache_key=cache_key,
    )

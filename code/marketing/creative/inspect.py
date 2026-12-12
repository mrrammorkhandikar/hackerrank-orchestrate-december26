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
from .observation_cache import (
    CreativeObservationCache,
    PROMPT_VERSION_IMAGE,
    file_content_hash,
    make_asset_cache_key,
)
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
    notes: list[str] = field(default_factory=list)
    asset_cache_hits: int = 0

    def as_dict(self) -> dict[str, Any]:
        return {
            "ad_id": self.ad_id,
            "text": self.text.as_dict() if self.text else None,
            "assets": list(self.assets),
            "timeless": dict(self.timeless),
            "case_specific": dict(self.case_specific),
            "cache_key": self.cache_key,
            "notes": list(self.notes),
            "asset_cache_hits": self.asset_cache_hits,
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
            notes=["ad_level_cache_hit"],
            asset_cache_hits=int(cached.get("asset_cache_hits") or 0),
        )
        return obs

    asset_cache = CreativeObservationCache(cache_dir, enabled=cache_dir is not None)
    assets: list[dict[str, Any]] = []
    notes: list[str] = []
    asset_hits = 0
    for idx, (rel, abs_path) in enumerate(zip(rel_paths, resolved)):
        # Asset-level timeless cache: reuse verified observations across requests.
        info: dict[str, Any] | None = None
        if abs_path.is_file() and use_multimodal:
            try:
                ch = file_content_hash(abs_path)
            except OSError:
                ch = None
            if ch:
                akey = make_asset_cache_key(
                    content_hash=ch,
                    provider=provider.name if provider else None,
                    model=model_name or (provider.config.model if provider else None),
                    prompt_version=prompt_version or PROMPT_VERSION_IMAGE,
                    params={
                        "timestamps_ms": timestamps_ms,
                        "window_ms": window_ms,
                        "suffix": abs_path.suffix.lower(),
                    },
                )
                cached_asset = asset_cache.get(akey)
                if cached_asset is not None:
                    info = dict(cached_asset.get("observation") or cached_asset)
                    asset_hits += 1
                    notes.append(f"asset_cache_hit:{rel}")
        if info is None:
            # Preserve carousel order; inspect actual media bytes / frames.
            info = inspect_media_path(
                abs_path,
                provider=provider,
                use_multimodal=use_multimodal,
                timestamps_ms=timestamps_ms,
                window_ms=window_ms,
            )
            if abs_path.is_file() and use_multimodal and info.get("content_hash"):
                akey = make_asset_cache_key(
                    content_hash=str(info["content_hash"]),
                    provider=provider.name if provider else None,
                    model=model_name or (provider.config.model if provider else None),
                    prompt_version=prompt_version or PROMPT_VERSION_IMAGE,
                    params={
                        "timestamps_ms": timestamps_ms,
                        "window_ms": window_ms,
                        "suffix": abs_path.suffix.lower(),
                    },
                )
                # Store only timeless observation payload (no case_id conclusions).
                asset_cache.set(akey, {"observation": info})
        info["order"] = idx
        info["media_relpath"] = rel
        # Validate referenced media belongs to this ad path list.
        info["belongs_to_ad"] = rel in rel_paths
        assets.append(info)

    kinds = [a.get("kind") for a in assets]
    notes.append(
        "creative_kinds="
        + ",".join(
            [
                "text" if text and text.ad_copy else "no_text",
                "image" if "image" in kinds else "",
                "video" if "video" in kinds else "",
                f"carousel:{len(assets)}" if len(assets) > 1 else "",
            ]
        )
    )

    timeless = {
        "ad_id": ad.get("ad_id"),
        "cta": text.cta,
        "headline_or_offer": text.headline_or_offer,
        "language_guess": text.language_guess,
        "asset_count": len(assets),
        "asset_kinds": kinds,
        "text_only": bool(text and text.ad_copy) and not assets,
        "single_image": len(assets) == 1 and assets[0].get("kind") == "image",
        "carousel": len(assets) > 1,
        "has_video": any(k == "video" for k in kinds),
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
        notes=notes,
        asset_cache_hits=asset_hits,
    )

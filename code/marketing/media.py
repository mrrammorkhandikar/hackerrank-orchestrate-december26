"""Creative media_path normalization helpers."""

from __future__ import annotations

from pathlib import Path


def split_media_paths(media_path: str | None) -> list[str]:
    """Split newline-separated carousel paths; empty/None → []."""
    if media_path is None:
        return []
    text = str(media_path)
    if text.strip() == "":
        return []
    parts: list[str] = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        cleaned = line.strip()
        if cleaned:
            parts.append(cleaned)
    return parts


def normalize_media_relpath(path: str) -> str:
    """Normalize separators; keep dataset-relative form when possible."""
    cleaned = path.strip().replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned


def media_paths_for_ad(media_path: str | None) -> list[str]:
    return [normalize_media_relpath(p) for p in split_media_paths(media_path)]


def resolve_media_files(
    media_path: str | None,
    *,
    dataset_dir: Path,
) -> list[Path]:
    """Return absolute Paths for each media file that exists under dataset/."""
    resolved: list[Path] = []
    for rel in media_paths_for_ad(media_path):
        candidate = dataset_dir / rel
        if not candidate.is_file() and rel.startswith("media/"):
            candidate = dataset_dir / rel[len("media/") :]
        if not candidate.is_file() and not rel.startswith("media/"):
            candidate = dataset_dir / "media" / rel
        resolved.append(candidate)
    return resolved


def is_text_only_ad(media_path: str | None) -> bool:
    return len(media_paths_for_ad(media_path)) == 0

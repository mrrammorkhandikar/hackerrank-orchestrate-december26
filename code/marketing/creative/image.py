"""Image loading, metadata, safe resize, and optional multimodal analysis."""

from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..ai.provider import AIProvider, AIResponse


STRUCTURED_IMAGE_PROMPT = """Inspect the supplied image bytes only. Return JSON with:
{
  "visible_headline_or_offer": "... or null",
  "product_visibility": "visible|partial|not_visible|uncertain",
  "cta": "... or null",
  "scene_and_composition": "...",
  "visible_text": ["..."],
  "language": "... or uncertain",
  "relevant_visual_details": ["..."],
  "product_card_info": "... or null",
  "uncertain_interpretations": ["..."],
  "direct_observations": ["..."]
}
Distinguish direct observations from uncertain interpretations.
Do not invent text that is not readable. Do not use the filename.
"""


@dataclass
class ImageInspection:
    path: str
    exists: bool
    format: str | None = None
    width: int | None = None
    height: int | None = None
    content_hash: str | None = None
    observations: list[str] = field(default_factory=list)
    structured: dict[str, Any] = field(default_factory=dict)
    multimodal_mode: str | None = None  # live | mock | deterministic_fallback | None
    multimodal_raw: str | None = None
    error: str | None = None
    resized_for_model: bool = False
    image_bytes_provided_to_model: bool = False

    def as_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "exists": self.exists,
            "format": self.format,
            "width": self.width,
            "height": self.height,
            "content_hash": self.content_hash,
            "observations": list(self.observations),
            "structured": dict(self.structured),
            "multimodal_mode": self.multimodal_mode,
            "multimodal_raw": self.multimodal_raw,
            "error": self.error,
            "resized_for_model": self.resized_for_model,
            "image_bytes_provided_to_model": self.image_bytes_provided_to_model,
            # Explicit: filename is never treated as visual evidence.
            "inferred_from_filename": False,
        }


def _file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_with_pillow(path: Path) -> tuple[str | None, int | None, int | None, bytes | None, str | None]:
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        # Stdlib fallback: basic header sniffing only.
        data = path.read_bytes()[:32]
        fmt = None
        if data.startswith(b"\x89PNG"):
            fmt = "PNG"
        elif data.startswith(b"\xff\xd8"):
            fmt = "JPEG"
        elif data[:6] in (b"GIF87a", b"GIF89a"):
            fmt = "GIF"
        elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
            fmt = "WEBP"
        return fmt, None, None, None, "Pillow not installed; dimensions unavailable."

    with Image.open(path) as im:
        fmt = im.format
        width, height = im.size
        # Safe resize for multimodal: max edge 1280.
        max_edge = 1280
        resized_bytes = None
        if max(width, height) > max_edge:
            im = im.copy()
            im.thumbnail((max_edge, max_edge))
            buf = io.BytesIO()
            save_fmt = fmt if fmt in {"JPEG", "PNG", "WEBP"} else "PNG"
            im.save(buf, format=save_fmt)
            resized_bytes = buf.getvalue()
        return fmt, width, height, resized_bytes, None


def inspect_image(
    path: str | Path,
    *,
    provider: AIProvider | None = None,
    prompt: str | None = None,
    use_multimodal: bool = False,
) -> ImageInspection:
    p = Path(path)
    result = ImageInspection(path=str(p), exists=p.is_file())
    if not result.exists:
        result.error = "Image file not found."
        return result

    result.content_hash = _file_hash(p)
    fmt, width, height, resized, err = _load_with_pillow(p)
    result.format = fmt
    result.width = width
    result.height = height
    result.resized_for_model = resized is not None
    if err and not use_multimodal:
        result.error = err

    # Never infer contents from filename.
    result.observations.append(f"File exists ({fmt or 'unknown format'}).")
    if width and height:
        result.observations.append(f"Dimensions {width}x{height}.")

    if use_multimodal and provider is not None:
        analysis_prompt = prompt or STRUCTURED_IMAGE_PROMPT
        try:
            resp: AIResponse = provider.analyze_image(
                p, analysis_prompt, prompt_version="image-structured-v1"
            )
            result.multimodal_mode = resp.mode
            result.multimodal_raw = resp.text
            # Only claim bytes were provided when a capable live/mock path ran analyze_image.
            result.image_bytes_provided_to_model = resp.mode in {"live", "mock"}
            if isinstance(resp.json_data, dict):
                result.structured = dict(resp.json_data)
                for key in ("direct_observations", "visible_text", "relevant_visual_details"):
                    vals = resp.json_data.get(key) or []
                    if isinstance(vals, list):
                        result.observations.extend(str(v) for v in vals[:8])
                if resp.json_data.get("uncertain_interpretations"):
                    result.observations.append(
                        "Uncertain: "
                        + "; ".join(str(x) for x in resp.json_data["uncertain_interpretations"][:4])
                    )
            if resp.mode == "deterministic_fallback":
                result.image_bytes_provided_to_model = False
                result.observations.append(
                    "Multimodal analysis unavailable (deterministic fallback; not an LLM observation)."
                )
            elif resp.mode == "mock":
                result.observations.append("Mock multimodal observation (not live visual analysis).")
                if resp.text and not result.structured:
                    result.observations.append(resp.text[:500])
            else:
                if resp.text and not result.structured:
                    result.observations.append(resp.text[:1000])
        except Exception as exc:  # noqa: BLE001
            result.error = f"Multimodal analysis failed: {exc}"
            result.image_bytes_provided_to_model = False
    return result

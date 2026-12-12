"""Video metadata, timestamp validation, and frame extraction via FFmpeg/ffprobe."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..ai.provider import AIProvider


@dataclass
class FFmpegTools:
    ffmpeg: str | None
    ffprobe: str | None

    @property
    def available(self) -> bool:
        return bool(self.ffmpeg and self.ffprobe)


def detect_ffmpeg() -> FFmpegTools:
    return FFmpegTools(ffmpeg=shutil.which("ffmpeg"), ffprobe=shutil.which("ffprobe"))


@dataclass
class VideoInspection:
    path: str
    exists: bool
    duration_ms: int | None = None
    width: int | None = None
    height: int | None = None
    codec: str | None = None
    content_hash: str | None = None
    ffmpeg_available: bool = False
    opencv_available: bool = False
    backend: str | None = None
    frames: list[dict[str, Any]] = field(default_factory=list)
    audio_inspected: bool = False
    observations: list[str] = field(default_factory=list)
    error: str | None = None
    multimodal_mode: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "exists": self.exists,
            "duration_ms": self.duration_ms,
            "width": self.width,
            "height": self.height,
            "codec": self.codec,
            "content_hash": self.content_hash,
            "ffmpeg_available": self.ffmpeg_available,
            "opencv_available": self.opencv_available,
            "backend": self.backend,
            "frames": list(self.frames),
            "audio_inspected": self.audio_inspected,
            "observations": list(self.observations),
            "error": self.error,
            "multimodal_mode": self.multimodal_mode,
        }


def detect_opencv() -> bool:
    try:
        import cv2  # noqa: F401

        return True
    except Exception:  # noqa: BLE001
        return False


def _opencv_metadata(path: Path) -> dict[str, Any]:
    import cv2

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise RuntimeError("OpenCV could not open video")
    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        frame_count = float(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0.0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0) or None
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0) or None
        duration_ms = None
        if fps > 0 and frame_count > 0:
            duration_ms = int(round((frame_count / fps) * 1000.0))
        fourcc = int(cap.get(cv2.CAP_PROP_FOURCC) or 0)
        codec = "".join(chr((fourcc >> (8 * i)) & 0xFF) for i in range(4)).strip() or None
        return {
            "duration_ms": duration_ms,
            "width": width,
            "height": height,
            "codec": codec,
            "fps": fps,
            "frame_count": int(frame_count) if frame_count else None,
        }
    finally:
        cap.release()


def _opencv_extract_frame(path: Path, timestamp_ms: int, output_path: Path) -> Path:
    import cv2

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise RuntimeError("OpenCV could not open video for frame extraction")
    try:
        cap.set(cv2.CAP_PROP_POS_MSEC, float(timestamp_ms))
        ok, frame = cap.read()
        if not ok or frame is None:
            raise RuntimeError(f"OpenCV failed to read frame at {timestamp_ms}ms")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if not cv2.imwrite(str(output_path), frame):
            raise RuntimeError("OpenCV imwrite failed")
        return output_path
    finally:
        cap.release()


def validate_timestamp_ms(
    timestamp_ms: int,
    *,
    duration_ms: int | None,
    window_end_ms: int | None = None,
) -> list[str]:
    """Return validation errors for timestamps measured from video start."""
    errors: list[str] = []
    if timestamp_ms < 0:
        errors.append("Timestamp is negative.")
    if window_end_ms is not None:
        if window_end_ms < timestamp_ms:
            errors.append("Window end is before window start.")
        if duration_ms is not None and window_end_ms > duration_ms:
            errors.append("Window end exceeds video duration.")
    if duration_ms is not None and timestamp_ms > duration_ms:
        errors.append("Timestamp exceeds video duration.")
    return errors


def _file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _ffprobe_metadata(ffprobe: str, path: Path, timeout: float = 15.0) -> dict[str, Any]:
    cmd = [
        ffprobe,
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "ffprobe failed")
    return json.loads(proc.stdout)


def extract_frame(
    ffmpeg: str,
    path: Path,
    timestamp_ms: int,
    output_path: Path,
    *,
    timeout: float = 20.0,
) -> Path:
    ts_sec = timestamp_ms / 1000.0
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-ss",
        f"{ts_sec:.3f}",
        "-i",
        str(path),
        "-frames:v",
        "1",
        str(output_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
    if proc.returncode != 0 or not output_path.is_file():
        raise RuntimeError(proc.stderr.strip() or "ffmpeg frame extraction failed")
    return output_path


def inspect_video(
    path: str | Path,
    *,
    timestamps_ms: list[int] | None = None,
    window_ms: tuple[int, int] | None = None,
    provider: AIProvider | None = None,
    frame_dir: Path | None = None,
    inspect_audio: bool = False,
) -> VideoInspection:
    """Inspect video metadata and optionally extract frames.

    Prefer FFmpeg/ffprobe. When unavailable, fall back to OpenCV for duration,
    dimensions, and frame stills only. Frame extraction is not semantic understanding.
    """
    p = Path(path)
    tools = detect_ffmpeg()
    opencv_ok = detect_opencv()
    result = VideoInspection(
        path=str(p),
        exists=p.is_file(),
        ffmpeg_available=tools.available,
        opencv_available=opencv_ok,
    )
    if not result.exists:
        result.error = "Video file not found."
        return result

    result.content_hash = _file_hash(p)
    use_ffmpeg = tools.available
    use_opencv = (not use_ffmpeg) and opencv_ok
    if not use_ffmpeg and not use_opencv:
        result.error = (
            "FFmpeg/ffprobe not available and OpenCV unavailable; "
            "metadata and frame extraction blocked."
        )
        result.observations.append("Cannot inspect frames without FFmpeg or OpenCV.")
        if inspect_audio:
            result.observations.append("Audio was not inspected.")
        return result

    try:
        if use_ffmpeg:
            result.backend = "ffmpeg"
            meta = _ffprobe_metadata(tools.ffprobe, p)  # type: ignore[arg-type]
            fmt = meta.get("format") or {}
            duration_s = float(fmt.get("duration") or 0)
            result.duration_ms = int(round(duration_s * 1000))
            for stream in meta.get("streams") or []:
                if stream.get("codec_type") == "video":
                    result.width = int(stream.get("width") or 0) or None
                    result.height = int(stream.get("height") or 0) or None
                    result.codec = stream.get("codec_name")
                    break
        else:
            result.backend = "opencv"
            meta = _opencv_metadata(p)
            result.duration_ms = meta.get("duration_ms")
            result.width = meta.get("width")
            result.height = meta.get("height")
            result.codec = meta.get("codec")
            result.observations.append(
                "Using OpenCV fallback for metadata/frames (FFmpeg unavailable). "
                "Frame stills are not semantic video understanding."
            )
        result.observations.append(
            f"Duration {result.duration_ms}ms; codec={result.codec}; "
            f"size={result.width}x{result.height}; backend={result.backend}."
        )
    except Exception as exc:  # noqa: BLE001
        result.error = f"Video metadata failed ({result.backend or 'unknown'}): {exc}"
        return result

    stamps = list(timestamps_ms or [])
    if window_ms is not None:
        start_ms, end_ms = window_ms
        errs = validate_timestamp_ms(start_ms, duration_ms=result.duration_ms, window_end_ms=end_ms)
        if errs:
            result.error = "; ".join(errs)
            return result
        stamps.extend([start_ms, end_ms])
        result.observations.append(f"Requested playback window {start_ms}–{end_ms} ms from start.")

    # Always consider opening frame when asking for scene inspection.
    if 0 not in stamps:
        stamps = [0, *stamps]

    out_dir = frame_dir or (p.parent / ".frames_cache")
    for ts in stamps:
        errs = validate_timestamp_ms(ts, duration_ms=result.duration_ms)
        if errs:
            result.frames.append({"timestamp_ms": ts, "error": "; ".join(errs)})
            continue
        frame_path = out_dir / f"{p.stem}_{ts}ms.jpg"
        try:
            if use_ffmpeg:
                extract_frame(tools.ffmpeg, p, ts, frame_path)  # type: ignore[arg-type]
            else:
                _opencv_extract_frame(p, ts, frame_path)
            frame_info: dict[str, Any] = {
                "timestamp_ms": ts,
                "frame_path": str(frame_path),
                "extracted": True,
                "backend": result.backend,
            }
            if provider is not None:
                from .image import inspect_image

                img = inspect_image(frame_path, provider=provider, use_multimodal=True)
                frame_info["observations"] = img.observations
                frame_info["multimodal_mode"] = img.multimodal_mode
                result.multimodal_mode = img.multimodal_mode
                if img.multimodal_mode == "deterministic_fallback":
                    result.observations.append(
                        f"Frame at {ts}ms extracted via {result.backend}; "
                        "multimodal description unavailable (fallback)."
                    )
                elif img.observations:
                    result.observations.append(f"Frame at {ts}ms: " + "; ".join(img.observations[:3]))
            else:
                result.observations.append(
                    f"Frame extracted at {ts}ms via {result.backend} (no multimodal provider)."
                )
            result.frames.append(frame_info)
        except Exception as exc:  # noqa: BLE001
            result.frames.append({"timestamp_ms": ts, "error": str(exc), "backend": result.backend})

    if inspect_audio:
        result.observations.append("Audio inspection requested but not implemented beyond availability check.")
        result.audio_inspected = False
    else:
        result.audio_inspected = False

    return result

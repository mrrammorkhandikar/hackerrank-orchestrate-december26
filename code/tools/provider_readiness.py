#!/usr/bin/env python3
"""Report AI provider readiness without making live API calls or printing secrets."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CODE_DIR.parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))


def _load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#") or "=" not in raw:
            continue
        key, value = raw.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def _sdk_status(mod_name: str) -> dict:
    try:
        mod = __import__(mod_name)
        return {"installed": True, "version": getattr(mod, "__version__", "unknown")}
    except Exception as exc:  # noqa: BLE001
        return {"installed": False, "error": type(exc).__name__}


def main() -> int:
    _load_dotenv(REPO_ROOT / ".env")
    from marketing.ai.config import load_provider_config
    from marketing.creative.video import detect_ffmpeg, detect_opencv

    cfg = load_provider_config(repo_root=REPO_ROOT)
    ffmpeg = detect_ffmpeg()
    report = {
        "provider_requested": cfg.provider,
        "resolved_provider": cfg.resolved_provider_name(),
        "model_configured": bool(cfg.model),
        "model": cfg.model,
        "credentials_present": cfg.credentials_present,
        "allow_paid_calls": cfg.allow_paid_calls,
        "timeout_seconds": cfg.timeout_seconds,
        "max_retries": cfg.max_retries,
        "retry_backoff_seconds": cfg.retry_backoff_seconds,
        "enable_cache": cfg.enable_cache,
        "cache_dir": str(cfg.cache_dir) if cfg.cache_dir else None,
        "sdks": {
            "openai": _sdk_status("openai"),
            "google_genai": _sdk_status("google.genai"),
            "PIL": _sdk_status("PIL"),
            "cv2": _sdk_status("cv2"),
        },
        "ffmpeg_available": ffmpeg.available,
        "opencv_available": detect_opencv(),
        "live_calls_ready": bool(
            cfg.credentials_present and cfg.allow_paid_calls and cfg.model
        ),
        "note": (
            "Live API calls remain blocked until MARKETING_AI_ALLOW_PAID=1 "
            "and CLI --allow-paid / --no-deterministic are set with explicit user authorization."
        ),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

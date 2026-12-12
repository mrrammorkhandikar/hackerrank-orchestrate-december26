#!/usr/bin/env python3
"""Environment smoke checks for Phase 5 (no paid calls)."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE_DIR))

from marketing.creative.inspect import inspect_ad_creative
from marketing.evidence import EvidenceStore
from marketing.paths import DatasetPaths


def main() -> int:
    paths = DatasetPaths.from_repo_root()
    print("python", sys.version.split()[0])
    try:
        from PIL import Image

        print("Pillow", getattr(Image, "__version__", "present"))
        jpgs = list(paths.media_dir.rglob("*.jpg"))[:3]
        for path in jpgs:
            im = Image.open(path)
            im.load()
            print("decoded_image", path.name, im.size, im.mode)
    except Exception as exc:  # noqa: BLE001
        print("Pillow/image decode failed:", exc)

    print("ffmpeg", shutil.which("ffmpeg"))
    print("ffprobe", shutil.which("ffprobe"))
    if not shutil.which("ffmpeg"):
        print(
            "FFmpeg missing. Install commands (do not auto-run without approval):\n"
            "  Windows (winget): winget install Gyan.FFmpeg\n"
            "  Windows (choco):  choco install ffmpeg\n"
            "  macOS (brew):     brew install ffmpeg\n"
            "  Linux (apt):      sudo apt-get install ffmpeg"
        )

    with EvidenceStore.open(paths) as store:
        rows = store.db.query(
            "ads.sqlite",
            "SELECT ad_id, media_path FROM ads WHERE instr(media_path, char(10)) > 0 LIMIT 2",
        )
        for row in rows:
            ad = store.get_ad(str(row["ad_id"]))
            obs = inspect_ad_creative(ad, paths=paths, use_multimodal=False)
            print(
                "carousel",
                row["ad_id"],
                "newline_parts",
                len((row.get("media_path") or "").splitlines()),
                "assets",
                len(obs.assets),
            )
    print("NOTE: image dimensions / frame extraction alone are NOT semantic visual understanding.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

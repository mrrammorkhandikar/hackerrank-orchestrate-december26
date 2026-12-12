"""Shared test helpers."""

from __future__ import annotations

import sys
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from marketing.paths import DatasetPaths, resolve_repo_root  # noqa: E402

REPO_ROOT = resolve_repo_root(CODE_DIR)
PATHS = DatasetPaths.from_repo_root(REPO_ROOT)

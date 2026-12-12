#!/usr/bin/env python3
"""Preserve a complete validated baseline snapshot under code/dev_outputs/."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CODE_DIR.parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def preserve(label: str = "phase6c_baseline_deterministic", *, force: bool = False) -> Path:
    dest = CODE_DIR / "dev_outputs" / label
    if dest.exists():
        if not force:
            raise SystemExit(f"Baseline already exists: {dest} (pass --force to replace)")
        shutil.rmtree(dest)
    dest.mkdir(parents=True)

    artifacts: dict = {}

    src = REPO_ROOT / "output.csv"
    if not src.is_file():
        raise SystemExit("Missing root output.csv")
    dst = dest / "output.csv"
    dst.write_bytes(src.read_bytes())
    artifacts["output.csv"] = {"sha256": sha256_file(dst), "bytes": dst.stat().st_size}

    eval_dir = dest / "evaluation"
    eval_dir.mkdir(exist_ok=True)
    for name in ("evaluation.md", "usage_report.md"):
        src = CODE_DIR / "evaluation" / name
        if not src.is_file():
            raise SystemExit(f"Missing {src}")
        dst = eval_dir / name
        dst.write_bytes(src.read_bytes())
        artifacts[f"evaluation/{name}"] = {"sha256": sha256_file(dst), "bytes": dst.stat().st_size}

    trace_src = CODE_DIR / "caches" / "traces" / "scored"
    if not trace_src.is_dir():
        raise SystemExit(f"Missing scored traces at {trace_src}")
    trace_dst = dest / "traces" / "scored"
    trace_dst.mkdir(parents=True)
    sample_hashes: dict[str, str] = {}
    for i, path in enumerate(sorted(trace_src.glob("*.json"))):
        target = trace_dst / path.name
        target.write_bytes(path.read_bytes())
        if i < 5 or path.name.endswith(("001.json", "500.json")):
            sample_hashes[path.name] = sha256_file(target)
    n_traces = len(list(trace_dst.glob("*.json")))
    if n_traces != 500:
        raise SystemExit(f"Expected 500 traces, found {n_traces}")
    artifacts["traces/scored"] = {"count": n_traces, "sample_sha256": sample_hashes}

    summary_src = CODE_DIR / "caches" / "scored_batch_summary.json"
    if not summary_src.is_file():
        raise SystemExit(f"Missing {summary_src}")
    summary_dst = dest / "scored_batch_summary.json"
    summary_dst.write_bytes(summary_src.read_bytes())
    artifacts["scored_batch_summary.json"] = {
        "sha256": sha256_file(summary_dst),
        "bytes": summary_dst.stat().st_size,
    }
    summary = json.loads(summary_dst.read_text(encoding="utf-8"))

    try:
        git_sha = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip()
    except Exception:  # noqa: BLE001
        git_sha = "unavailable"

    manifest = {
        "label": label,
        "preserved_at": datetime.now(timezone.utc).isoformat(),
        "git_commit_sha": git_sha,
        "solution_version": summary.get("solution_version"),
        "dataset_hash": summary.get("dataset_hash"),
        "config_fingerprint": summary.get("config_fingerprint"),
        "usage": summary.get("usage"),
        "case_count": summary.get("case_count"),
        "success_count": summary.get("success_count"),
        "elapsed_seconds": summary.get("elapsed_seconds"),
        "artifacts": artifacts,
        "restore_notes": [
            "Copy dest/output.csv -> repo root output.csv",
            "Copy dest/evaluation/* -> code/evaluation/",
            "Replace code/caches/traces/scored/ with dest/traces/scored/",
            "Do not mix with phase6c pilot or live AI runs",
        ],
    }
    (dest / "BASELINE_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    (dest / "RESTORE.md").write_text(
        "\n".join(
            [
                "# Restore deterministic baseline",
                "",
                "Complete snapshot of the validated Phase 6B deterministic run.",
                "",
                "```powershell",
                f"$b = 'code/dev_outputs/{label}'",
                "Copy-Item \"$b/output.csv\" output.csv -Force",
                "Copy-Item \"$b/evaluation/evaluation.md\" code/evaluation/evaluation.md -Force",
                "Copy-Item \"$b/evaluation/usage_report.md\" code/evaluation/usage_report.md -Force",
                "Remove-Item code/caches/traces/scored -Recurse -Force -ErrorAction SilentlyContinue",
                "New-Item -ItemType Directory -Path code/caches/traces/scored | Out-Null",
                "Copy-Item \"$b/traces/scored/*\" code/caches/traces/scored/ -Force",
                "Copy-Item \"$b/scored_batch_summary.json\" code/caches/scored_batch_summary.json -Force",
                "```",
                "",
                "Verify SHA-256 values in BASELINE_MANIFEST.json before treating a restore as complete.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return dest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", default="phase6c_baseline_deterministic")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    dest = preserve(args.label, force=args.force)
    print(json.dumps({"ok": True, "dest": str(dest)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

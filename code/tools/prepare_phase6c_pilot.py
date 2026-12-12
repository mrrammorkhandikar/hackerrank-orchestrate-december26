#!/usr/bin/env python3
"""Prepare (do not execute) the Phase 6C 12-case live AI pilot plan."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CODE_DIR.parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from marketing.db import open_readonly
from marketing.media import media_paths_for_ad, resolve_media_files
from marketing.paths import DatasetPaths
from marketing.requests_loader import load_scored_requests

from select_pilot_cases import select_pilot_case_ids


def _estimate_unique_assets(case_ids: list[str], paths: DatasetPaths) -> dict:
    ads_db = open_readonly(paths.sqlite_path("ads.sqlite"))
    try:
        unique_files: set[str] = set()
        kinds = {"image": 0, "video": 0, "other": 0, "missing": 0}
        reqs = {r.case_id: r for r in load_scored_requests(paths)}
        campaign_ids = {reqs[c].campaign_id for c in case_ids if c in reqs}
        placeholders = ",".join("?" for _ in campaign_ids)
        rows = ads_db.execute(
            f"SELECT ad_id, media_path FROM ads WHERE campaign_id IN ({placeholders})",
            tuple(sorted(campaign_ids)),
        ).fetchall()
        for row in rows:
            rels = media_paths_for_ad(row["media_path"])
            resolved = resolve_media_files(row["media_path"], dataset_dir=paths.dataset_dir)
            for rel, abs_path in zip(rels, resolved):
                key = str(abs_path.resolve()) if abs_path.exists() else f"missing:{rel}"
                if key in unique_files:
                    continue
                unique_files.add(key)
                if not abs_path.is_file():
                    kinds["missing"] += 1
                elif abs_path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}:
                    kinds["image"] += 1
                elif abs_path.suffix.lower() in {".mp4", ".mov", ".webm", ".mkv", ".m4v"}:
                    kinds["video"] += 1
                else:
                    kinds["other"] += 1
        return {
            "unique_media_paths": len(unique_files),
            "kinds": kinds,
            "campaigns": sorted(campaign_ids),
            "note": "Upper-bound unique assets across pilot campaigns (not only funded ads).",
        }
    finally:
        ads_db.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=12)
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=CODE_DIR / "dev_outputs" / "phase6c_pilot",
    )
    args = parser.parse_args()
    paths = DatasetPaths.from_repo_root()
    case_ids = select_pilot_case_ids(target=args.target, paths=paths)
    assets = _estimate_unique_assets(case_ids, paths)

    # Max model calls: interpret + synthesize + multimodal per unique asset (upper bound).
    max_calls = {
        "interpretation": len(case_ids),
        "synthesis": len(case_ids),
        "multimodal_assets_upper_bound": assets["unique_media_paths"],
        "total_upper_bound": len(case_ids) * 2 + assets["unique_media_paths"],
    }

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    plan = {
        "status": "prepared_not_executed",
        "authorization_required": True,
        "provider": "gemini",
        "model": "gemini-2.0-flash",
        "case_ids": case_ids,
        "asset_estimate": assets,
        "max_model_calls": max_calls,
        "estimated_cost_usd": None,
        "cost_status": "unknown — model pricing not verified in this environment",
        "rate_limit_notes": [
            "Use max concurrency 1–2",
            "MARKETING_AI_MAX_RETRIES=2 with backoff",
            "Prefer creative observation cache reuse across cases",
        ],
        "proposed_execution_time_minutes": "15–40 depending on multimodal volume and rate limits",
        "max_authorized_cost_controls": {
            "MARKETING_AI_ALLOW_PAID": "1 (only after explicit authorization)",
            "CLI": "--max-model-calls 80 --max-estimated-cost 5.0",
        },
        "output_dir": str(out_dir / "live_run"),
        "do_not_overwrite": ["output.csv", "code/evaluation/evaluation.md", "code/caches/traces/scored"],
        "execution_command_powershell": (
            "$env:MARKETING_AI_PROVIDER='gemini'; "
            "$env:MARKETING_AI_MODEL='gemini-2.0-flash'; "
            "$env:MARKETING_AI_ALLOW_PAID='1'; "
            "py code/main.py --scored "
            + " ".join(f"--case {cid}" for cid in case_ids[:1])
            + "  # replace with --limit or a wrapper for all 12; "
            "prefer the documented multi-case command in PHASE_6C_AI_ENHANCEMENT.md"
        ),
    }

    # Write a runnable command file that still requires explicit env authorization.
    cases_arg = ",".join(case_ids)
    cmd = "\n".join(
        [
            "# Phase 6C pilot — REQUIRES explicit user authorization before running",
            "# Does NOT overwrite root output.csv",
            "$ErrorActionPreference = 'Stop'",
            "$env:MARKETING_AI_PROVIDER = 'gemini'",
            "$env:MARKETING_AI_MODEL = 'gemini-2.0-flash'",
            "$env:MARKETING_AI_ALLOW_PAID = '1'",
            "$out = 'code/dev_outputs/phase6c_pilot/live_run'",
            "New-Item -ItemType Directory -Force -Path $out, \"$out/traces\" | Out-Null",
            "$cases = @(",
            *[f"  '{cid}'" for cid in case_ids],
            ")",
            "foreach ($c in $cases) {",
            "  py code/main.py --scored --case $c --no-deterministic --allow-paid --multimodal `",
            "    --provider gemini --model gemini-2.0-flash `",
            "    --trace-dir \"$out/traces\" --max-model-calls 80 --max-estimated-cost 5.0 `",
            "    --json-summary \"$out/summary_$c.json\"",
            "}",
            "# After pilot: compare against code/dev_outputs/phase6c_baseline_deterministic/",
            f"# Case list: {cases_arg}",
            "",
        ]
    )
    (out_dir / "RUN_PILOT.ps1").write_text(cmd, encoding="utf-8")
    (out_dir / "pilot_plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    print(json.dumps(plan, indent=2))
    print(f"Wrote {out_dir / 'pilot_plan.json'}")
    print(f"Wrote {out_dir / 'RUN_PILOT.ps1'}")
    print("STOP: do not execute live pilot without explicit user authorization.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

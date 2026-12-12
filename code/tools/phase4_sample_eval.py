#!/usr/bin/env python3
"""Evaluate Phase 4 pipeline across all 37 sample requests (evaluation only)."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from marketing.ai.config import load_provider_config
from marketing.ai.fallback import DeterministicFallbackProvider
from marketing.ai.mock_provider import MockProvider
from marketing.ai.provider import create_provider
from marketing.decision import decide_case
from marketing.paths import DatasetPaths
from marketing.pipeline import run_case_pipeline
from marketing.replay import compare_decision_to_gold, load_sample_outputs


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["deterministic", "mock", "auto"], default="deterministic")
    parser.add_argument("--json-out", type=Path, default=None)
    args = parser.parse_args()

    paths = DatasetPaths.from_repo_root()
    gold = load_sample_outputs(paths)
    cfg = load_provider_config(repo_root=paths.repo_root)

    if args.mode == "deterministic":
        provider = DeterministicFallbackProvider(cfg)
        label = "deterministic_fallback"
    elif args.mode == "mock":
        provider = MockProvider(cfg)
        label = "mock"
    else:
        provider = create_provider(cfg)
        label = provider.name

    trace_dir = paths.repo_root / "code" / "caches" / "traces_phase4_samples"
    trace_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    with paths.sample_requests_csv.open(encoding="utf-8", newline="") as fh:
        case_ids = [r["case_id"] for r in csv.DictReader(fh)]

    summary = Counter()
    details = []

    for case_id in case_ids:
        summary["attempted"] += 1
        entry = {"case_id": case_id}
        try:
            decision = decide_case(case_id, paths=paths, prefer_sample=True)
            plan = run_case_pipeline(
                case_id,
                paths=paths,
                provider=provider,
                prefer_sample=True,
                use_ai_interpretation=True,
                use_multimodal=False,
                trace_dir=trace_dir,
            )
            gold_row = gold[case_id]
            cmp = compare_decision_to_gold(plan.decision or decision, gold_row)
            entry.update(
                {
                    "success": True,
                    "exact_allocation_match": cmp.exact_allocation_match,
                    "categories": cmp.categories,
                    "creative_count": len(plan.creative_recommendations_json),
                    "comparison_count": len(plan.comparisons_json),
                    "analyzed_count": sum(1 for c in plan.comparisons_json if c.get("status") == "analyzed"),
                    "proposed_count": sum(1 for c in plan.comparisons_json if c.get("status") == "proposed"),
                    "evidence_ref_count": len(plan.evidence_refs_json),
                    "rationale_len": len(plan.rationale or ""),
                    "validation_ok": (plan.meta.get("validation") or {}).get("ok"),
                    "provider_mode": plan.meta.get("interpret_mode"),
                    "usage": plan.meta.get("usage"),
                }
            )
            # Gold creative/comparison coverage expectations (presence, not exact text).
            gold_cre = json.loads(gold_row.get("creative_recommendations_json") or "[]")
            gold_cmp = json.loads(gold_row.get("comparisons_json") or "[]")
            entry["gold_creative"] = len(gold_cre)
            entry["gold_comparisons"] = len(gold_cmp)
            entry["creative_coverage"] = (len(plan.creative_recommendations_json) > 0) if gold_cre else True
            entry["comparison_coverage"] = (len(plan.comparisons_json) > 0) if gold_cmp else True
            if cmp.exact_allocation_match:
                summary["exact_allocation_match"] += 1
            else:
                summary["allocation_mismatch"] += 1
            if entry["creative_coverage"]:
                summary["creative_coverage_ok"] += 1
            else:
                summary["creative_coverage_miss"] += 1
            if entry["comparison_coverage"]:
                summary["comparison_coverage_ok"] += 1
            else:
                summary["comparison_coverage_miss"] += 1
            summary["success"] += 1
        except Exception as exc:  # noqa: BLE001
            summary["runtime_failure"] += 1
            entry.update({"success": False, "error": str(exc)})
        details.append(entry)

    ffmpeg = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
    provider_configured = bool(cfg.credentials_present and cfg.allow_paid_calls)

    report = {
        "mode": label,
        "provider_credentials_present": bool(cfg.credentials_present),
        "allow_paid_calls": bool(cfg.allow_paid_calls),
        "provider_configured_for_live": provider_configured,
        "ffmpeg_available": ffmpeg,
        "real_multimodal_executed": False,
        "summary": dict(summary),
        "cases": details,
    }

    print(json.dumps({"summary": report["summary"], "mode": label, "ffmpeg": ffmpeg, "live_provider": provider_configured}, indent=2))
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
        print(f"Wrote {args.json_out}")
    return 0 if summary.get("runtime_failure", 0) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Independent evaluation + baseline compare for Phase 6D hybrid candidate."""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CODE_DIR.parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from evaluation.evaluate_case import evaluate_case_record
from evaluation.report import write_evaluation_markdown
from evaluation.usage_report import summarize_usage, write_usage_report_markdown
from marketing.ai.usage import UsageEvent, UsageTracker
from marketing.evidence import EvidenceStore
from marketing.paths import DatasetPaths
from marketing.requests_loader import load_scored_requests


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--run-name", default="live_run_v2")
    args = parser.parse_args()
    run_dir = CODE_DIR / "dev_outputs" / "phase6d_hybrid_candidate" / str(args.run_name)
    candidate_csv = run_dir / "output_candidate.csv"
    if not candidate_csv.is_file():
        raise SystemExit(f"Missing candidate CSV: {candidate_csv}")

    paths = DatasetPaths.from_repo_root()
    rows = list(csv.DictReader(candidate_csv.open(encoding="utf-8")))
    expected = [r.case_id for r in load_scored_requests(paths)]
    if [r["case_id"] for r in rows] != expected:
        raise SystemExit("Candidate case_id order/coverage mismatch vs scored requests")

    trace_dir = run_dir / "traces"
    evaluations = []
    verdicts = Counter()
    hard = 0
    with EvidenceStore.open(paths) as store:
        for row in rows:
            # Parse JSON fields into native objects for evaluator.
            record = dict(row)
            for key in (
                "allocations_json",
                "decision_metrics_json",
                "creative_recommendations_json",
                "comparisons_json",
                "evidence_refs_json",
            ):
                record[key] = json.loads(row[key])
            record["unallocated_budget_usd"] = (
                None
                if row.get("unallocated_budget_usd") in (None, "")
                else float(row["unallocated_budget_usd"])
            )
            ev = evaluate_case_record(
                record,
                paths=paths,
                evidence=store,
                prefer_sample=False,
                trace_dir=trace_dir,
            )
            evaluations.append(ev)
            verdicts[str(ev.overall_verdict)] += 1
            if ev.hard_violation:
                hard += 1

    out_eval = run_dir / "evaluation"
    out_eval.mkdir(parents=True, exist_ok=True)
    write_evaluation_markdown(evaluations, out_eval / "evaluation.md")
    (out_eval / "evaluations.json").write_text(
        json.dumps([e.as_dict() for e in evaluations], indent=2, default=str),
        encoding="utf-8",
    )

    # Usage from ledger / orchestration
    ledger_path = run_dir / "checkpoints" / "usage_ledger.json"
    tracker = UsageTracker()
    if ledger_path.is_file():
        data = json.loads(ledger_path.read_text(encoding="utf-8"))
        tracker.load_events(list(data.get("events") or []))
    summary = summarize_usage(
        tracker,
        request_count=len(rows),
        run_label="phase6d_hybrid_candidate",
        role="agent",
    )
    write_usage_report_markdown([summary], out_eval / "usage_report.md")

    # Routing / fallback stats from traces
    routing = Counter()
    fallbacks = 0
    live_ai = 0
    for path in sorted(trace_dir.glob("*.json")):
        tr = json.loads(path.read_text(encoding="utf-8"))
        mode = (tr.get("routing") or {}).get("mode") or "unknown"
        routing[mode] += 1
        if (tr.get("routing") or {}).get("live_ai_effective"):
            live_ai += 1
        if tr.get("fallback_decisions"):
            fallbacks += 1

    report = {
        "cases": len(rows),
        "overall_verdicts": dict(verdicts),
        "hard_financial_violations": hard,
        "routing_modes": dict(routing),
        "live_ai_effective_traces": live_ai,
        "traces_with_fallback_notes": fallbacks,
        "usage_summary": summary,
    }
    (run_dir / "independent_evaluation_summary.json").write_text(
        json.dumps(report, indent=2, default=str), encoding="utf-8"
    )
    print(json.dumps(report, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

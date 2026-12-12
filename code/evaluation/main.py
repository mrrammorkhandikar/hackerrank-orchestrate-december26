#!/usr/bin/env python3
"""Independent evaluator entry point.

Examples:
  python code/evaluation/main.py --sample-csv path/to/sample_preds.csv --prefer-sample
  python code/evaluation/main.py --input path/to/preds.csv --scored --limit 20
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from evaluation.evaluate_case import evaluate_case_record
from evaluation.report import write_evaluation_markdown, write_evaluations_json
from evaluation.usage_report import summarize_usage, write_usage_report_markdown
from marketing.csv_serialize import read_output_csv
from marketing.evidence import EvidenceStore
from marketing.paths import DatasetPaths, resolve_repo_root
from marketing.replay import load_sample_outputs
from marketing.requests_loader import load_sample_requests, load_scored_requests


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Independent campaign agent evaluator")
    p.add_argument("--input", type=Path, required=True, help="Agent output CSV to evaluate")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--prefer-sample", action="store_true", default=False)
    src.add_argument("--scored", action="store_true", default=False)
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--case", type=str, default=None)
    p.add_argument("--trace-dir", type=Path, default=None)
    p.add_argument("--compare-gold", action="store_true", help="Compare sample preds to sample_output.csv")
    p.add_argument("--report", type=Path, required=True, help="Write evaluation markdown here")
    p.add_argument("--json-out", type=Path, default=None)
    p.add_argument("--usage-report", type=Path, default=None)
    p.add_argument("--usage-json", type=Path, default=None, help="Agent usage tracker JSON (optional)")
    p.add_argument("--run-label", type=str, default="evaluation")
    p.add_argument("--title", type=str, default="Independent Agent Evaluation")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    prefer_sample = bool(args.prefer_sample) or not bool(args.scored)
    if args.scored:
        prefer_sample = False

    repo = resolve_repo_root(CODE_DIR)
    paths = DatasetPaths.from_repo_root(repo)
    rows = read_output_csv(args.input)
    if args.case:
        rows = [r for r in rows if r["case_id"] == args.case]
    if args.limit is not None:
        rows = rows[: args.limit]

    gold = load_sample_outputs(paths) if args.compare_gold and prefer_sample else None

    started = time.perf_counter()
    evaluations = []
    with EvidenceStore.open(paths) as store:
        for row in rows:
            gold_row = gold.get(row["case_id"]) if gold else None
            ev = evaluate_case_record(
                row,
                paths=paths,
                evidence=store,
                prefer_sample=prefer_sample,
                trace_dir=args.trace_dir,
                gold_row=gold_row,
            )
            evaluations.append(ev)
    elapsed = time.perf_counter() - started

    write_evaluation_markdown(
        evaluations,
        args.report,
        title=args.title,
        run_label=args.run_label,
        limitations=[
            "Semantic visual understanding is unmarked or UNVERIFIED without live multimodal inspection.",
            "Hard feasibility, budget, eligibility, and funded secondary-limit checks use direct DB queries "
            "and marketing.metrics primitives (evaluation.independent_checks), not decide_for_context alone.",
            "decide_for_context remains a non-authoritative allocation cross-check; feasible alternatives "
            "may differ without automatic FAIL.",
            "Net-value unit economics and creative visual semantics have documented independent-check gaps.",
            "This report is not a substitute for the final 500-case scored evaluation.md unless run_label says so.",
        ],
        extra_summary={
            "input_csv": str(args.input),
            "elapsed_seconds": round(elapsed, 3),
            "prefer_sample": prefer_sample,
        },
    )
    if args.json_out:
        write_evaluations_json(evaluations, args.json_out)

    if args.usage_report:
        usage_payload = None
        if args.usage_json and args.usage_json.is_file():
            usage_payload = json.loads(args.usage_json.read_text(encoding="utf-8"))
        agent_summary = summarize_usage(
            usage_payload,
            request_count=len(rows),
            run_label=args.run_label,
            role="agent",
        )
        # Evaluator itself uses no paid model judge in Phase 5 default.
        eval_summary = summarize_usage(
            None,
            request_count=len(rows),
            run_label=args.run_label + "-evaluator",
            role="evaluator",
        )
        write_usage_report_markdown(
            [agent_summary, eval_summary],
            args.usage_report,
            correspond_to=str(args.input),
        )

    fails = sum(1 for e in evaluations if e.overall_verdict.value == "FAIL")
    print(
        json.dumps(
            {
                "cases": len(evaluations),
                "fail": fails,
                "report": str(args.report),
                "elapsed_seconds": elapsed,
            },
            indent=2,
        )
    )
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())

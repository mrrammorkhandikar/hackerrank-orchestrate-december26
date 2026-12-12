#!/usr/bin/env python3
"""CLI development harness for Phase 3 sample replay.

Examples (from repository root):

  python code/tools/replay_samples.py --case case_01
  python code/tools/replay_samples.py --all
  python code/tools/replay_samples.py --all --json-summary
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from marketing.decision import decide_case  # noqa: E402
from marketing.paths import DatasetPaths  # noqa: E402
from marketing.replay import (  # noqa: E402
    format_case_report,
    replay_all_samples,
    replay_case,
    summarize_replay,
)


def _print_decision(case_id: str, *, verbose: bool) -> None:
    decision = decide_case(case_id, prefer_sample=True)
    print(f"=== decision {case_id} ===")
    print(f"allocations: {decision.allocations_json()}")
    print(f"unallocated: {decision.unallocated_budget_usd}")
    print(f"objective: {decision.objective_calculation}")
    if verbose:
        print("--- metrics ---")
        for m in decision.decision_metrics:
            print(m)
        print("--- rejected ---")
        for key, reasons in decision.candidate_rejection_reasons.items():
            print(key, reasons)
        print("--- rationale ---")
        print(decision.rationale)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Phase 3 sample decision replay harness")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--case", help="Run a single sample case_id")
    group.add_argument("--all", action="store_true", help="Run all 37 sample cases")
    parser.add_argument("--compare", action="store_true", help="Compare against sample_output.csv")
    parser.add_argument("--verbose", action="store_true", help="Print metrics and rejections")
    parser.add_argument("--json-summary", action="store_true", help="Print JSON summary for --all")
    args = parser.parse_args(argv)

    DatasetPaths.from_repo_root()  # validate paths early

    if args.case:
        if args.compare:
            cmp = replay_case(args.case)
            print(format_case_report(cmp, verbose=True))
            return 0 if cmp.exact_allocation_match or cmp.alternative_valid else 1
        _print_decision(args.case, verbose=args.verbose or True)
        return 0

    results = replay_all_samples()
    for cmp in results:
        print(format_case_report(cmp, verbose=args.verbose))
        print()
    summary = summarize_replay(results)
    if args.json_summary:
        print(json.dumps(summary, indent=2, default=str))
    else:
        print("=== SUMMARY ===")
        print(f"total={summary['total']}")
        print(f"successful_executions={summary['successful_executions']}")
        print(f"runtime_failures={summary['runtime_failures']}")
        print(f"exact_allocation_matches={len(summary['exact_allocation_matches'])} {summary['exact_allocation_matches']}")
        print(f"alternative_valid={summary['alternative_valid']}")
        print(f"incorrect_allocations={summary['incorrect_allocations']}")
        print(f"budget_violations={summary['budget_violations']}")
        print(f"eligibility_violations={summary['eligibility_violations']}")
        print(f"secondary_violations={summary['secondary_violations']}")
        print(f"metric_mismatches={summary['metric_mismatches']}")
    return 0 if not summary["runtime_failures"] and not summary["incorrect_allocations"] else 2


if __name__ == "__main__":
    raise SystemExit(main())

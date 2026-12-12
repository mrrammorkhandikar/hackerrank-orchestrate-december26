#!/usr/bin/env python3
"""Official campaign agent entry point.

Safe default: deterministic, non-paid execution.

Examples:
  python code/main.py --sample --all
  python code/main.py --sample --case case_01
  python code/main.py --scored --limit 20
  python code/main.py --scored --all --output output.csv
  python code/main.py --scored --all --resume --output output.csv
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from marketing.paths import DatasetPaths, resolve_repo_root
from marketing.requests_loader import load_sample_requests, load_scored_requests
from marketing.solution import Solution, default_case_ids
from marketing.version import SOLUTION_VERSION


def _parse_cases_arg(raw: str, *, paths: DatasetPaths, sample: bool) -> list[str]:
    """Parse --cases as comma-separated IDs or a JSON/text file path."""
    text = raw.strip()
    path = Path(text)
    ids: list[str]
    if path.is_file():
        body = path.read_text(encoding="utf-8").strip()
        if body.startswith("["):
            import json as _json

            payload = _json.loads(body)
            if isinstance(payload, dict) and "case_ids" in payload:
                ids = [str(x) for x in payload["case_ids"]]
            elif isinstance(payload, list):
                ids = [str(x) for x in payload]
            else:
                raise SystemExit(f"Unsupported JSON cases file shape: {path}")
        else:
            ids = [ln.strip() for ln in body.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    else:
        ids = [part.strip() for part in text.split(",") if part.strip()]
    if not ids:
        raise SystemExit("No case_ids parsed from --cases")
    known = {
        r.case_id
        for r in (load_sample_requests(paths) if sample else load_scored_requests(paths))
    }
    missing = [c for c in ids if c not in known]
    if missing:
        raise SystemExit(f"Unknown case_ids for selected set: {missing[:5]}")
    return ids


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="code/main.py",
        description="HackerRank Orchestrate Dec 2026 — Are the Campaigns Working?",
    )
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--sample", action="store_true", help="Use sample_marketing_requests.csv")
    src.add_argument("--scored", action="store_true", help="Use marketing_requests.csv")

    sel = p.add_mutually_exclusive_group()
    sel.add_argument("--all", action="store_true", help="Process all requests in the selected set")
    sel.add_argument("--case", type=str, default=None, help="Process a single case_id")
    sel.add_argument(
        "--cases",
        type=str,
        default=None,
        help="Comma-separated case_ids or path to a text/JSON list (shared batch budgets)",
    )
    sel.add_argument("--limit", type=int, default=None, help="Process the first N requests in order")

    p.add_argument("--output", type=Path, default=None, help="Write output CSV (atomic)")
    p.add_argument("--provider", type=str, default=None, help="Provider: auto|fallback|mock|openai|gemini|none")
    p.add_argument("--model", type=str, default=None, help="Model id (required for live paid calls)")
    p.add_argument(
        "--deterministic",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Deterministic non-paid mode (default: true). Use --no-deterministic for live when authorized.",
    )
    p.add_argument(
        "--multimodal",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="Enable multimodal creative inspection via provider (default: false)",
    )
    p.add_argument(
        "--ai-interpretation",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Enable AI/constraint interpretation layer (default: true; falls back deterministically)",
    )
    p.add_argument(
        "--ai-routing",
        choices=["off", "targeted", "always"],
        default="off",
        help="Hybrid AI routing: off (flags only), targeted (feature-based), always (all cases live-capable)",
    )
    p.add_argument("--trace-dir", type=Path, default=None, help="Directory for per-case runtime traces")
    p.add_argument("--checkpoint-dir", type=Path, default=None, help="Directory for per-case checkpoints")
    p.add_argument("--resume", action="store_true", help="Resume from compatible checkpoints")
    p.add_argument("--max-concurrency", type=int, default=2, help="Bounded worker concurrency (default: 2)")
    p.add_argument("--max-retries", type=int, default=2, help="Per-case retry limit for transient errors")
    p.add_argument("--dry-run", action="store_true", help="Skip real pipeline; emit placeholder rows")
    p.add_argument("--max-model-calls", type=int, default=None, help="Stop scheduling new live model work after N calls")
    p.add_argument(
        "--max-estimated-cost",
        type=float,
        default=None,
        help="Stop scheduling new live model work after estimated USD cost",
    )
    p.add_argument(
        "--allow-paid",
        action="store_true",
        help="Explicit authorization for paid live API calls (also requires credentials + MARKETING_AI_ALLOW_PAID)",
    )
    p.add_argument("--repo-root", type=Path, default=None, help="Override repository root")
    p.add_argument("--json-summary", type=Path, default=None, help="Write batch summary JSON")
    p.add_argument("--version", action="store_true", help="Print solution version and exit")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        print(SOLUTION_VERSION)
        return 0

    if not args.all and args.case is None and args.cases is None and args.limit is None:
        parser.error("Specify --all, --case CASE_ID, --cases LIST, or --limit N")

    repo_root = resolve_repo_root(args.repo_root) if args.repo_root else resolve_repo_root(CODE_DIR)
    paths = DatasetPaths.from_repo_root(repo_root)

    solution = Solution.create(
        repo_root=repo_root,
        deterministic=args.deterministic,
        provider_name=args.provider,
        model=args.model,
        allow_paid=bool(args.allow_paid),
    )
    if solution.provider_mode_note:
        print(f"WARNING: {solution.provider_mode_note}", file=sys.stderr)

    if args.cases:
        case_ids = _parse_cases_arg(args.cases, paths=paths, sample=bool(args.sample))
    else:
        case_ids = default_case_ids(
            sample=bool(args.sample),
            case_id=args.case,
            all_cases=bool(args.all),
            limit=args.limit,
            paths=paths,
        )

    # Default trace/checkpoint locations under code/caches (gitignored).
    trace_dir = args.trace_dir
    if trace_dir is None:
        label = "sample" if args.sample else "scored"
        trace_dir = paths.repo_root / "code" / "caches" / "traces" / label

    result = solution.run_cases(
        case_ids,
        prefer_sample=bool(args.sample),
        use_ai_interpretation=bool(args.ai_interpretation),
        use_multimodal=bool(args.multimodal),
        deterministic=bool(args.deterministic),
        ai_routing=str(args.ai_routing),
        max_workers=int(args.max_concurrency),
        max_retries=int(args.max_retries),
        dry_run=bool(args.dry_run),
        max_model_calls=args.max_model_calls,
        max_estimated_cost_usd=args.max_estimated_cost,
        allow_paid=bool(args.allow_paid),
        checkpoint_dir=args.checkpoint_dir,
        resume=bool(args.resume),
        trace_dir=trace_dir,
        output_path=args.output,
        require_complete_for_output=True,
    )

    summary = {
        "solution_version": SOLUTION_VERSION,
        "provider": getattr(solution.provider, "name", None),
        "provider_mode_note": solution.provider_mode_note,
        "case_count": len(case_ids),
        "success_count": len(result.ordered_records),
        "failures": result.failures,
        "elapsed_seconds": result.elapsed_seconds,
        "output_path": str(result.output_path) if result.output_path else None,
        "dataset_hash": result.dataset_hash,
        "config_fingerprint": result.config_fingerprint,
        "usage": result.usage_aggregate.get("shared_tracker"),
        "resumed_cases": result.usage_aggregate.get("resumed_cases"),
    }
    print(json.dumps({k: v for k, v in summary.items() if k != "config_fingerprint"}, indent=2))
    if args.json_summary:
        args.json_summary.parent.mkdir(parents=True, exist_ok=True)
        args.json_summary.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")

    if result.failures:
        print(f"FAILED cases ({len(result.failures)}): {', '.join(result.failures[:30])}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

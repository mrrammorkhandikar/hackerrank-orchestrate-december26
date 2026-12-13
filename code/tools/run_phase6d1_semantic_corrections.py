#!/usr/bin/env python3
"""Phase 6D.1 — regenerate semantic creative fields without paid AI or financial drift.

Preserves the selected hybrid live_run_v2 financial fields and unaffected AI outputs.
Writes a gitignored candidate under code/dev_outputs/phase6d1_semantic_candidate/.
Does not overwrite root output.csv until an operator promotes a validated candidate.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from marketing.csv_serialize import validate_output_csv, write_output_csv_atomic  # noqa: E402
from marketing.evidence import EvidenceStore  # noqa: E402
from marketing.paths import DatasetPaths  # noqa: E402
from marketing.pipeline import run_case_pipeline  # noqa: E402
from marketing.recommendations import question_asks_visual_still_or_image  # noqa: E402

REPO = CODE_DIR.parent
HYBRID_CSV = (
    CODE_DIR
    / "dev_outputs"
    / "phase6d_hybrid_candidate"
    / "live_run_v2"
    / "output_candidate.csv"
)
PRESERVED = CODE_DIR / "dev_outputs" / "phase6d1_preserved_hybrid"
OUT_DIR = CODE_DIR / "dev_outputs" / "phase6d1_semantic_candidate"
HYBRID_TRACES = CODE_DIR / "caches" / "traces" / "scored"
HYBRID_USAGE = (
    CODE_DIR
    / "dev_outputs"
    / "phase6d_hybrid_candidate"
    / "live_run_v2"
    / "evaluation"
)

# Regression selection from FINAL_SEMANTIC_COMPLIANCE_AUDIT.md (tests/regen only).
PEER_CASES = {
    "case_68",
    "case_72",
    "case_106",
    "case_131",
    "case_160",
    "case_170",
    "case_176",
    "case_190",
    "case_193",
    "case_229",
    "case_283",
    "case_300",
    "case_331",
    "case_359",
    "case_371",
    "case_377",
    "case_384",
    "case_494",
    "case_601",
}
STILL_FP_CASES = {
    "case_68",
    "case_72",
    "case_78",
    "case_106",
    "case_107",
    "case_131",
    "case_160",
    "case_170",
    "case_176",
    "case_188",
    "case_190",
    "case_193",
    "case_229",
    "case_275",
    "case_283",
    "case_300",
    "case_331",
    "case_359",
    "case_371",
    "case_377",
    "case_384",
    "case_494",
    "case_588",
    "case_596",
    "case_601",
    "case_610",
}
VIDEO_CASES = {"case_236"}
LANGUAGE_PARTIAL = {"case_642", "case_643"}
UNALLOC_PARTIAL = {"case_282", "case_518"}

FINANCIAL_FIELDS = (
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
)
# Keep completed/proposed comparison objects from the hybrid (already validated).
LOCKED_NONFINANCIAL = ("comparisons_json",)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def financial_fingerprint(rows: list[dict[str, str]]) -> str:
    parts = []
    for r in sorted(rows, key=lambda x: x["case_id"]):
        parts.append(
            "|".join(
                [
                    r["case_id"],
                    r["allocations_json"],
                    r["unallocated_budget_usd"],
                    r["decision_metrics_json"],
                ]
            )
        )
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def load_requests(paths: DatasetPaths) -> dict[str, str]:
    qmap: dict[str, str] = {}
    for name in ("marketing_requests.csv", "sample_marketing_requests.csv"):
        p = paths.dataset_dir / name
        if not p.exists():
            continue
        with p.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                qmap[row["case_id"]] = row.get("question") or ""
    return qmap


def classify_regen_reasons(case_id: str, question: str, creative_json: str) -> list[str]:
    reasons: list[str] = []
    if case_id in PEER_CASES:
        reasons.append("peer_inspiration")
    if case_id in STILL_FP_CASES:
        reasons.append("still_image_false_positive")
    if case_id in VIDEO_CASES:
        reasons.append("video_opening_fallback")
    if case_id in LANGUAGE_PARTIAL:
        reasons.append("language_alignment_partial")
    if case_id in UNALLOC_PARTIAL:
        reasons.append("unallocated_change_evidence")
    # Feature-based catch for cup template still present
    try:
        cre = json.loads(creative_json or "[]")
    except json.JSONDecodeError:
        cre = []
    for rec in cre:
        change = str(rec.get("proposed_change") or "").lower()
        if "cup count" in change or ("flavor" in change and "framing" in change):
            if not question_asks_visual_still_or_image(question) or not re.search(
                r"\b(cup|framing|flavor)\b", question or "", re.I
            ):
                if "still_image_false_positive" not in reasons:
                    reasons.append("still_image_false_positive")
        if rec.get("element") in {"peer-inspired copy", "delivery copy"} and rec.get("reference") in (
            None,
            "",
        ):
            if "peer_inspiration" not in reasons and re.search(r"\bpeer\b", question or "", re.I):
                reasons.append("peer_inspiration")
    return reasons


def json_cell(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--hybrid-csv",
        type=Path,
        default=HYBRID_CSV,
        help="Selected hybrid candidate CSV (default live_run_v2)",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=OUT_DIR,
        help="Gitignored candidate output directory",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional cap on regenerated cases (debug)",
    )
    args = parser.parse_args()

    hybrid_path = args.hybrid_csv
    if not hybrid_path.exists():
        # Fall back to preserved copy or root output
        for alt in (
            PRESERVED / "output_selected_hybrid.csv",
            REPO / "output.csv",
        ):
            if alt.exists():
                hybrid_path = alt
                break
        else:
            print("ERROR: hybrid CSV not found", file=sys.stderr)
            return 1

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    traces_out = out_dir / "traces" / "scored"
    traces_out.mkdir(parents=True, exist_ok=True)

    paths = DatasetPaths.from_repo_root(REPO)
    questions = load_requests(paths)

    with hybrid_path.open(encoding="utf-8", newline="") as f:
        hybrid_rows = list(csv.DictReader(f))
    hybrid_by_id = {r["case_id"]: r for r in hybrid_rows}
    hybrid_fp = financial_fingerprint(hybrid_rows)
    hybrid_sha = sha256_file(hybrid_path)

    regen_plan: dict[str, list[str]] = {}
    for cid, row in hybrid_by_id.items():
        reasons = classify_regen_reasons(cid, questions.get(cid, ""), row.get("creative_recommendations_json", ""))
        if reasons:
            regen_plan[cid] = reasons

    # Ensure audit sets are included even if creative already empty
    for cid in PEER_CASES | STILL_FP_CASES | VIDEO_CASES | LANGUAGE_PARTIAL | UNALLOC_PARTIAL:
        if cid in hybrid_by_id and cid not in regen_plan:
            regen_plan[cid] = classify_regen_reasons(cid, questions.get(cid, ""), "[]") or ["audit_listed"]

    regen_ids = sorted(regen_plan.keys())
    if args.limit is not None:
        regen_ids = regen_ids[: args.limit]

    print(f"Hybrid SHA256: {hybrid_sha}")
    print(f"Financial fingerprint: {hybrid_fp}")
    print(f"Cases to regenerate deterministically: {len(regen_ids)}")

    retained_ai: list[str] = []
    regenerated: dict[str, dict[str, Any]] = {}

    with EvidenceStore.open(paths) as store:
        for i, cid in enumerate(regen_ids, 1):
            print(f"[{i}/{len(regen_ids)}] regenerating {cid} ({','.join(regen_plan[cid])})")
            plan = run_case_pipeline(
                cid,
                paths=paths,
                evidence=store,
                prefer_sample=False,
                use_ai_interpretation=False,
                use_multimodal=False,
                use_ai_synthesis=False,
                inspect_peer_media=False,
                force_deterministic_provider=True,
                ai_routing="off",
                lock_financial_allocations=True,
                trace_dir=traces_out,
            )
            hybrid = hybrid_by_id[cid]
            # Lock financial + comparisons from hybrid; take semantic fields from regen.
            merged = {
                "case_id": cid,
                "allocations_json": json.loads(hybrid["allocations_json"] or "[]"),
                "unallocated_budget_usd": (
                    int(float(hybrid["unallocated_budget_usd"]))
                    if float(hybrid["unallocated_budget_usd"]).is_integer()
                    else float(hybrid["unallocated_budget_usd"])
                ),
                "decision_metrics_json": json.loads(hybrid["decision_metrics_json"] or "[]"),
                "creative_recommendations_json": plan.creative_recommendations_json,
                "comparisons_json": json.loads(hybrid["comparisons_json"] or "[]"),
                "rationale": plan.rationale,
                "evidence_refs_json": plan.evidence_refs_json,
            }
            # Sanity: financial identity vs hybrid string forms
            assert json_cell(merged["allocations_json"]) == hybrid["allocations_json"] or json.loads(
                hybrid["allocations_json"]
            ) == merged["allocations_json"]
            regenerated[cid] = {
                "record": merged,
                "reasons": regen_plan[cid],
                "meta": {
                    "usage": plan.meta.get("usage"),
                    "routing": plan.meta.get("routing"),
                    "provider": plan.meta.get("provider"),
                },
            }

    # Assemble full 500-row candidate in marketing_requests.csv order (not lex sort).
    scored_order_path = paths.dataset_dir / "marketing_requests.csv"
    with scored_order_path.open(encoding="utf-8", newline="") as f:
        request_order = [r["case_id"] for r in csv.DictReader(f) if r.get("case_id")]
    if len(request_order) != len(hybrid_by_id) or set(request_order) != set(hybrid_by_id):
        print("ERROR: scored request order does not match hybrid case coverage", file=sys.stderr)
        return 2

    candidate_records: list[dict[str, Any]] = []
    for cid in request_order:
        row = hybrid_by_id[cid]
        if cid in regenerated:
            candidate_records.append(regenerated[cid]["record"])
        else:
            retained_ai.append(cid)
            candidate_records.append(
                {
                    "case_id": cid,
                    "allocations_json": json.loads(row["allocations_json"] or "[]"),
                    "unallocated_budget_usd": (
                        int(float(row["unallocated_budget_usd"]))
                        if float(row["unallocated_budget_usd"]).is_integer()
                        else float(row["unallocated_budget_usd"])
                    ),
                    "decision_metrics_json": json.loads(row["decision_metrics_json"] or "[]"),
                    "creative_recommendations_json": json.loads(row["creative_recommendations_json"] or "[]"),
                    "comparisons_json": json.loads(row["comparisons_json"] or "[]"),
                    "rationale": row.get("rationale") or "",
                    "evidence_refs_json": json.loads(row["evidence_refs_json"] or "[]"),
                }
            )
            # Copy hybrid trace unchanged
            src = HYBRID_TRACES / f"{cid}.json"
            dst = traces_out / f"{cid}.json"
            if src.exists() and not dst.exists():
                shutil.copy2(src, dst)

    out_csv = out_dir / "output_candidate.csv"
    write_output_csv_atomic(out_csv, candidate_records)
    validate_output_csv(out_csv, expected_case_ids=[r["case_id"] for r in candidate_records])

    # Re-read for fingerprint
    with out_csv.open(encoding="utf-8", newline="") as f:
        cand_rows = list(csv.DictReader(f))
    cand_fp = financial_fingerprint(cand_rows)
    cand_sha = sha256_file(out_csv)

    if cand_fp != hybrid_fp:
        print("ERROR: financial fingerprint drift after merge", file=sys.stderr)
        print(f"  hybrid={hybrid_fp}", file=sys.stderr)
        print(f"  candidate={cand_fp}", file=sys.stderr)
        return 2

    # Copy hybrid usage report for honest accounting (no new paid calls)
    usage_dir = out_dir / "evaluation"
    usage_dir.mkdir(parents=True, exist_ok=True)
    for name in ("usage_report.md", "evaluation.md"):
        src = HYBRID_USAGE / name
        if src.exists():
            shutil.copy2(src, usage_dir / f"hybrid_preserved_{name}")

    manifest = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "hybrid_csv": str(hybrid_path).replace("\\", "/"),
        "hybrid_sha256": hybrid_sha,
        "candidate_sha256": cand_sha,
        "financial_field_fingerprint_sha256": cand_fp,
        "financial_fingerprint_matches_hybrid": cand_fp == hybrid_fp,
        "n_rows": len(cand_rows),
        "n_unique": len({r["case_id"] for r in cand_rows}),
        "n_regenerated_deterministic": len(regenerated),
        "n_retained_hybrid_ai": len(retained_ai),
        "regenerated_case_ids": sorted(regenerated.keys()),
        "regen_reasons": {cid: regenerated[cid]["reasons"] for cid in sorted(regenerated)},
        "retained_case_ids_count": len(retained_ai),
        "ai_usage_accounting": {
            "new_paid_api_calls": 0,
            "note": (
                "Semantic corrections regenerated with force_deterministic_provider; "
                "no new Gemini calls. Prior hybrid live_run_v2 usage remains the sole "
                "paid-provider ledger for retained AI-authored rows."
            ),
            "hybrid_usage_report": "evaluation/hybrid_preserved_usage_report.md",
        },
        "traces_dir": str(traces_out.relative_to(REPO)).replace("\\", "/"),
        "output_candidate": str(out_csv.relative_to(REPO)).replace("\\", "/"),
    }
    (out_dir / "regen_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (PRESERVED / "hybrid_fingerprint.json").write_text(
        json.dumps(
            {
                "root_or_hybrid_sha256": hybrid_sha,
                "financial_field_fingerprint_sha256": hybrid_fp,
                "preserved_at": datetime.now(timezone.utc).isoformat(),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(json.dumps({k: manifest[k] for k in (
        "candidate_sha256",
        "financial_field_fingerprint_sha256",
        "financial_fingerprint_matches_hybrid",
        "n_regenerated_deterministic",
        "n_retained_hybrid_ai",
        "output_candidate",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

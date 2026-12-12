"""Preserve hybrid live_run_v2 fingerprint and sample failing case outputs."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output.csv"
CAND = ROOT / "code/dev_outputs/phase6d_hybrid_candidate/live_run_v2/output_candidate.csv"
PRESERVE = ROOT / "code/dev_outputs/phase6d1_preserved_hybrid"


def sha256(path: Path) -> str:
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


def main() -> None:
    PRESERVE.mkdir(parents=True, exist_ok=True)
    h1 = sha256(OUT)
    h2 = sha256(CAND)
    rows = list(csv.DictReader(OUT.open(encoding="utf-8")))
    fp = financial_fingerprint(rows)
    meta = {
        "root_output_sha256": h1,
        "candidate_output_sha256": h2,
        "outputs_match": h1 == h2,
        "n_rows": len(rows),
        "n_unique_case_ids": len({r["case_id"] for r in rows}),
        "financial_field_fingerprint_sha256": fp,
        "source_candidate": str(CAND.relative_to(ROOT)).replace("\\", "/"),
    }
    (PRESERVE / "hybrid_fingerprint.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )
    # Copy output bytes for preservation (do not overwrite later)
    (PRESERVE / "output_selected_hybrid.csv").write_bytes(OUT.read_bytes())
    print(json.dumps(meta, indent=2))

    samples = {}
    for cid in [
        "case_236",
        "case_68",
        "case_78",
        "case_282",
        "case_518",
        "case_642",
        "case_643",
        "case_601",
    ]:
        r = next(x for x in rows if x["case_id"] == cid)
        cre = json.loads(r["creative_recommendations_json"] or "[]")
        samples[cid] = {
            "unallocated_budget_usd": r["unallocated_budget_usd"],
            "allocations_json": json.loads(r["allocations_json"] or "[]"),
            "creative_recommendations_json": cre,
            "rationale_preview": (r.get("rationale") or "")[:500],
        }
    (PRESERVE / "sample_failing_cases_before.json").write_text(
        json.dumps(samples, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print("preserved to", PRESERVE)


if __name__ == "__main__":
    main()

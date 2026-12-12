"""Select and independently review >=30 diverse scored cases."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path

import sys

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from evaluation.independent_checks import (  # noqa: E402
    historical_spend_usd,
    recompute_placement_metrics,
)
from marketing.context import build_case_context  # noqa: E402
from marketing.evidence import EvidenceStore  # noqa: E402
from marketing.paths import DatasetPaths  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def _score_diversity(req: dict[str, str]) -> tuple:
    q = req.get("question") or ""
    flags = (
        req["objective"],
        req["secondary_operator"],
        "video" if re.search(r"video|opening|timestamp|playback", q, re.I) else "",
        "image" if re.search(r"image|carousel|photo|visual", q, re.I) else "",
        "lang" if re.search(r"language|locale", q, re.I) else "",
        "peer" if re.search(r"\bpeer\b", q, re.I) else "",
        "ab" if re.search(r"A/B|comparison|test|arm", q, re.I) else "",
        "price" if re.search(r"\$\s*\d+.*(arm|setup)", q, re.I) else "",
        "deadline" if re.search(r"result(?:s)?\s+by\s+\d{4}", q, re.I) else "",
        "net" if req["objective"] == "net_value" else "",
        "fulfill" if re.search(r"fulfill|capacity|booking", q, re.I) else "",
        "shared" if re.search(r"shared|cap|limit", q, re.I) else "",
        "pending" if re.search(r"pending|partial|forecast|stress", q, re.I) else "",
        "creative" if re.search(r"creative|headline|copy|CTA|call to action", q, re.I) else "",
    )
    return flags


def select_cases(n: int = 32) -> list[str]:
    with (ROOT / "dataset" / "marketing_requests.csv").open(encoding="utf-8", newline="") as f:
        reqs = list(csv.DictReader(f))
    # Pilot set + diversity fill
    pilot = [
        "case_58",
        "case_59",
        "case_81",
        "case_111",
        "case_143",
        "case_165",
        "case_166",
        "case_210",
        "case_219",
        "case_224",
        "case_234",
        "case_272",
        "case_380",
        "case_429",
        "case_433",
        "case_442",
        "case_516",
        "case_520",
        "case_559",
        "case_610",
    ]
    chosen: list[str] = []
    seen_flags: set[tuple] = set()
    by_id = {r["case_id"]: r for r in reqs}
    for cid in pilot:
        if cid in by_id:
            chosen.append(cid)
            seen_flags.add(_score_diversity(by_id[cid]))
    # Stable diversity fill
    ranked = sorted(
        reqs,
        key=lambda r: hashlib.sha256(f"phase6-review|{r['case_id']}".encode()).hexdigest(),
    )
    for r in ranked:
        if r["case_id"] in chosen:
            continue
        flags = _score_diversity(r)
        if flags not in seen_flags or len(chosen) < n:
            chosen.append(r["case_id"])
            seen_flags.add(flags)
        if len(chosen) >= n:
            break
    return chosen[:n]


def review_case(case_id: str, row: dict[str, str], store: EvidenceStore, paths: DatasetPaths) -> dict:
    req_rows = {
        r["case_id"]: r
        for r in csv.DictReader((ROOT / "dataset" / "marketing_requests.csv").open(encoding="utf-8", newline=""))
    }
    req = req_rows[case_id]
    ctx = build_case_context(case_id, paths=paths, evidence=store, prefer_sample=False)
    allocs = json.loads(row["allocations_json"])
    metrics = json.loads(row["decision_metrics_json"])
    creatives = json.loads(row["creative_recommendations_json"])
    cmps = json.loads(row["comparisons_json"])
    refs = json.loads(row["evidence_refs_json"])
    unalloc = Decimal(row["unallocated_budget_usd"])
    allocated = sum((Decimal(str(a["allocation_usd"])) for a in allocs), Decimal("0"))
    budget = Decimal(req["budget_usd"])

    defects: list[str] = []
    notes: list[str] = []

    if allocated + unalloc != budget:
        defects.append("budget_identity_broken")

    # Independent recompute for funded placements
    for a in allocs:
        ad = str(a.get("ad_variant_id"))
        sid = str((a.get("scope") or {}).get("scope_id"))
        recomputed = recompute_placement_metrics(store, request=ctx.request, ad_id=ad, scope_id=sid)
        if recomputed["secondary"].get("meets_limit") is False:
            defects.append(f"funded_secondary_fail:{ad}@{sid}")
        spend = historical_spend_usd(store, scope_id=sid, ad_id=ad, as_of=req["as_of"])
        notes.append(f"hist_spend {ad}@{sid}={spend}")

    # Question coverage heuristics
    q = req["question"]
    if (
        re.search(
            r"\bA/B\b|completed comparison|propose (?:a |an )?(?:test|experiment)|per-?arm",
            q,
            re.I,
        )
        and not cmps
    ):
        defects.append("comparison_question_without_comparisons_json")
    if re.search(r"creative|headline|copy|opening|image|video", q, re.I) and not creatives:
        notes.append("creative_question_without_creative_recs")
    if re.search(r"\$\s*\d+.*(arm|setup)", q, re.I):
        proposed = [c for c in cmps if c.get("status") == "proposed"]
        if proposed and not any(
            "estimated_cost_usd" in c or "fits_budget" in c for c in proposed
        ):
            defects.append("pricing_question_missing_cost_fields")
    if re.search(r"peer", q, re.I):
        if any("peer" in str(c).lower() for c in cmps + creatives + refs):
            notes.append("peer_mentioned_in_outputs")
        else:
            notes.append("peer_question_may_lack_explicit_peer_handling")

    # Unsupported visual claims
    for rec in creatives:
        text = f"{rec.get('element')} {rec.get('proposed_change')}"
        if re.search(r"shows|depicts|visible|scene shows", text, re.I) and not rec.get("reference"):
            defects.append("unsupported_visual_claim")

    # Scope eligibility
    eligible = {
        str(s.get("scope_id"))
        for s in ctx.scopes
        if s.get("eligible") in (1, "1", True)
    }
    for a in allocs:
        sid = str((a.get("scope") or {}).get("scope_id"))
        if sid not in eligible:
            defects.append(f"ineligible_scope:{sid}")

    return {
        "case_id": case_id,
        "campaign_id": req["campaign_id"],
        "objective": req["objective"],
        "as_of": req["as_of"],
        "budget_usd": float(budget),
        "allocated_usd": float(allocated),
        "unallocated_usd": float(unalloc),
        "n_allocations": len(allocs),
        "n_metrics": len(metrics),
        "n_creatives": len(creatives),
        "n_comparisons": len(cmps),
        "n_evidence_refs": len(refs),
        "question_excerpt": q[:240],
        "rationale_excerpt": (row.get("rationale") or "")[:240],
        "defects": defects,
        "notes": notes,
        "brief_title": (ctx.brief.title if ctx.brief else None),
    }


def main() -> None:
    paths = DatasetPaths.from_repo_root(ROOT)
    selected = select_cases(32)
    with (ROOT / "output.csv").open(encoding="utf-8", newline="") as f:
        rows = {r["case_id"]: r for r in csv.DictReader(f)}
    reviews = []
    with EvidenceStore.open(paths) as store:
        for cid in selected:
            reviews.append(review_case(cid, rows[cid], store, paths))
    defect_cases = [r for r in reviews if r["defects"]]
    out = {
        "selected_count": len(reviews),
        "selected_ids": selected,
        "defect_case_count": len(defect_cases),
        "reviews": reviews,
    }
    dest = ROOT / "code" / "dev_outputs" / "phase6_difficult_case_review.json"
    dest.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({"selected": selected, "defect_case_count": len(defect_cases), "defects": [
        {"case_id": r["case_id"], "defects": r["defects"]} for r in defect_cases
    ]}, indent=2))
    print("wrote", dest)


if __name__ == "__main__":
    main()

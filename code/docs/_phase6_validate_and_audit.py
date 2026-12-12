"""Phase 6 validation + aggregate quality audit for scored output."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COLS = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]
JSON_COLS = [
    "allocations_json",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
]


def validate_output() -> dict:
    req_path = ROOT / "dataset" / "marketing_requests.csv"
    out_path = ROOT / "output.csv"
    with req_path.open(encoding="utf-8", newline="") as f:
        reqs = list(csv.DictReader(f))
    req_ids = [r["case_id"] for r in reqs]
    budgets = {r["case_id"]: Decimal(r["budget_usd"]) for r in reqs}
    raw = out_path.read_bytes()
    issues: list[tuple[str, str, str]] = []
    if b"\r\n" in raw:
        issues.append(("*", "encoding", "CRLF"))
    with out_path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if list(reader.fieldnames) != COLS:
            issues.append(("*", "header", str(reader.fieldnames)))
        rows = list(reader)
    if len(rows) != 500:
        issues.append(("*", "count", str(len(rows))))
    if [r["case_id"] for r in rows] != req_ids:
        issues.append(("*", "ids", "ordering_or_set_mismatch"))
    if len(set(r["case_id"] for r in rows)) != len(rows):
        issues.append(("*", "ids", "duplicates"))

    for r in rows:
        for col in JSON_COLS:
            parsed = json.loads(r[col])
            if not isinstance(parsed, list):
                issues.append((r["case_id"], col, "not_list"))
                continue
            blob = json.dumps(parsed)
            if "NaN" in blob or "Infinity" in blob:
                issues.append((r["case_id"], col, "nan_inf"))
            for item in parsed:
                if not isinstance(item, dict):
                    issues.append((r["case_id"], col, "not_object"))
        un = Decimal(r["unallocated_budget_usd"])
        if un < 0:
            issues.append((r["case_id"], "unalloc", "negative"))
        allocs = json.loads(r["allocations_json"])
        total = un
        for a in allocs:
            amt = Decimal(str(a["allocation_usd"]))
            if amt < 0:
                issues.append((r["case_id"], "alloc", "negative"))
            total += amt
        if total != budgets[r["case_id"]]:
            bid = budgets[r["case_id"]]
            issues.append((r["case_id"], "budget", f"{total}!={bid}"))

    return {
        "rows": len(rows),
        "issues": len(issues),
        "issue_samples": issues[:20],
        "bytes": out_path.stat().st_size,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "lf_only": b"\r\n" not in raw,
        "utf8": True,
    }


def aggregate_stats() -> dict:
    with (ROOT / "dataset" / "marketing_requests.csv").open(encoding="utf-8", newline="") as f:
        reqs = {r["case_id"]: r for r in csv.DictReader(f)}
    with (ROOT / "output.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    obj = Counter()
    camp = Counter()
    total_req = Decimal("0")
    total_alloc = Decimal("0")
    total_un = Decimal("0")
    fully = partial = none = 0
    pending = failed_sec = missing_metric = 0
    unresolved_nl = creative = completed_cmp = proposed = peer = 0
    pricing = deadline = video = image = language = 0

    q_video = re.compile(r"\b(video|opening|playback|timestamp|segment)\b", re.I)
    q_image = re.compile(r"\b(image|photo|visual|carousel|thumbnail)\b", re.I)
    q_lang = re.compile(r"\b(language|locale|spanish|french|hindi|english)\b", re.I)
    q_peer = re.compile(r"\bpeer\b", re.I)
    q_price = re.compile(r"\$\s*\d+.*(per-?arm|each arm|setup)", re.I)
    q_deadline = re.compile(r"result(?:s)?\s+(?:by|before|deadline)\s+\d{4}-\d{2}-\d{2}", re.I)

    for r in rows:
        req = reqs[r["case_id"]]
        obj[req["objective"]] += 1
        camp[req["campaign_id"]] += 1
        budget = Decimal(req["budget_usd"])
        total_req += budget
        un = Decimal(r["unallocated_budget_usd"])
        allocs = json.loads(r["allocations_json"])
        allocated = sum((Decimal(str(a["allocation_usd"])) for a in allocs), Decimal("0"))
        total_alloc += allocated
        total_un += un
        if allocated == 0:
            none += 1
        elif un == 0:
            fully += 1
        else:
            partial += 1

        metrics = json.loads(r["decision_metrics_json"])
        if any((m.get("secondary") or {}).get("status") == "pending" for m in metrics):
            pending += 1
        if any((m.get("secondary") or {}).get("meets_limit") is False for m in metrics):
            failed_sec += 1
        if allocs and not metrics:
            missing_metric += 1
        if any(
            (m.get("primary") or {}).get("status") in {None, "unavailable"}
            or (m.get("secondary") or {}).get("status") == "unavailable"
            for m in metrics
        ):
            missing_metric += 1

        rationale = r.get("rationale") or ""
        if "unresolved" in rationale.lower() or "could not interpret" in rationale.lower():
            unresolved_nl += 1

        creatives = json.loads(r["creative_recommendations_json"])
        if creatives:
            creative += 1
        cmps = json.loads(r["comparisons_json"])
        if any(c.get("status") == "analyzed" for c in cmps):
            completed_cmp += 1
        if any(c.get("status") == "proposed" for c in cmps):
            proposed += 1

        q = req.get("question") or ""
        if q_peer.search(q):
            peer += 1
        if q_price.search(q):
            pricing += 1
        if q_deadline.search(q):
            deadline += 1
        if q_video.search(q):
            video += 1
        if q_image.search(q):
            image += 1
        if q_lang.search(q):
            language += 1

    return {
        "objective_type": dict(obj),
        "campaigns": len(camp),
        "campaign_counts": dict(camp.most_common()),
        "total_requested_budget_usd": float(total_req),
        "total_allocated_budget_usd": float(total_alloc),
        "total_unallocated_budget_usd": float(total_un),
        "fully_funded_cases": fully,
        "partially_funded_cases": partial,
        "completely_unallocated_cases": none,
        "pending_evidence_cases": pending,
        "failed_secondary_constraint_cases": failed_sec,
        "missing_primary_or_secondary_metric_signals": missing_metric,
        "unresolved_natural_language_constraint_signals": unresolved_nl,
        "creative_recommendation_cases": creative,
        "completed_comparison_cases": completed_cmp,
        "proposed_experiment_cases": proposed,
        "peer_comparison_question_cases": peer,
        "test_pricing_question_cases": pricing,
        "test_deadline_question_cases": deadline,
        "video_dependent_question_cases": video,
        "image_dependent_question_cases": image,
        "language_comparison_question_cases": language,
    }


def eval_distribution() -> dict:
    path = ROOT / "code" / "dev_outputs" / "phase6_evaluations.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        cases = data
    else:
        cases = data.get("evaluations") or data.get("cases") or data.get("results") or []
    if isinstance(cases, int):
        return {"raw_keys": list(data.keys()), "summary": data}
    overall = Counter()
    evidence = Counter()
    reasoning = Counter()
    decision = Counter()
    hard = 0
    failures = []
    for item in cases:
        if not isinstance(item, dict):
            continue
        ov = item.get("overall_verdict") or item.get("overall")
        overall[str(ov)] += 1
        evidence[str(item.get("evidence_verdict"))] += 1
        reasoning[str(item.get("reasoning_verdict"))] += 1
        decision[str(item.get("decision_verdict"))] += 1
        if item.get("hard_violation"):
            hard += 1
        if str(ov) in {"FAIL", "PARTIAL", "UNVERIFIED"}:
            failures.append(
                {
                    "case_id": item.get("case_id"),
                    "overall": ov,
                    "reasons": (item.get("reasons") or [])[:5],
                }
            )
    return {
        "count": len(cases) if isinstance(cases, list) else None,
        "overall": dict(overall),
        "evidence": dict(evidence),
        "reasoning": dict(reasoning),
        "decision": dict(decision),
        "hard_violations": hard,
        "non_pass_samples": failures[:40],
        "non_pass_count": len(failures),
    }


def main() -> None:
    out = {
        "validation": validate_output(),
        "aggregates": aggregate_stats(),
        "evaluator": eval_distribution(),
    }
    dest = ROOT / "code" / "dev_outputs" / "phase6_audit_summary.json"
    dest.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2)[:8000])
    print("wrote", dest)


if __name__ == "__main__":
    main()

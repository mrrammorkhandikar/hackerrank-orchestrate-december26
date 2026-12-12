"""Validate Phase 6D.1 semantic candidate against audit defects + financial lock."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAND = ROOT / "code/dev_outputs/phase6d1_semantic_candidate/output_candidate.csv"
HYBRID = ROOT / "code/dev_outputs/phase6d1_preserved_hybrid/output_selected_hybrid.csv"
TRACES = ROOT / "code/dev_outputs/phase6d1_semantic_candidate/traces/scored"
REQ = ROOT / "dataset/marketing_requests.csv"

PEER = {
    "case_68", "case_72", "case_106", "case_131", "case_160", "case_170", "case_176",
    "case_190", "case_193", "case_229", "case_283", "case_300", "case_331", "case_359",
    "case_371", "case_377", "case_384", "case_494", "case_601",
}
STILL_FP = {
    "case_68", "case_72", "case_78", "case_106", "case_107", "case_131", "case_160",
    "case_170", "case_176", "case_188", "case_190", "case_193", "case_229", "case_275",
    "case_283", "case_300", "case_331", "case_359", "case_371", "case_377", "case_384",
    "case_494", "case_588", "case_596", "case_601", "case_610",
}


def fp(rows):
    parts = [
        f"{r['case_id']}|{r['allocations_json']}|{r['unallocated_budget_usd']}|{r['decision_metrics_json']}"
        for r in sorted(rows, key=lambda x: x["case_id"])
    ]
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


def main() -> None:
    cand = list(csv.DictReader(CAND.open(encoding="utf-8")))
    hybrid = list(csv.DictReader(HYBRID.open(encoding="utf-8")))
    assert len(cand) == 500 and len({r["case_id"] for r in cand}) == 500
    assert fp(cand) == fp(hybrid), "financial drift"

    questions = {
        r["case_id"]: r["question"]
        for r in csv.DictReader(REQ.open(encoding="utf-8"))
    }
    by = {r["case_id"]: r for r in cand}
    findings = {"pass": [], "fail": []}

    # Still FP: no cup/flavor template unless question asks cup/framing/flavor
    for cid in sorted(STILL_FP):
        cre = json.loads(by[cid]["creative_recommendations_json"] or "[]")
        q = questions.get(cid, "")
        bad = []
        for rec in cre:
            ch = (rec.get("proposed_change") or "").lower()
            if ("cup count" in ch or ("flavor" in ch and "framing" in ch)) and not re.search(
                r"\b(cup|framing|flavor)\b", q, re.I
            ):
                bad.append(rec.get("element"))
        if bad:
            findings["fail"].append({"case": cid, "issue": "still_cup_template", "elements": bad})
        else:
            findings["pass"].append(cid + ":still_clean")

    # Peer citations
    for cid in sorted(PEER):
        cre = json.loads(by[cid]["creative_recommendations_json"] or "[]")
        peer_recs = [
            r for r in cre
            if "peer" in str(r.get("element") or "").lower()
            or (r.get("reference") and str(r.get("reference")).startswith("peer:"))
        ]
        if not peer_recs:
            findings["fail"].append({"case": cid, "issue": "missing_peer_rec"})
            continue
        ref = peer_recs[0].get("reference")
        change = peer_recs[0].get("proposed_change") or ""
        if not ref or "peer:" not in str(ref):
            if "no inspectable peer" not in change.lower():
                findings["fail"].append({"case": cid, "issue": "peer_ungrounded", "ref": ref})
            else:
                findings["pass"].append(cid + ":peer_disclosed")
        else:
            # Must not be generic bundled incentive without detail
            if "bundled peer incentive" in change and "|" not in str(ref):
                findings["fail"].append({"case": cid, "issue": "peer_generic"})
            else:
                findings["pass"].append(cid + ":peer_grounded")

    # case_236 video
    cre236 = json.loads(by["case_236"]["creative_recommendations_json"] or "[]")
    opening = [r for r in cre236 if r.get("element") == "video opening"]
    if not opening or not opening[0].get("reference"):
        findings["fail"].append({"case": "case_236", "issue": "no_opening_ref", "cre": cre236})
    else:
        findings["pass"].append("case_236:opening")

    # language
    for cid in ("case_642", "case_643"):
        cre = json.loads(by[cid]["creative_recommendations_json"] or "[]")
        els = [r.get("element") for r in cre]
        if "language alignment" not in els:
            findings["fail"].append({"case": cid, "issue": "no_language_alignment", "els": els})
        else:
            findings["pass"].append(cid + ":language")

    # unalloc change evidence
    for cid in ("case_282", "case_518"):
        rat = (by[cid].get("rationale") or "").lower()
        if "additional evidence that would change the plan" not in rat:
            findings["fail"].append({"case": cid, "issue": "no_change_evidence"})
        else:
            findings["pass"].append(cid + ":change_evidence")

    # Full scan cup template regressions
    cup_regress = []
    for r in cand:
        q = questions.get(r["case_id"], "")
        cre = json.loads(r["creative_recommendations_json"] or "[]")
        for rec in cre:
            ch = (rec.get("proposed_change") or "").lower()
            if "cup count" in ch and not re.search(r"\b(cup|framing|flavor)\b", q, re.I):
                cup_regress.append(r["case_id"])
                break
    if cup_regress:
        findings["fail"].append({"issue": "cup_regression_scan", "cases": cup_regress})
    else:
        findings["pass"].append("full_scan:no_false_cup")

    # traces
    n_traces = len(list(TRACES.glob("*.json"))) if TRACES.exists() else 0
    findings["n_traces"] = n_traces
    if n_traces != 500:
        findings["fail"].append({"issue": "trace_count", "n": n_traces})

    out = ROOT / "code/dev_outputs/phase6d1_semantic_candidate/validation_spotcheck.json"
    out.write_text(json.dumps(findings, indent=2) + "\n", encoding="utf-8")
    print("fails", len(findings["fail"]))
    print(json.dumps(findings["fail"], indent=2))
    print("passes", len(findings["pass"]), "traces", n_traces)


if __name__ == "__main__":
    main()

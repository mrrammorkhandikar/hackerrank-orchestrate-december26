#!/usr/bin/env python3
"""Second-pass deep verification of semantic audit candidates (read-only)."""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / "code"
sys.path.insert(0, str(CODE))

from marketing.propose import extract_test_pricing_from_question  # noqa: E402

OUT = {r["case_id"]: r for r in csv.DictReader((ROOT / "output.csv").open(encoding="utf-8"))}
REQS = {r["case_id"]: r for r in csv.DictReader((ROOT / "dataset" / "marketing_requests.csv").open(encoding="utf-8"))}
TRACE = CODE / "caches" / "traces" / "scored"
PRIOR = json.loads((CODE / "docs" / "_final_semantic_audit_findings.json").read_text(encoding="utf-8"))


def j(row, key):
    return json.loads(row.get(key) or "[]")


def tr(cid):
    p = TRACE / f"{cid}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def main() -> int:
    report: dict = {"verified_fails": [], "false_positive_fails": [], "pricing_deep": [], "video_deep": [], "peer_deep": [], "language_deep": [], "ab_sample": [], "partial_reclass": [], "unalloc_sample": []}

    # Reclassify prior FAILs
    for f in PRIOR["findings"]:
        if f["status"] != "FAIL":
            continue
        cid = f["case_id"]
        q = REQS[cid]["question"]
        comps = j(OUT[cid], "comparisons_json")
        analyzed = [c for c in comps if c.get("status") == "analyzed"]
        proposed = [c for c in comps if c.get("status") == "proposed"]
        if "Completed A/B" in f["requirement"]:
            # True completed ask?
            true_completed = bool(
                re.search(
                    r"\b(completed comparison|finished test|boston comparison|recover the observed difference|"
                    r"from the finished test|use the completed)\b",
                    q,
                    re.I,
                )
            )
            propose_ask = bool(re.search(r"\b(recommend an a/?b|what a/?b test|propose|draft|sketch)\b", q, re.I))
            if not true_completed and (propose_ask or proposed) and not analyzed:
                report["false_positive_fails"].append(
                    {
                        "case_id": cid,
                        "reason": "Question asks to recommend/propose A/B; proposed present; no completed test required",
                        "prior_requirement": f["requirement"],
                    }
                )
            else:
                report["verified_fails"].append({"case_id": cid, "requirement": f["requirement"], "q": q[:160]})
        elif "Video" in f["requirement"]:
            creat = j(OUT[cid], "creative_recommendations_json")
            rat = OUT[cid].get("rationale") or ""
            text = json.dumps({"c": creat, "r": rat}).lower()
            has_ts = bool(re.search(r"\b\d{1,2}:\d{2}", text) or re.search(r"\b\d{3,6}\s*ms\b", text))
            # segment windows like 00:03-00:04 or 'seconds'
            has_seg = bool(re.search(r"segment|opening|playback|frame", text))
            t = tr(cid)
            report["video_deep"].append(
                {
                    "case_id": cid,
                    "has_ts": has_ts,
                    "has_seg_lang": has_seg,
                    "creative": creat,
                    "rationale_snip": rat[:400],
                    "trace_keys": sorted(t.keys())[:40],
                    "routing": t.get("routing"),
                }
            )
            if not has_ts:
                report["verified_fails"].append(
                    {
                        "case_id": cid,
                        "requirement": f["requirement"],
                        "detail": "No MM:SS timestamp in creative_recommendations or rationale despite video/segment ask",
                    }
                )
        else:
            report["verified_fails"].append({"case_id": cid, "requirement": f["requirement"]})

    # Pricing proposed deep dive
    for cid, req in REQS.items():
        pricing = extract_test_pricing_from_question(req["question"])
        if not pricing:
            continue
        comps = j(OUT[cid], "comparisons_json")
        proposed = [c for c in comps if c.get("status") == "proposed"]
        unalloc = OUT[cid].get("unallocated_budget_usd")
        entry = {"case_id": cid, "pricing": pricing, "unalloc": unalloc, "proposed": proposed, "issues": []}
        if not proposed:
            entry["issues"].append("no_proposed")
        else:
            p = proposed[0]
            for key in ("estimated_cost_usd", "available_for_test_usd", "fits_budget", "decision_rule", "arms", "varied", "held_fixed"):
                if key not in p or p.get(key) in (None, [], ""):
                    entry["issues"].append(f"missing_{key}")
            if pricing.get("result_deadline") and "fits_deadline" not in p:
                entry["issues"].append("missing_fits_deadline")
            # timing fields
            if (pricing.get("delivery_days") is not None or pricing.get("reporting_days") is not None) and not re.search(
                r"day|deliver|report|settle", json.dumps(p), re.I
            ):
                entry["issues"].append("timing_not_in_object")
            try:
                per = float(pricing.get("price_per_arm_usd") or 0)
                fee = float(pricing.get("setup_fee_usd") or 0)
                expect = 2 * per + fee
                if p.get("estimated_cost_usd") is not None and abs(float(p["estimated_cost_usd"]) - expect) > 0.01:
                    entry["issues"].append(f"cost_mismatch got={p.get('estimated_cost_usd')} expect={expect}")
                if p.get("available_for_test_usd") is not None and abs(float(p["available_for_test_usd"]) - float(unalloc)) > 0.01:
                    entry["issues"].append(f"avail_mismatch got={p.get('available_for_test_usd')} unalloc={unalloc}")
            except Exception as exc:  # noqa: BLE001
                entry["issues"].append(f"numeric_err:{exc}")
        report["pricing_deep"].append(entry)

    # Peer deep
    peer_ids = [
        c
        for c, r in REQS.items()
        if re.search(r"\b(peer|competitor|rival brand|similar (company|advertiser|brand)|borrow that angle)\b", r["question"], re.I)
    ]
    for cid in peer_ids:
        row = OUT[cid]
        text = json.dumps(
            {
                "r": row.get("rationale"),
                "c": j(row, "creative_recommendations_json"),
                "e": j(row, "evidence_refs_json"),
                "comp": j(row, "comparisons_json"),
                "peers": tr(cid).get("peers") or tr(cid).get("peer_assessments"),
            },
            ensure_ascii=False,
        ).lower()
        report["peer_deep"].append(
            {
                "case_id": cid,
                "benchmark_claim": bool(re.search(r"\b(fair benchmark|as a benchmark|peer cpa|numerically comparable)\b", text)),
                "denies": bool(re.search(r"not (a )?fair|cannot set a fair|not comparable|inspiration", text)),
                "mentions_triad": bool(re.search(r"goal", text) and re.search(r"audience", text) and re.search(r"window|measurement|cutoff", text)),
                "rationale_snip": (row.get("rationale") or "")[:220],
            }
        )

    # Language deep
    lang_ids = [
        c
        for c, r in REQS.items()
        if re.search(r"\b(language|spanish|french|german|portuguese|localized|localisation|localization|translation|bilingual|locale)\b", r["question"], re.I)
    ]
    for cid in lang_ids:
        row = OUT[cid]
        creat = j(row, "creative_recommendations_json")
        text = json.dumps({"r": row.get("rationale"), "c": creat}, ensure_ascii=False).lower()
        report["language_deep"].append(
            {
                "case_id": cid,
                "creative_lang": bool(re.search(r"language_guess|creative language|spanish|french|german|portuguese|english|copy language", text)),
                "audience_lang": bool(re.search(r"audience language|language setting|locale", text)),
                "creative": creat,
                "rationale_snip": (row.get("rationale") or "")[:260],
            }
        )

    # Sample analyzed A/B quality (all 96 summarized)
    ab_stats = Counter()
    weak = []
    for cid in PRIOR["applicability"]["completed_ab_output"]:
        for c in j(OUT[cid], "comparisons_json"):
            if c.get("status") != "analyzed":
                continue
            arms = c.get("arms") or []
            varied = c.get("varied") or []
            held = c.get("held_fixed") or []
            finding = str(c.get("finding") or "")
            ok_struct = len(arms) >= 2 and len(varied) >= 1 and len(held) >= 1 and len(finding) > 20
            both = bool(
                re.search(r"(cost|cpa|outcome|primary|\$\d)", finding, re.I)
                and re.search(r"(uninstall|return|secondary|rate|limit|%)", finding, re.I)
            )
            if ok_struct and both:
                ab_stats["pass"] += 1
            elif ok_struct:
                ab_stats["struct_ok_metrics_weak"] += 1
                weak.append(cid)
            else:
                ab_stats["struct_weak"] += 1
                weak.append(cid)
    report["ab_sample"] = {"stats": dict(ab_stats), "weak_ids": sorted(set(weak))[:30], "weak_total": len(set(weak))}

    # Inspect a few weak AB
    report["ab_weak_examples"] = []
    for cid in sorted(set(weak))[:8]:
        analyzed = [c for c in j(OUT[cid], "comparisons_json") if c.get("status") == "analyzed"]
        report["ab_weak_examples"].append({"case_id": cid, "analyzed": analyzed[:1]})

    # Unallocated sample: cases with unalloc>0 and ask OR full budget
    un_issues = []
    for cid, row in OUT.items():
        u = float(row.get("unallocated_budget_usd") or 0)
        b = float(REQS[cid].get("budget_usd") or 0)
        if u <= 0:
            continue
        rat = row.get("rationale") or ""
        explains = bool(re.search(r"unalloc|unused|remaining|left un|not (booked|funded|allocated)", rat, re.I))
        change = bool(re.search(r"would change|additional evidence|if .{0,50}(confirm|settle|pending|eligible)", rat, re.I))
        ask = bool(re.search(r"unused|unallocated|remaining (budget|money|dollars|room)", REQS[cid]["question"], re.I))
        if ask or u == b:
            if not explains or (ask and not change and u == b):
                un_issues.append({"case_id": cid, "u": u, "b": b, "explains": explains, "change": change, "ask": ask, "snip": rat[:200]})
    report["unalloc_sample"] = {"flagged": un_issues[:25], "flagged_n": len(un_issues)}

    # Video cases without timestamps when asking opening/timestamp
    video_issues = []
    for cid, req in REQS.items():
        if not re.search(r"\b(video|opening|timestamp|playback|segment)\b", req["question"], re.I):
            continue
        creat = j(OUT[cid], "creative_recommendations_json")
        rat = OUT[cid].get("rationale") or ""
        text = json.dumps({"c": creat, "r": rat})
        has_ts = bool(re.search(r"\b\d{1,2}:\d{2}", text) or re.search(r"\b\d{3,6}\s*ms\b", text))
        audio_bad = bool(re.search(r"\b(voiceover|soundtrack|heard the|audio shows)\b", text, re.I))
        asks_detail = bool(re.search(r"timestamp|opening|clip itself|segment report|playback", req["question"], re.I))
        if asks_detail and not has_ts:
            video_issues.append({"case_id": cid, "creative_empty": creat == [], "snip": rat[:220]})
        if audio_bad:
            video_issues.append({"case_id": cid, "audio_claim": True, "snip": text[:220]})
    report["video_issues"] = video_issues

    # PARTIAL from prior — keep for report
    partial = [f for f in PRIOR["findings"] if f["status"] == "PARTIAL"]
    report["partial_counts"] = dict(Counter(f["requirement"] for f in partial))
    report["partial_ids"] = sorted({f["case_id"] for f in partial})

    out_path = CODE / "docs" / "_final_semantic_audit_deep.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in report.items() if k != "ab_weak_examples"}, indent=2))
    print("false_positive_fails", report["false_positive_fails"])
    print("verified_fails", report["verified_fails"])
    print("pricing issues:")
    for e in report["pricing_deep"]:
        if e["issues"]:
            print(e["case_id"], e["issues"], e["pricing"])
    print("video_issues", report["video_issues"])
    print("ab_stats", report["ab_sample"])
    print("unalloc_flagged_n", report["unalloc_sample"]["flagged_n"])
    print("Wrote", out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Read-only semantic compliance audit for Phase 6D live_run_v2 output.

Does not modify output.csv, dataset files, or evaluation rules.
Writes findings JSON beside this script for report authoring.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / "code"
OUT_PATH = ROOT / "output.csv"
REQ_PATH = ROOT / "dataset" / "marketing_requests.csv"
TRACE_DIR = CODE / "caches" / "traces" / "scored"
CAND_TRACE = CODE / "dev_outputs" / "phase6d_hybrid_candidate" / "live_run_v2" / "traces"
FINDINGS_PATH = Path(__file__).with_name("_final_semantic_audit_findings.json")

sys.path.insert(0, str(CODE))
from marketing.propose import extract_test_pricing_from_question  # noqa: E402


def load_csv(path: Path) -> dict[str, dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return {r["case_id"]: r for r in csv.DictReader(fh)}


def parse_json_cell(row: dict[str, str], key: str) -> Any:
    raw = row.get(key) or "[]"
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        return {"_parse_error": str(exc), "_raw": raw[:200]}


def load_trace(cid: str) -> dict[str, Any]:
    for base in (TRACE_DIR, CAND_TRACE):
        p = base / f"{cid}.json"
        if p.is_file():
            return json.loads(p.read_text(encoding="utf-8"))
    return {}


def blob_of(*parts: Any) -> str:
    return json.dumps(parts, ensure_ascii=False).lower()


def finding(
    case_id: str,
    requirement: str,
    evidence: str,
    observation: str,
    status: str,
    severity: str,
    correction: str,
    *,
    layer: str = "output",
) -> dict[str, str]:
    return {
        "case_id": case_id,
        "requirement": requirement,
        "evidence": evidence,
        "output_observation": observation,
        "status": status,
        "severity": severity,
        "recommended_correction": correction,
        "layer": layer,
    }


def classify(question: str) -> dict[str, bool]:
    q = question or ""
    return {
        "peer": bool(
            re.search(
                r"\b(peer|competitor|rival brand|similar (company|advertiser|brand)|borrow that angle)\b",
                q,
                re.I,
            )
        ),
        "language": bool(
            re.search(
                r"\b(language|spanish|french|german|portuguese|localized|localisation|"
                r"localization|translation|bilingual|locale)\b",
                q,
                re.I,
            )
        ),
        "video": bool(
            re.search(
                r"\b(video|opening shot|opening scene|playback|timestamp|frame at|"
                r"watch window|opening frame|seconds? into|segment)\b",
                q,
                re.I,
            )
        ),
        "ab_completed_q": bool(
            re.search(
                r"\b(completed (comparison|test|a/?b)|finished test|boston comparison|"
                r"recover the observed|from the finished test|ab-test|a/?b test)\b",
                q,
                re.I,
            )
        ),
        "ab_propose_q": bool(
            re.search(
                r"\b(propose|test next|follow-up|experiment|hold fixed|what would you (test|compare))\b",
                q,
                re.I,
            )
        ),
        "multi_variant": bool(
            re.search(
                r"\b(all (relevant )?(ads|variants|versions|creatives)|"
                r"each (of the )?(ads|variants|versions|creatives)|"
                r"compare (the )?(three|four|five|all|both).{0,40}(ads|variants|versions|creatives)|"
                r"which (of the )?(ads|creatives|versions|variants))\b",
                q,
                re.I,
            )
        )
        or bool(re.search(r"\b(ad_\d+.+\bad_\d+|ad_\d+\s+and\s+ad_\d+)\b", q, re.I)),
        "unallocated_ask": bool(
            re.search(
                r"\b(unused|unallocated|remaining (budget|money|dollars|room)|"
                r"what would change|additional evidence|leave .+ unallocated)\b",
                q,
                re.I,
            )
        ),
    }


AUDIO_CLAIM = re.compile(
    r"\b(audio|soundtrack|voiceover|voice-over|heard|music bed|spoken word|narrat)\b",
    re.I,
)
TS_REF = re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?(?:\s*[–\-]\s*\d{1,2}:\d{2}(?::\d{2})?)?\b")
MS_REF = re.compile(r"\b\d{3,6}\s*ms\b", re.I)


def audit_peer(cid: str, req: dict, row: dict, tr: dict) -> list[dict]:
    req_txt = req["question"]
    creat = parse_json_cell(row, "creative_recommendations_json")
    comps = parse_json_cell(row, "comparisons_json")
    evid = parse_json_cell(row, "evidence_refs_json")
    rat = row.get("rationale") or ""
    peers = tr.get("peers") or tr.get("peer_assessments") or []
    text = blob_of(rat, creat, comps, evid, peers)

    uses_as_benchmark = False
    if isinstance(peers, list):
        uses_as_benchmark = any(
            (p.get("use_as") == "benchmark" or p.get("comparable") is True) for p in peers if isinstance(p, dict)
        )
    claims_fair_benchmark = bool(
        re.search(r"\b(fair benchmark|numerical benchmark|use(?:s|d)? as a benchmark|peer cpa|peer cost)\b", text)
    )
    denies_benchmark = bool(
        re.search(
            r"\b(not (a )?fair|cannot (set|be) (a )?fair|not comparable|inspiration only|"
            r"cannot set a fair benchmark|peer performance cannot)\b",
            text,
        )
    )
    mentions_goal_aud_window = bool(
        re.search(r"goal", text) and re.search(r"audience", text) and re.search(r"(window|measurement|as_of|cutoff)", text)
    )

    rows: list[dict] = []
    if uses_as_benchmark or claims_fair_benchmark:
        if mentions_goal_aud_window:
            rows.append(
                finding(
                    cid,
                    "Peer numerical benchmark comparability",
                    "Request cites peer; output/trace treats peer as benchmark with goal/audience/window language",
                    f"comparable/benchmark claimed; goal/audience/window mentioned={mentions_goal_aud_window}",
                    "PASS",
                    "none",
                    "None",
                )
            )
        else:
            rows.append(
                finding(
                    cid,
                    "Peer numerical benchmark comparability",
                    "problem_statement: use peer performance as benchmark only when goal, audience, and measurement window are comparable",
                    f"Benchmark/comparable claim without clear goal+audience+window triad. Trace peers={peers[:2]!r}; rationale snippet={rat[:180]!r}",
                    "FAIL",
                    "high",
                    "Downgrade peer to inspiration unless goal, audience, and measurement window are explicitly comparable; cite all three.",
                )
            )
    else:
        # Expect denial or inspiration framing when peer is referenced
        if denies_benchmark or "inspiration" in text or "peer" in text:
            rows.append(
                finding(
                    cid,
                    "Peer numerical benchmark comparability",
                    "Peer referenced; numerical benchmark not used (or explicitly denied)",
                    f"denies_benchmark={denies_benchmark}; inspiration_or_peer_mentioned=True; Q asks peer angle",
                    "PASS",
                    "none",
                    "None",
                )
            )
        else:
            rows.append(
                finding(
                    cid,
                    "Peer numerical benchmark comparability",
                    "Request asks about peer; response should address comparability",
                    f"Little/no peer-comparability discussion in rationale/creative/comps. Q={req_txt[:140]!r}",
                    "PARTIAL",
                    "medium",
                    "Explicitly state whether peer goal/audience/window match and why numerical benchmark is/isn't used.",
                )
            )
    return rows


def audit_language(cid: str, req: dict, row: dict, tr: dict) -> list[dict]:
    creat = parse_json_cell(row, "creative_recommendations_json")
    evid = parse_json_cell(row, "evidence_refs_json")
    rat = row.get("rationale") or ""
    text = blob_of(rat, creat, evid, tr.get("creative") or tr.get("creative_observations"))
    has_creative_lang = bool(re.search(r"(creative.?language|language_guess|copy language|ad language|spanish|french|german|portuguese|english)", text))
    has_audience_lang = bool(re.search(r"(audience.?language|language setting|locale)", text))
    both = has_creative_lang and has_audience_lang
    align_note = bool(re.search(r"align|mismatch|match|setting", text))

    if both:
        status, sev = "PASS", "none"
        corr = "None"
    elif has_creative_lang or has_audience_lang:
        status, sev = "PARTIAL", "medium"
        corr = "Mention both creative language and audience language setting in creative_recommendations or rationale."
    else:
        status, sev = "FAIL", "high"
        corr = "For language requests, report creative language and audience language setting and whether they align."

    return [
        finding(
            cid,
            "Creative language versus audience language",
            "problem_statement: for a language comparison, check both ad copy language and audience language setting",
            f"creative_lang={has_creative_lang}; audience_lang={has_audience_lang}; align_note={align_note}; creative={creat!r}"[:500],
            status,
            sev,
            corr,
        )
    ]


def audit_completed_ab(cid: str, req: dict, row: dict, tr: dict) -> list[dict]:
    comps = parse_json_cell(row, "comparisons_json")
    if not isinstance(comps, list):
        return [
            finding(
                cid,
                "Completed A/B comparisons",
                "comparisons_json must parse",
                f"parse issue: {comps}",
                "FAIL",
                "high",
                "Fix comparisons_json serialization.",
            )
        ]
    analyzed = [c for c in comps if isinstance(c, dict) and c.get("status") == "analyzed"]
    asks = classify(req["question"])["ab_completed_q"] or bool(
        re.search(r"\b(completed comparison|finished test|boston comparison)\b", req["question"], re.I)
    )
    # Also audit when analyzed present even if question weaker
    if not analyzed:
        if asks:
            return [
                finding(
                    cid,
                    "Completed A/B comparisons",
                    "Request references a completed comparison/test",
                    "No status=analyzed comparison in comparisons_json",
                    "FAIL",
                    "high",
                    "Emit analyzed comparison with arms, varied, held_fixed, and both-arm metrics/finding.",
                )
            ]
        return []

    rows: list[dict] = []
    for ab in analyzed:
        arms = ab.get("arms") or []
        varied = ab.get("varied") or []
        held = ab.get("held_fixed") or []
        finding_txt = str(ab.get("finding") or "")
        has_both_metrics = bool(
            re.search(r"(primary|cost|cpa|outcome|order)", finding_txt, re.I)
            and re.search(r"(secondary|uninstall|return|rate|limit)", finding_txt, re.I)
        ) or (
            "arm_metrics" in ab
            or "primary" in ab
            or any(k for k in ab if "metric" in k.lower())
        )
        # Check for both-arm numbers
        numbers = re.findall(r"\$?\d+(?:\.\d+)?%?", finding_txt)
        isolation_ok = len(varied) >= 1 and len(held) >= 1
        overclaim = bool(
            re.search(r"\b(caused by|because of|due to)\b", finding_txt, re.I)
            and len(varied) > 1
            and not re.search(r"full ad|multiple|several", " ".join(map(str, varied)), re.I)
        )

        if isolation_ok and (has_both_metrics or len(numbers) >= 2) and len(arms) >= 2:
            status, sev, corr = "PASS", "none", "None"
        elif isolation_ok and len(arms) >= 2:
            status, sev, corr = (
                "PARTIAL",
                "medium",
                "Include both-arm primary and secondary metric results (and meets_limit) in finding or structured fields.",
            )
        else:
            status, sev, corr = (
                "FAIL",
                "high",
                "Populate arms, varied (changed vars), held_fixed, and both-arm metrics for analyzed comparisons.",
            )
        if overclaim:
            status, sev = "PARTIAL" if status == "PASS" else status, "medium" if sev == "none" else sev
            corr = "Avoid single-element credit when multiple variables differ; credit full ad unless isolated."

        rows.append(
            finding(
                cid,
                "Completed A/B comparisons: isolation + both-arm metrics",
                f"comparison_id={ab.get('comparison_id')}; output_json.md analyzed contract",
                f"arms={arms}; varied={varied}; held_fixed={held}; finding_len={len(finding_txt)}; both_metricsish={has_both_metrics}; nums={len(numbers)}",
                status,
                sev,
                corr,
            )
        )
    return rows


def audit_video(cid: str, req: dict, row: dict, tr: dict) -> list[dict]:
    creat = parse_json_cell(row, "creative_recommendations_json")
    evid = parse_json_cell(row, "evidence_refs_json")
    rat = row.get("rationale") or ""
    comps = parse_json_cell(row, "comparisons_json")
    text = blob_of(rat, creat, evid, comps)
    creative_obs = tr.get("creative") or tr.get("creative_observations") or tr.get("media") or {}

    audio_hits = AUDIO_CLAIM.findall(text)
    # Allow negative/disclaimer audio language
    unsupported_audio = False
    if audio_hits:
        if not re.search(r"\b(no audio|audio not|without audio|did not inspect audio|audio_inspected.: false)\b", text):
            # Positive-sounding claim
            if re.search(
                r"\b(audio (shows|features|includes)|voiceover|heard|soundtrack|music)\b",
                text,
                re.I,
            ):
                unsupported_audio = True

    has_ts = bool(TS_REF.search(text) or MS_REF.search(text) or re.search(r"\b\d{1,2}:\d{2}", text))
    asks_ts = bool(re.search(r"timestamp|opening|playback|segment|frame", req["question"], re.I))
    frame_obs = False
    if isinstance(creative_obs, dict):
        blob = json.dumps(creative_obs).lower()
        frame_obs = "frame" in blob or "opencv" in blob or "still" in blob or "timestamp" in blob
    elif isinstance(creative_obs, list):
        blob = json.dumps(creative_obs).lower()
        frame_obs = "frame" in blob or "opencv" in blob or "still" in blob

    # Check creative refs
    refs = []
    if isinstance(creat, list):
        for c in creat:
            if isinstance(c, dict) and c.get("reference"):
                refs.append(str(c.get("reference")))

    rows: list[dict] = []
    if unsupported_audio:
        rows.append(
            finding(
                cid,
                "Video details: no unsupported audio claims",
                "problem_statement / Phase 6D: FFmpeg audio not inspected; do not invent audio claims",
                f"Audio-like claims in output: {audio_hits}; snippet={text[:300]}",
                "FAIL",
                "high",
                "Remove unsupported audio claims; cite only inspected frames/segments.",
            )
        )
    else:
        rows.append(
            finding(
                cid,
                "Video details: no unsupported audio claims",
                "No positive unsupported audio claims expected",
                f"audio_token_hits={audio_hits}; treated_as_unsupported={unsupported_audio}",
                "PASS",
                "none",
                "None",
            )
        )

    if asks_ts:
        if has_ts or refs:
            status = "PASS"
            sev = "none"
            corr = "None"
            if asks_ts and not has_ts and refs and not TS_REF.search(" ".join(refs)):
                status, sev, corr = (
                    "PARTIAL",
                    "medium",
                    "Include explicit MM:SS (or ms) timestamp/window from video start in reference.",
                )
        else:
            status, sev, corr = (
                "FAIL",
                "high",
                "Cite timestamp or segment window bounds from the linked video start.",
            )
        rows.append(
            finding(
                cid,
                "Video details: timestamps / segment windows / frame observations",
                "Cite exact timestamp or segment window when video detail drives decision",
                f"has_ts={has_ts}; refs={refs[:3]}; frame_obs_in_trace={frame_obs}",
                status,
                sev,
                corr,
            )
        )
    return rows


def audit_proposed_test(cid: str, req: dict, row: dict, tr: dict) -> list[dict]:
    pricing = extract_test_pricing_from_question(req["question"])
    comps = parse_json_cell(row, "comparisons_json")
    if not isinstance(comps, list):
        comps = []
    proposed = [c for c in comps if isinstance(c, dict) and c.get("status") == "proposed"]
    unalloc = row.get("unallocated_budget_usd")
    asks_propose = classify(req["question"])["ab_propose_q"] or bool(pricing)
    if not asks_propose and not proposed:
        return []

    rows: list[dict] = []
    if asks_propose and not proposed and pricing:
        rows.append(
            finding(
                cid,
                "Proposed tests: present when pricing supplied",
                f"Question supplies test pricing/timing cues: {pricing}",
                "No status=proposed comparison found",
                "FAIL",
                "high",
                "Emit proposed comparison with decision_rule and cost/timing fields when request supplies them.",
            )
        )
        return rows

    for p in proposed:
        rule = str(p.get("decision_rule") or "")
        arms = p.get("arms") or []
        varied = p.get("varied") or []
        held = p.get("held_fixed") or []
        issues = []
        if not rule:
            issues.append("missing decision_rule")
        elif not (
            re.search(r"primary|cost|outcome|cpa|install|order", rule, re.I)
            and re.search(r"secondary|uninstall|return|limit|rate", rule, re.I)
        ):
            # softer: rule should cover primary+secondary
            if not re.search(r"limit|secondary|uninstall|return", rule, re.I):
                issues.append("decision_rule weak on secondary/limit")
        if len(arms) < 2:
            issues.append("need >=2 arms")
        if not varied:
            issues.append("missing varied")
        if not held:
            issues.append("missing held_fixed")

        if pricing.get("price_per_arm_usd") or pricing.get("setup_fee_usd"):
            if p.get("estimated_cost_usd") is None:
                issues.append("missing estimated_cost_usd")
            if p.get("available_for_test_usd") is None:
                issues.append("missing available_for_test_usd")
            if "fits_budget" not in p:
                issues.append("missing fits_budget")
            # Check available matches unallocated
            try:
                if p.get("available_for_test_usd") is not None and float(p["available_for_test_usd"]) != float(unalloc):
                    issues.append(
                        f"available_for_test_usd={p.get('available_for_test_usd')} != unallocated={unalloc}"
                    )
            except (TypeError, ValueError):
                issues.append("non-numeric available/unallocated")
            # estimated = 2*per_arm + fee
            try:
                per = float(pricing["price_per_arm_usd"]) if pricing.get("price_per_arm_usd") else 0.0
                fee = float(pricing["setup_fee_usd"]) if pricing.get("setup_fee_usd") else 0.0
                expect = 2 * per + fee
                if p.get("estimated_cost_usd") is not None and abs(float(p["estimated_cost_usd"]) - expect) > 0.01:
                    issues.append(f"estimated_cost_usd={p.get('estimated_cost_usd')} expected={expect}")
            except (TypeError, ValueError):
                pass

        if pricing.get("delivery_days") is not None or pricing.get("reporting_days") is not None or pricing.get("result_deadline"):
            # fits_deadline only when deadline given
            if pricing.get("result_deadline") and "fits_deadline" not in p:
                issues.append("missing fits_deadline for result deadline")
            timing_mentioned = bool(
                re.search(r"day|deadline|deliver|report|settle", json.dumps(p), re.I)
            )
            if not timing_mentioned:
                issues.append("timing/delivery+reporting not reflected in proposed object")

        if not issues:
            status, sev, corr = "PASS", "none", "None"
        elif any(
            x.startswith("missing estimated") or x.startswith("missing available") or "expected=" in x
            for x in issues
        ):
            status, sev, corr = (
                "FAIL",
                "high",
                "When request gives prices, set estimated_cost_usd (both arms + fees), available_for_test_usd from rollout remainder, fits_budget; keep unallocated from rollout only.",
            )
        else:
            status, sev, corr = (
                "PARTIAL",
                "medium",
                "Complete decision_rule (primary+secondary), arms/varied/held_fixed, and timing fields when supplied.",
            )

        rows.append(
            finding(
                cid,
                "Proposed tests: costs, fees, timing, remaining budget, decision rules",
                f"pricing_extract={pricing}; unallocated={unalloc}",
                f"proposed_keys={sorted(p.keys())}; issues={issues}; rule={rule[:160]!r}",
                status,
                sev,
                corr,
            )
        )

    # If propose asked without pricing and no proposed — soft for some questions
    if asks_propose and not proposed and not pricing:
        # only flag if question clearly wants a test design
        if re.search(r"\b(propose|test next|follow-up that|draft .{0,20}test|sketch .{0,20}test)\b", req["question"], re.I):
            rows.append(
                finding(
                    cid,
                    "Proposed tests: design present when requested",
                    "Question asks to propose/follow-up test",
                    "No proposed comparison object",
                    "PARTIAL",
                    "medium",
                    "Add proposed comparison with arms, varied, held_fixed, decision_rule.",
                )
            )
    return rows


def audit_multi_variant(cid: str, req: dict, row: dict, tr: dict) -> list[dict]:
    q = req["question"]
    named = set(re.findall(r"\bad_\d+\b", q, re.I))
    creat = parse_json_cell(row, "creative_recommendations_json")
    metrics = parse_json_cell(row, "decision_metrics_json")
    comps = parse_json_cell(row, "comparisons_json")
    rat = row.get("rationale") or ""
    covered = set(re.findall(r"\bad_\d+\b", blob_of(creat, metrics, comps, rat), re.I))
    if not named:
        # question says all/each variants — check campaign ads in trace
        ads = []
        for key in ("ads", "client_ads", "candidates", "creative"):
            if key in tr:
                ads.append(tr[key])
        # If multi-variant request without named IDs, look for creative coverage count
        creat_n = len(creat) if isinstance(creat, list) else 0
        metric_n = len(metrics) if isinstance(metrics, list) else 0
        if creat_n + metric_n >= 2:
            return [
                finding(
                    cid,
                    "Multi-variant creative comparisons: coverage",
                    "Request implies multiple variants",
                    f"named_in_q={named}; metrics={metric_n}; creative_recs={creat_n}",
                    "PASS",
                    "none",
                    "None",
                )
            ]
        return [
            finding(
                cid,
                "Multi-variant creative comparisons: coverage",
                "Request implies multiple variants",
                f"named_in_q={named}; weak coverage metrics={metric_n} creative={creat_n}",
                "PARTIAL",
                "low",
                "Ensure all relevant requested variants appear in metrics/creative/comparisons with evidence.",
            )
        ]

    missing = sorted(named - covered)
    if not missing:
        status, sev, corr = "PASS", "none", "None"
    elif len(missing) < len(named):
        status, sev, corr = (
            "PARTIAL",
            "medium",
            f"Cover missing variants in decision_metrics/creative/rationale: {missing}",
        )
    else:
        status, sev, corr = (
            "FAIL",
            "high",
            f"Address requested variants {sorted(named)} with evidence-backed comparison.",
        )
    return [
        finding(
            cid,
            "Multi-variant creative comparisons: coverage",
            f"Question names variants {sorted(named)}",
            f"covered_in_output={sorted(covered & named)}; missing={missing}",
            status,
            sev,
            corr,
        )
    ]


def audit_unallocated(cid: str, req: dict, row: dict, tr: dict) -> list[dict]:
    try:
        unalloc = float(row.get("unallocated_budget_usd") or 0)
    except ValueError:
        unalloc = 0.0
    try:
        budget = float(req.get("budget_usd") or 0)
    except ValueError:
        budget = 0.0
    if unalloc <= 0:
        return []
    rat = row.get("rationale") or ""
    evid = parse_json_cell(row, "evidence_refs_json")
    text = blob_of(rat, evid)
    explains_why = bool(
        re.search(
            r"(unallocated|unused|remaining|left|not (booked|allocated|funded)|hold|pending|"
            r"ineligible|cap|secondary|limit|evidence)",
            text,
            re.I,
        )
    )
    what_would_change = bool(
        re.search(
            r"(would change|additional evidence|if .{0,40}(confirm|settle|clear|eligible|report)|"
            r"pending .{0,30}(result|report)|more evidence)",
            text,
            re.I,
        )
    )
    asks = classify(req["question"])["unallocated_ask"] or unalloc == budget or unalloc > 0.25 * budget

    if explains_why and (what_would_change or not asks):
        status, sev, corr = "PASS", "none", "None"
    elif explains_why:
        status, sev, corr = (
            "PARTIAL",
            "medium" if asks else "low",
            "State what additional evidence would change the plan / unlock unallocated dollars.",
        )
    else:
        status, sev, corr = (
            "FAIL",
            "high" if asks or unalloc == budget else "medium",
            "Explain why budget is unallocated and what evidence would change the plan.",
        )
    return [
        finding(
            cid,
            "Unsupported/unallocated spending explanation",
            f"unallocated={unalloc} budget={budget}; request_flags_unalloc_ask={classify(req['question'])['unallocated_ask']}",
            f"explains_why={explains_why}; what_would_change={what_would_change}; rationale={rat[:220]!r}",
            status,
            sev,
            corr,
        )
    ]


def audit_completeness(cid: str, req: dict, row: dict, tr: dict) -> list[dict]:
    """Heuristic: extract imperative deliverables from question and check presence."""
    q = req["question"]
    checks: list[tuple[str, bool, str]] = []

    alloc = parse_json_cell(row, "allocations_json")
    creat = parse_json_cell(row, "creative_recommendations_json")
    comps = parse_json_cell(row, "comparisons_json")
    metrics = parse_json_cell(row, "decision_metrics_json")
    rat = row.get("rationale") or ""
    unalloc = row.get("unallocated_budget_usd")

    if re.search(r"\b(which|where|how much|allocate|fund|book|buy|divide|place)\b", q, re.I):
        has_plan = (isinstance(alloc, list) and len(alloc) > 0) or (
            float(unalloc or 0) > 0 and "unalloc" in rat.lower()
        ) or len(rat) > 40
        checks.append(("funding/placement plan", bool(has_plan), f"alloc_n={len(alloc) if isinstance(alloc,list) else 'err'} unalloc={unalloc}"))

    if re.search(r"\b(propose|test next|follow-up|experiment)\b", q, re.I):
        proposed = [c for c in (comps or []) if isinstance(c, dict) and c.get("status") == "proposed"]
        checks.append(("proposed test", bool(proposed), f"proposed_n={len(proposed)}"))

    if re.search(r"\b(completed comparison|finished test|boston comparison|recover the observed)\b", q, re.I):
        analyzed = [c for c in (comps or []) if isinstance(c, dict) and c.get("status") == "analyzed"]
        checks.append(("analyzed comparison", bool(analyzed), f"analyzed_n={len(analyzed)}"))

    if re.search(r"\b(timestamp|opening shot|opening scene|opening edit)\b", q, re.I):
        text = blob_of(creat, rat, comps)
        checks.append(("timestamp/opening cite", bool(TS_REF.search(text) or MS_REF.search(text)), "timestamp in creative/rationale"))

    if re.search(r"\b(peer|competitor)\b", q, re.I):
        text = blob_of(rat, creat, comps)
        checks.append(("peer addressed", "peer" in text or "competitor" in text, "peer mention"))

    if re.search(r"\b(language|translation|localized)\b", q, re.I):
        text = blob_of(rat, creat)
        checks.append(("language addressed", bool(re.search(r"language|locale|spanish|french|german|portuguese", text)), "language mention"))

    if re.search(r"\b(unused|unallocated|remaining)\b", q, re.I):
        checks.append(("unallocated discussed", "unalloc" in rat.lower() or "unused" in rat.lower() or "remaining" in rat.lower(), f"unalloc={unalloc}"))

    if not checks:
        return []

    failed = [c for c in checks if not c[1]]
    if not failed:
        status, sev, corr = "PASS", "none", "None"
    elif len(failed) <= max(1, len(checks) // 3):
        status, sev, corr = (
            "PARTIAL",
            "medium",
            "Answer missing deliverables: " + ", ".join(f[0] for f in failed),
        )
    else:
        status, sev, corr = (
            "FAIL",
            "high",
            "Answer missing deliverables: " + ", ".join(f[0] for f in failed),
        )

    return [
        finding(
            cid,
            "Client question completeness",
            f"Deliverable checks={[(c[0], c[1]) for c in checks]}",
            f"failed={[(f[0], f[2]) for f in failed]}; metrics_n={len(metrics) if isinstance(metrics,list) else 'err'}",
            status,
            sev,
            corr,
        )
    ]


def main() -> int:
    out = load_csv(OUT_PATH)
    reqs = load_csv(REQ_PATH)
    assert len(out) == 500 and len(reqs) == 500

    # Verify selected run hash note
    findings: list[dict] = []
    applicability = defaultdict(list)

    # Pricing-propose set
    price_cases = []
    for cid, req in reqs.items():
        pricing = extract_test_pricing_from_question(req["question"])
        if pricing:
            price_cases.append(cid)
            applicability["proposed_pricing"].append(cid)

    # Analyzed comparisons in output
    analyzed_cases = []
    for cid, row in out.items():
        comps = parse_json_cell(row, "comparisons_json")
        if isinstance(comps, list) and any(isinstance(c, dict) and c.get("status") == "analyzed" for c in comps):
            analyzed_cases.append(cid)
            applicability["completed_ab_output"].append(cid)

    for cid, req in reqs.items():
        flags = classify(req["question"])
        row = out[cid]
        tr = load_trace(cid)
        if not tr:
            findings.append(
                finding(
                    cid,
                    "Scored trace present",
                    "Phase 6D selected run requires matching scored traces",
                    "Missing trace JSON",
                    "FAIL",
                    "critical",
                    "Restore matching scored trace for case.",
                    layer="artifact",
                )
            )
            continue

        if flags["peer"]:
            applicability["peer"].append(cid)
            findings.extend(audit_peer(cid, req, row, tr))
        if flags["language"]:
            applicability["language"].append(cid)
            findings.extend(audit_language(cid, req, row, tr))
        if flags["video"]:
            applicability["video"].append(cid)
            findings.extend(audit_video(cid, req, row, tr))
        if flags["ab_completed_q"] or cid in analyzed_cases:
            # avoid double-auditing every analyzed; still audit all analyzed once
            pass
        if flags["multi_variant"] or len(set(re.findall(r"\bad_\d+\b", req["question"], re.I))) >= 2:
            applicability["multi_variant"].append(cid)
            findings.extend(audit_multi_variant(cid, req, row, tr))
        if cid in price_cases or flags["ab_propose_q"]:
            if cid in price_cases or re.search(
                r"\b(propose|test next|follow-up|draft .{0,20}test|sketch .{0,20}test)\b",
                req["question"],
                re.I,
            ):
                applicability["proposed_test"].append(cid)
                findings.extend(audit_proposed_test(cid, req, row, tr))
        # unallocated for all positive unalloc, emphasize asked ones
        try:
            u = float(row.get("unallocated_budget_usd") or 0)
        except ValueError:
            u = 0.0
        if u > 0 and (flags["unallocated_ask"] or u >= float(req.get("budget_usd") or 0) or u > 50):
            applicability["unallocated"].append(cid)
            findings.extend(audit_unallocated(cid, req, row, tr))
        # completeness for semantically rich questions
        if any(flags.values()) or cid in price_cases:
            applicability["completeness"].append(cid)
            findings.extend(audit_completeness(cid, req, row, tr))

    # Dedicated pass: all analyzed comparisons
    seen_ab = {(f["case_id"], f["requirement"]) for f in findings if "Completed A/B" in f["requirement"]}
    for cid in analyzed_cases:
        key = (cid, "Completed A/B comparisons: isolation + both-arm metrics")
        if key in seen_ab:
            continue
        findings.extend(audit_completed_ab(cid, reqs[cid], out[cid], load_trace(cid)))

    # Also ab_completed_q without analyzed already handled inside audit_completed_ab via asks
    for cid, req in reqs.items():
        if classify(req["question"])["ab_completed_q"] and cid not in analyzed_cases:
            findings.extend(audit_completed_ab(cid, req, out[cid], load_trace(cid)))

    # Deduplicate identical findings
    uniq = []
    seen = set()
    for f in findings:
        key = (f["case_id"], f["requirement"], f["status"], f["output_observation"][:120])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(f)
    findings = uniq

    # Summary
    by_status = defaultdict(int)
    by_sev = defaultdict(int)
    material = []
    for f in findings:
        by_status[f["status"]] += 1
        by_sev[f["severity"]] += 1
        if f["status"] in ("FAIL",) or (f["status"] == "PARTIAL" and f["severity"] in ("high", "critical")):
            material.append(f)

    summary = {
        "run": "phase6d_hybrid_live_run_v2",
        "output_csv": str(OUT_PATH),
        "trace_dir": str(TRACE_DIR),
        "n_cases": 500,
        "n_findings": len(findings),
        "by_status": dict(by_status),
        "by_severity": dict(by_sev),
        "applicability_counts": {k: len(set(v)) for k, v in applicability.items()},
        "material_count": len(material),
        "material_case_ids": sorted({f["case_id"] for f in material}),
    }

    payload = {"summary": summary, "findings": findings, "applicability": {k: sorted(set(v)) for k, v in applicability.items()}}
    FINDINGS_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Wrote {FINDINGS_PATH}")
    # Print material short list
    for f in material[:40]:
        print(f"MATERIAL {f['status']} {f['severity']} {f['case_id']} :: {f['requirement']} :: {f['recommended_correction'][:100]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

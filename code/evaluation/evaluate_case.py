"""Independent per-case evaluation: evidence, reasoning, decision."""

from __future__ import annotations

import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Mapping

from marketing.context import build_case_context
from marketing.cutoff import assess_delivery
from marketing.decision import decide_for_context
from marketing.evidence import EvidenceStore
from marketing.paths import DatasetPaths
from marketing.requests_loader import get_request_by_case_id
from marketing.validate import validate_allocation_record
from marketing.validate_claims import collect_known_ids_for_case, validate_output_record

from .verdicts import CaseEvaluation, Verdict, aggregate_overall, max_severity


def _dec(value: Any) -> Decimal | None:
    if value is None:
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


def _parse_json_field(record: Mapping[str, Any], name: str) -> list[dict[str, Any]]:
    raw = record.get(name)
    if raw is None:
        return []
    if isinstance(raw, list):
        return [x for x in raw if isinstance(x, dict)]
    if isinstance(raw, str):
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return [x for x in parsed if isinstance(x, dict)]
    return []


def _alloc_key(item: dict[str, Any]) -> tuple[str, str, Decimal]:
    ad = str(item.get("ad_variant_id") or item.get("ad_id") or "")
    scope = item.get("scope")
    if isinstance(scope, dict):
        sid = str(scope.get("scope_id") or "")
    else:
        sid = str(item.get("scope_id") or "")
    amount = _dec(item.get("allocation_usd")) or Decimal("0")
    return ad, sid, amount


def _metric_key(entry: dict[str, Any]) -> tuple[str, str]:
    ad = str(entry.get("ad_variant_id") or "")
    scope = entry.get("scope") or {}
    sid = str(scope.get("scope_id") if isinstance(scope, dict) else "")
    return ad, sid


def _load_trace(trace_dir: Path | None, case_id: str) -> dict[str, Any] | None:
    if trace_dir is None:
        return None
    path = Path(trace_dir) / f"{case_id}.json"
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def evaluate_case_record(
    record: Mapping[str, Any],
    *,
    paths: DatasetPaths | None = None,
    evidence: EvidenceStore | None = None,
    prefer_sample: bool = True,
    trace_dir: Path | None = None,
    gold_row: Mapping[str, str] | None = None,
) -> CaseEvaluation:
    """Independently evaluate one agent output record.

    Reconstructs facts from briefs/SQLite rather than trusting agent flags alone.
    """
    dataset = paths or DatasetPaths.from_repo_root()
    owns = evidence is None
    store = evidence or EvidenceStore.open(dataset)
    reasons: list[str] = []
    source_ids: list[str] = []
    trace_steps: list[str] = []
    metric_discrepancies: list[dict[str, Any]] = []
    constraint_violations: list[str] = []
    unverified_claims: list[str] = []
    improvements: list[str] = []
    severity = "none"
    hard_violation = False
    unverified_visual = False

    evidence_v = Verdict.PASS
    reasoning_v = Verdict.PASS
    decision_v = Verdict.PASS

    try:
        case_id = str(record.get("case_id") or "")
        request = get_request_by_case_id(case_id, prefer_sample=prefer_sample, paths=dataset)
        ctx = build_case_context(case_id, paths=dataset, evidence=store, prefer_sample=prefer_sample)
        independent = decide_for_context(ctx, store)
        trace_steps.append("reconstructed_case_context")
        trace_steps.append("independent_decide_for_context")

        allocations = _parse_json_field(record, "allocations_json")
        metrics = _parse_json_field(record, "decision_metrics_json")
        creatives = _parse_json_field(record, "creative_recommendations_json")
        comparisons = _parse_json_field(record, "comparisons_json")
        refs = _parse_json_field(record, "evidence_refs_json")
        rationale = str(record.get("rationale") or "")

        # --- Evidence dimension ---
        if ctx.brief is None:
            evidence_v = Verdict.FAIL
            reasons.append("Campaign brief missing for campaign_id")
            severity = max_severity(severity, "high")
        else:
            trace_steps.append("brief_loaded")

        expected_scopes = {str(s.get("scope_id")) for s in ctx.scopes}
        for alloc in allocations:
            _, sid, _ = _alloc_key(alloc)
            if sid and sid not in expected_scopes:
                evidence_v = Verdict.FAIL
                hard_violation = True
                reasons.append(f"Allocation scope {sid} not in case scopes")
                constraint_violations.append(f"unknown_scope:{sid}")
                severity = max_severity(severity, "critical")

        # Future evidence leakage: refs or rationale claiming dates after as_of for dated IDs
        as_of = request.as_of
        for ref in refs:
            sid = str(ref.get("source_id") or "")
            source_ids.append(sid)
            detail = str(ref.get("detail") or "")
            # Delivery availability check when ID looks like a delivery.
            row = store.get_delivery(sid) if sid else None
            if row is not None:
                assessment = assess_delivery(row.get("delivery_date"), as_of)
                if assessment.status == "future":
                    evidence_v = Verdict.FAIL
                    hard_violation = True
                    reasons.append(f"Evidence ref uses future delivery {sid} after as_of {as_of}")
                    severity = max_severity(severity, "critical")

        known = collect_known_ids_for_case(
            store,
            request=request,
            delivery_ids=sorted(
                {
                    str(d.get("delivery_id"))
                    for s in ctx.scopes
                    for d in store.get_deliveries_by_scope(str(s.get("scope_id")), as_of=as_of)
                }
            ),
            ad_ids=[a["ad_id"] for a in ctx.campaign_ads + ctx.peer_ads],
            scope_ids=list(expected_scopes),
        )
        for ref in refs:
            sid = str(ref.get("source_id") or "")
            if sid and known and sid not in known:
                # Soft: may be comparison ids; check ab tests
                ab = store.get_ab_test_rows(comparison_id=sid) if hasattr(store, "get_ab_test_rows") else []
                if not ab and not sid.startswith("ab-test_"):
                    evidence_v = Verdict.PARTIAL if evidence_v != Verdict.FAIL else evidence_v
                    reasons.append(f"Unverified/unknown evidence source_id: {sid}")
                    severity = max_severity(severity, "medium")

        # Distinguish retrieved vs used: agent should cite funded/rejected evidence
        if independent.evidence_refs and not refs:
            evidence_v = Verdict.PARTIAL if evidence_v == Verdict.PASS else evidence_v
            reasons.append("Independent reconstruction produced evidence refs but agent output has none")
            improvements.append("Populate evidence_refs_json with source IDs actually used")

        # --- Decision dimension (feasibility / budget / eligibility) ---
        validation = validate_allocation_record(
            {
                "case_id": case_id,
                "allocations_json": allocations,
                "unallocated_budget_usd": record.get("unallocated_budget_usd"),
                "decision_metrics_json": metrics,
                "creative_recommendations_json": creatives,
                "comparisons_json": comparisons,
                "evidence_refs_json": refs,
                "rationale": rationale,
            },
            request=request,
            evidence=store,
        )
        if not validation.ok:
            decision_v = Verdict.FAIL
            hard_violation = True
            for err in validation.errors:
                constraint_violations.append(err)
                reasons.append(f"Decision validation: {err}")
            severity = max_severity(severity, "critical")

        claims = validate_output_record(
            {
                "case_id": case_id,
                "allocations_json": allocations,
                "unallocated_budget_usd": record.get("unallocated_budget_usd"),
                "decision_metrics_json": metrics,
                "creative_recommendations_json": creatives,
                "comparisons_json": comparisons,
                "evidence_refs_json": refs,
                "rationale": rationale,
            },
            request=request,
            evidence=store,
            paths=dataset,
            known_ids=known,
        )
        if not claims.ok:
            for err in claims.errors:
                if "source_id" in err.lower():
                    evidence_v = Verdict.FAIL if "invent" in err.lower() or "unknown" in err.lower() else evidence_v
                reasons.append(f"Claim validation: {err}")
                if decision_v != Verdict.FAIL:
                    decision_v = Verdict.PARTIAL
                severity = max_severity(severity, "high")

        # Peer exclusion / campaign ownership already in validate_allocation_record.
        # Compare agent allocation to independent reconstruction (not requiring gold).
        indep_set = {(a.ad_id, a.scope_id, Decimal(str(a.allocation_usd))) for a in independent.allocations}
        agent_set = {_alloc_key(a) for a in allocations}
        if agent_set != indep_set:
            # Feasible alternative is PARTIAL, not automatic FAIL.
            if validation.ok:
                decision_v = Verdict.PARTIAL if decision_v == Verdict.PASS else decision_v
                reasons.append(
                    "Allocation differs from independent deterministic reconstruction "
                    "(feasibility alone is not proof of optimality)"
                )
                improvements.append("Review objective scoring vs independent optimize_budget result")
                severity = max_severity(severity, "medium")
            else:
                decision_v = Verdict.FAIL
                hard_violation = True

        unalloc = _dec(record.get("unallocated_budget_usd"))
        if unalloc is not None and validation.ok:
            total = sum((_alloc_key(a)[2] for a in allocations), Decimal("0")) + unalloc
            if total != _dec(request.budget_usd):
                decision_v = Verdict.FAIL
                hard_violation = True
                constraint_violations.append("budget_identity_broken")
                severity = max_severity(severity, "critical")

        # --- Reasoning dimension ---
        indep_metrics = {
            _metric_key(m): m for m in (independent.decision_metrics or []) if isinstance(m, dict)
        }
        agent_metrics = {_metric_key(m): m for m in metrics}
        # Required metrics: every funded agent placement must have a metric row;
        # also flag when independent funded placements are missing from agent metrics.
        funded_agent_keys = {(a, s) for a, s, _ in agent_set}
        funded_indep_keys = {(a.ad_id, a.scope_id) for a in independent.allocations}
        required_metric_keys = funded_agent_keys | funded_indep_keys
        for key in sorted(required_metric_keys):
            indep_m = indep_metrics.get(key)
            if key not in agent_metrics:
                metric_discrepancies.append(
                    {
                        "type": "missing_metric",
                        "ad_scope": f"{key[0]}@{key[1]}",
                        "independent": {
                            "primary": ((indep_m or {}).get("primary") or {}).get("value"),
                            "secondary": ((indep_m or {}).get("secondary") or {}).get("value"),
                        },
                    }
                )
                reasoning_v = Verdict.PARTIAL if reasoning_v == Verdict.PASS else reasoning_v
                reasons.append(f"Missing decision metric for {key[0]}@{key[1]}")
                severity = max_severity(severity, "medium")
            elif indep_m is not None:
                a_m = agent_metrics[key]
                for side in ("primary", "secondary"):
                    iv = (indep_m.get(side) or {}).get("value")
                    av = (a_m.get(side) or {}).get("value")
                    ist = (indep_m.get(side) or {}).get("status")
                    ast = (a_m.get(side) or {}).get("status")
                    if ist != ast:
                        metric_discrepancies.append(
                            {
                                "type": "status_mismatch",
                                "side": side,
                                "ad_scope": f"{key[0]}@{key[1]}",
                                "independent": ist,
                                "agent": ast,
                            }
                        )
                        reasoning_v = Verdict.PARTIAL if reasoning_v != Verdict.FAIL else reasoning_v
                        severity = max_severity(severity, "medium")
                    elif iv is not None and av is not None and _dec(iv) != _dec(av):
                        metric_discrepancies.append(
                            {
                                "type": "value_mismatch",
                                "side": side,
                                "ad_scope": f"{key[0]}@{key[1]}",
                                "independent": iv,
                                "agent": av,
                            }
                        )
                        reasoning_v = Verdict.FAIL
                        reasons.append(f"Metric value mismatch on {side} for {key[0]}@{key[1]}")
                        severity = max_severity(severity, "high")

        # Zero-denominator / pending handling: agent should not invent numeric secondary when unavailable
        for m in metrics:
            sec = m.get("secondary") or {}
            if sec.get("status") in {"unavailable", "pending"} and sec.get("value") not in (None,):
                # pending/unavailable should use null value
                reasoning_v = Verdict.FAIL
                reasons.append("Secondary value present while status is pending/unavailable")
                severity = max_severity(severity, "high")

        # Comparisons: analyzed IDs must exist; proposed must have null comparison_id
        for cmp in comparisons:
            status = cmp.get("status")
            if status == "analyzed":
                cid = cmp.get("comparison_id")
                if not cid:
                    reasoning_v = Verdict.FAIL
                    reasons.append("Analyzed comparison missing comparison_id")
                else:
                    specific = store.get_ab_test_rows(comparison_id=str(cid), as_of=as_of, include_future=True)
                    # Still fail if comparison_id does not exist at all in the DB.
                    any_rows = store.get_ab_test_rows(comparison_id=str(cid), include_future=True)
                    if not any_rows:
                        reasoning_v = Verdict.FAIL
                        hard_violation = True
                        reasons.append(f"Fabricated or unknown comparison_id {cid}")
                        severity = max_severity(severity, "critical")
                    elif not specific:
                        reasoning_v = Verdict.FAIL
                        hard_violation = True
                        reasons.append(f"Comparison {cid} not available by as_of {as_of}")
                        severity = max_severity(severity, "critical")
            elif status == "proposed":
                if cmp.get("comparison_id") is not None:
                    reasoning_v = Verdict.PARTIAL if reasoning_v != Verdict.FAIL else reasoning_v
                    reasons.append("Proposed comparison must use null comparison_id")
                # Feasibility fields only when explicit per-arm / setup pricing is present.
                from marketing.propose import extract_test_pricing_from_question

                pricing = extract_test_pricing_from_question(request.question or "")
                if pricing.get("price_per_arm_usd") or pricing.get("setup_fee_usd"):
                    if "fits_budget" not in cmp and "estimated_cost_usd" not in cmp:
                        reasoning_v = Verdict.PARTIAL if reasoning_v != Verdict.FAIL else reasoning_v
                        reasons.append("Request supplies test pricing but proposed comparison lacks cost fields")
                        improvements.append("Include estimated_cost_usd / fits_budget when request supplies prices")

        # Creative: non-empty is not proof of accuracy
        if creatives:
            for rec in creatives:
                proposed = str(rec.get("proposed_change") or "")
                element = str(rec.get("element") or "")
                ref = rec.get("reference")
                # Visual semantic claims without inspection evidence → UNVERIFIED
                visualish = bool(
                    re.search(r"image|video|scene|opening|frame|shows|depict", f"{element} {proposed}", re.I)
                )
                if visualish and not ref:
                    unverified_visual = True
                    unverified_claims.append(
                        f"Visual/creative claim without concrete reference on {rec.get('ad_variant_id')}"
                    )
                    if reasoning_v == Verdict.PASS:
                        reasoning_v = Verdict.UNVERIFIED
                    severity = max_severity(severity, "medium")

        # Rationale numerical claims: spot-check budget and unallocated mentions
        if unalloc is not None:
            money_mentions = re.findall(r"\$([0-9]+(?:\.[0-9]+)?)", rationale)
            # Soft check only
            if money_mentions and str(int(unalloc) if unalloc == unalloc.to_integral_value() else unalloc) not in "".join(
                money_mentions
            ):
                # Don't fail solely on this; note if budget figure wrong
                pass

        # Optional gold comparison for sample evaluation only
        if gold_row is not None:
            gold_alloc = {_alloc_key(a) for a in json.loads(gold_row["allocations_json"])}
            if agent_set != gold_alloc:
                reasons.append("Differs from sample gold allocations (evaluation-only signal)")
                if decision_v == Verdict.PASS:
                    decision_v = Verdict.PARTIAL
                severity = max_severity(severity, "medium")

        trace = _load_trace(trace_dir, case_id)
        if trace:
            trace_steps.extend(
                [t.get("name") for t in (trace.get("tool_calls") or []) if isinstance(t, dict)][:20]
            )
            if trace.get("errors"):
                reasons.append(f"Runtime trace recorded errors: {trace.get('errors')[:2]}")

        overall = aggregate_overall(
            evidence_v,
            reasoning_v,
            decision_v,
            hard_violation=hard_violation,
            unverified_required_visual=unverified_visual,
        )
        # Enforce: hard violation never PASS
        if hard_violation and overall == Verdict.PASS:
            overall = Verdict.FAIL

        return CaseEvaluation(
            case_id=case_id,
            evidence_verdict=evidence_v,
            reasoning_verdict=reasoning_v,
            decision_verdict=decision_v,
            overall_verdict=overall,
            severity=severity,
            reasons=reasons,
            source_ids=sorted(set(source_ids))[:50],
            trace_steps=trace_steps,
            metric_discrepancies=metric_discrepancies,
            constraint_violations=constraint_violations,
            unverified_claims=unverified_claims,
            suggested_improvements=improvements,
            hard_violation=hard_violation,
            meta={
                "independent_allocations": len(independent.allocations),
                "agent_allocations": len(allocations),
                "as_of": as_of,
            },
        )
    finally:
        if owns:
            store.close()

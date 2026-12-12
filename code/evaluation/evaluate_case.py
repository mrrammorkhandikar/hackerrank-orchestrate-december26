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

from .independent_checks import (
    INDEPENDENT_CHECK_LIMITATIONS,
    verify_agent_metrics_against_db,
    verify_analyzed_comparison_arms,
    verify_budget_reconciliation,
    verify_proposed_test_feasibility,
    verify_scope_ad_eligibility,
)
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
    ad = str(item.get("ad_variant_id") or item.get("ad_id") or "").strip()
    scope = item.get("scope")
    if isinstance(scope, dict):
        sid = str(scope.get("scope_id") or "").strip()
    else:
        sid = str(item.get("scope_id") or "").strip()
    amount = _dec(item.get("allocation_usd")) or Decimal("0")
    return ad, sid, amount


def _metric_key(entry: dict[str, Any]) -> tuple[str, str]:
    ad = str(entry.get("ad_variant_id") or entry.get("ad_id") or "").strip()
    scope = entry.get("scope")
    if isinstance(scope, dict):
        sid = str(scope.get("scope_id") or "").strip()
    else:
        sid = str(entry.get("scope_id") or "").strip()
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
    funded_agent_keys: set[tuple[str, str]] = set()

    try:
        case_id = str(record.get("case_id") or "")
        request = get_request_by_case_id(case_id, prefer_sample=prefer_sample, paths=dataset)
        ctx = build_case_context(case_id, paths=dataset, evidence=store, prefer_sample=prefer_sample)
        # Non-authoritative cross-check only. Hard verdicts prefer independent_checks + validators.
        independent = decide_for_context(ctx, store)
        trace_steps.append("reconstructed_case_context")
        trace_steps.append("independent_db_metric_checks")
        trace_steps.append("crosscheck_decide_for_context")

        allocations = _parse_json_field(record, "allocations_json")
        metrics = _parse_json_field(record, "decision_metrics_json")
        creatives = _parse_json_field(record, "creative_recommendations_json")
        comparisons = _parse_json_field(record, "comparisons_json")
        refs = _parse_json_field(record, "evidence_refs_json")
        rationale = str(record.get("rationale") or "")

        # --- Independent DB checks (do not rely on decide_for_context for pass/fail) ---
        budget_check = verify_budget_reconciliation(
            request=request,
            allocations=allocations,
            unallocated_budget_usd=record.get("unallocated_budget_usd"),
        )
        eligibility_check = verify_scope_ad_eligibility(
            store, request=request, allocations=allocations
        )
        for err in budget_check.hard_errors + eligibility_check.hard_errors:
            decision_v = Verdict.FAIL
            hard_violation = True
            constraint_violations.append(err)
            reasons.append(f"Independent check: {err}")
            severity = max_severity(severity, "critical")
        for err in budget_check.soft_errors + eligibility_check.soft_errors:
            reasons.append(f"Independent note: {err}")
            if decision_v == Verdict.PASS:
                decision_v = Verdict.PARTIAL
            severity = max_severity(severity, "medium")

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

        # Cross-check vs decide_for_context is informational only (not authoritative).
        indep_set = {(a.ad_id, a.scope_id, Decimal(str(a.allocation_usd))) for a in independent.allocations}
        agent_set = {_alloc_key(a) for a in allocations}
        if agent_set != indep_set and validation.ok:
            decision_v = Verdict.PARTIAL if decision_v == Verdict.PASS else decision_v
            reasons.append(
                "Allocation differs from deterministic decision-engine cross-check "
                "(informational; feasibility verified independently)"
            )
            improvements.append("Review objective scoring vs optimize_budget cross-check")
            severity = max_severity(severity, "medium")

        unalloc = _dec(record.get("unallocated_budget_usd"))

        # --- Reasoning dimension: DB-recomputed metrics (authoritative for values) ---
        funded_agent_keys = {(a, s) for a, s, amt in agent_set if amt > 0}
        # Reject empty scope-keys before independent checks so we never emit hollow "@" notes.
        valid_funded_keys: set[tuple[str, str]] = set()
        for ad_id, scope_id in sorted(funded_agent_keys):
            if not ad_id or not scope_id:
                metric_discrepancies.append(
                    {"type": "malformed_funded_key", "ad_scope": f"{ad_id}@{scope_id}"}
                )
                reasoning_v = Verdict.FAIL
                hard_violation = True
                reasons.append(
                    f"Malformed funded allocation key (empty ad_id or scope_id): {ad_id!r}@{scope_id!r}"
                )
                severity = max_severity(severity, "critical")
                continue
            valid_funded_keys.add((ad_id, scope_id))

        metric_check = verify_agent_metrics_against_db(
            store,
            request=request,
            agent_metrics=metrics,
            funded_keys=valid_funded_keys,
        )
        for err in metric_check.hard_errors:
            reasoning_v = Verdict.FAIL
            reasons.append(f"Independent metric check: {err}")
            metric_discrepancies.append({"type": "independent_hard", "detail": err})
            if "secondary limit" in err.lower() or "fails independent secondary" in err.lower():
                decision_v = Verdict.FAIL
                hard_violation = True
                constraint_violations.append(err)
            severity = max_severity(severity, "high")
        for err in metric_check.soft_errors:
            reasons.append(f"Independent metric note: {err}")
            reasoning_v = Verdict.PARTIAL if reasoning_v == Verdict.PASS else reasoning_v
            severity = max_severity(severity, "medium")

        # Every well-formed funded placement must have a metric row.
        agent_metrics = {_metric_key(m): m for m in metrics}
        for ad_id, scope_id in sorted(valid_funded_keys):
            if (ad_id, scope_id) not in agent_metrics:
                metric_discrepancies.append(
                    {"type": "missing_metric", "ad_scope": f"{ad_id}@{scope_id}"}
                )
                reasoning_v = Verdict.FAIL
                reasons.append(f"Missing required decision metric for {ad_id}@{scope_id}")
                severity = max_severity(severity, "high")

        # Zero-denominator / pending handling: agent should not invent numeric secondary when unavailable
        for m in metrics:
            sec = m.get("secondary") or {}
            if sec.get("status") in {"unavailable", "pending"} and sec.get("value") not in (None,):
                reasoning_v = Verdict.FAIL
                reasons.append("Secondary value present while status is pending/unavailable")
                severity = max_severity(severity, "high")

        # Comparisons: independent arm reconstruction + structural checks
        ab_check = verify_analyzed_comparison_arms(
            store, request=request, comparisons=comparisons
        )
        for err in ab_check.hard_errors:
            reasoning_v = Verdict.FAIL
            hard_violation = True
            reasons.append(f"Independent A/B check: {err}")
            severity = max_severity(severity, "critical")
        for err in ab_check.soft_errors:
            reasons.append(f"Independent A/B note: {err}")
            reasoning_v = Verdict.PARTIAL if reasoning_v == Verdict.PASS else reasoning_v
            severity = max_severity(severity, "medium")

        pricing_check = verify_proposed_test_feasibility(
            request=request,
            comparisons=comparisons,
            unallocated_budget_usd=record.get("unallocated_budget_usd"),
        )
        for err in pricing_check.hard_errors:
            reasoning_v = Verdict.FAIL
            reasons.append(f"Independent pricing check: {err}")
            severity = max_severity(severity, "high")
        for err in pricing_check.soft_errors:
            reasons.append(f"Independent pricing note: {err}")
            reasoning_v = Verdict.PARTIAL if reasoning_v == Verdict.PASS else reasoning_v
            improvements.append(err)
            severity = max_severity(severity, "medium")

        for cmp in comparisons:
            status = cmp.get("status")
            if status == "proposed" and cmp.get("comparison_id") is not None:
                reasoning_v = Verdict.PARTIAL if reasoning_v != Verdict.FAIL else reasoning_v
                reasons.append("Proposed comparison must use null comparison_id")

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
                "independent_check_limitations": list(INDEPENDENT_CHECK_LIMITATIONS),
                "db_metric_keys_checked": sorted(
                    f"{a}@{s}" for a, s in funded_agent_keys
                ),
            },
        )
    finally:
        if owns:
            store.close()

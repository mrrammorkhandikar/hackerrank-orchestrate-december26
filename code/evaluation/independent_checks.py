"""Independent metric and constraint checks that do not call decide_for_context.

These helpers recompute historical spend, outcomes, secondary rates, CPA, net
contribution, A/B arm metrics, and test pricing feasibility from read-only
EvidenceStore queries plus marketing.metrics / comparisons primitives.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping, Sequence

from marketing.aggregate import _latest_confirmed_or_pending, _pool_compatible, _to_decimal
from marketing.comparisons import _reconstruct_arm
from marketing.cutoff import assess_delivery, date_gt
from marketing.evidence import EvidenceStore
from marketing.metric_resolve import resolve_secondary_metric
from marketing.metrics import (
    check_secondary_limit,
    confirmed_qualifying_outcomes,
    cost_per_qualifying_outcome,
    net_contribution,
    secondary_rate,
)
from marketing.models import MarketingRequest
from marketing.propose import extract_test_pricing_from_question


def _dec(value: Any) -> Decimal | None:
    if value is None:
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


@dataclass
class IndependentCheckResult:
    ok: bool = True
    hard_errors: list[str] = field(default_factory=list)
    soft_errors: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    computed: dict[str, Any] = field(default_factory=dict)

    def hard(self, message: str) -> None:
        self.ok = False
        self.hard_errors.append(message)

    def soft(self, message: str) -> None:
        self.soft_errors.append(message)


def deliveries_for_ad_scope(
    store: EvidenceStore,
    *,
    scope_id: str,
    ad_id: str,
    as_of: str,
) -> list[dict[str, Any]]:
    rows = store.get_deliveries_by_scope(scope_id, as_of=as_of)
    return [r for r in rows if str(r.get("ad_id")) == ad_id]


def historical_spend_usd(
    store: EvidenceStore,
    *,
    scope_id: str,
    ad_id: str,
    as_of: str,
) -> Decimal:
    total = Decimal("0")
    for row in deliveries_for_ad_scope(store, scope_id=scope_id, ad_id=ad_id, as_of=as_of):
        assessment = assess_delivery(row.get("delivery_date"), as_of)
        if assessment.status == "future":
            continue
        spend = _to_decimal(row.get("spend_usd"))
        if spend is not None:
            total += spend
    return total


def recompute_placement_metrics(
    store: EvidenceStore,
    *,
    request: MarketingRequest,
    ad_id: str,
    scope_id: str,
) -> dict[str, Any]:
    """Recompute primary/secondary for one ad×scope from DB rows (no decision engine)."""
    as_of = request.as_of
    deliveries = deliveries_for_ad_scope(store, scope_id=scope_id, ad_id=ad_id, as_of=as_of)
    delivery_ids = [str(d.get("delivery_id")) for d in deliveries if d.get("delivery_id")]
    spend = historical_spend_usd(store, scope_id=scope_id, ad_id=ad_id, as_of=as_of)

    outcomes = store.get_outcome_reports_for_deliveries(
        delivery_ids,
        as_of=as_of,
        event=request.success_event,
        include_pending=True,
        include_future=False,
    )
    outcomes = _latest_confirmed_or_pending(outcomes)
    if not _pool_compatible(outcomes):
        outcomes = [r for r in outcomes if r.get("available_for_decision")][:1]
    outcome_metric = confirmed_qualifying_outcomes(outcomes, success_event=request.success_event)

    all_secs = store.get_secondary_reports_for_deliveries(
        delivery_ids,
        as_of=as_of,
        include_pending=True,
        include_future=False,
    )
    available_names = sorted({str(r["metric"]) for r in all_secs if r.get("metric")})
    resolution = resolve_secondary_metric(request.secondary_metric, available_names)
    secondary_rows: list[dict[str, Any]] = []
    if resolution.resolved_metric:
        secondary_rows = [r for r in all_secs if r.get("metric") == resolution.resolved_metric]
        secondary_rows = _latest_confirmed_or_pending(secondary_rows)
        if not _pool_compatible(secondary_rows):
            confirmed_only = [r for r in secondary_rows if r.get("available_for_decision")]
            secondary_rows = confirmed_only if _pool_compatible(confirmed_only) else secondary_rows[:1]

    sec_value: Decimal | None = None
    sec_status = "unavailable"
    sec_num: Decimal | None = None
    sec_den: Decimal | None = None
    meets: bool | None = None
    if secondary_rows:
        pending_only = any(
            r.get("cutoff_status") == "pending" or r.get("available_for_decision") is False
            for r in secondary_rows
        ) and not any(r.get("available_for_decision") for r in secondary_rows)
        if pending_only:
            pending = secondary_rows[0]
            sec_num = _to_decimal(pending.get("numerator"))
            sec_den = _to_decimal(pending.get("denominator"))
            sec_metric = secondary_rate(
                sec_num, sec_den, name=request.secondary_metric, status="pending"
            )
            sec_status = "pending"
            sec_value = None
        else:
            confirmed_secs = [r for r in secondary_rows if r.get("available_for_decision")]
            nums = [_to_decimal(r.get("numerator")) for r in confirmed_secs]
            dens = [_to_decimal(r.get("denominator")) for r in confirmed_secs]
            if nums and dens and all(v is not None for v in nums) and all(v is not None for v in dens):
                sec_num = sum((v for v in nums if v is not None), Decimal("0"))
                sec_den = sum((v for v in dens if v is not None), Decimal("0"))
                sec_metric = secondary_rate(
                    sec_num, sec_den, name=request.secondary_metric, status="confirmed"
                )
                sec_status = sec_metric.status
                sec_value = sec_metric.value
                meets = check_secondary_limit(
                    sec_value,
                    request.secondary_operator,
                    request.secondary_limit_pct,
                    status=sec_status,
                )

    if request.objective == "cost_per_outcome":
        cpa = cost_per_qualifying_outcome(
            spend,
            outcome_metric.value if outcome_metric.status == "confirmed" else None,
            status_if_inputs_confirmed="confirmed"
            if outcome_metric.status == "confirmed"
            else outcome_metric.status,
        )
        primary = {
            "name": "cost_per_outcome",
            "value": float(cpa.value) if cpa.value is not None else None,
            "status": cpa.status,
        }
    elif request.objective == "net_value":
        net = net_contribution(
            qualifying_outcomes=outcome_metric.value if outcome_metric.status == "confirmed" else None,
            outcome_value_usd=request.outcome_value_usd,
            spend_usd=spend,
            incentive_cost_usd=request.incentive_cost_usd,
        )
        primary = {
            "name": "net_contribution",
            "value": float(net.value) if net.value is not None else None,
            "status": net.status,
        }
    else:
        primary = {
            "name": "confirmed_outcomes",
            "value": float(outcome_metric.value) if outcome_metric.value is not None else None,
            "status": outcome_metric.status,
        }

    publication_dates = []
    settlement_dates = []
    for row in outcomes + secondary_rows:
        if row.get("reported_on"):
            publication_dates.append(str(row.get("reported_on")))
        if row.get("settles_on"):
            settlement_dates.append(str(row.get("settles_on")))

    return {
        "ad_id": ad_id,
        "scope_id": scope_id,
        "historical_spend_usd": float(spend),
        "delivery_ids": delivery_ids,
        "qualifying_outcomes": float(outcome_metric.value) if outcome_metric.value is not None else None,
        "qualifying_status": outcome_metric.status,
        "primary": primary,
        "secondary": {
            "name": request.secondary_metric,
            "value": float(sec_value) if sec_value is not None else None,
            "status": sec_status,
            "numerator": float(sec_num) if sec_num is not None else None,
            "denominator": float(sec_den) if sec_den is not None else None,
            "meets_limit": meets,
        },
        "publication_dates": sorted(set(publication_dates)),
        "settlement_dates": sorted(set(settlement_dates)),
        "outcome_value_usd": float(request.outcome_value_usd)
        if request.outcome_value_usd is not None
        else None,
    }


def verify_agent_metrics_against_db(
    store: EvidenceStore,
    *,
    request: MarketingRequest,
    agent_metrics: Sequence[Mapping[str, Any]],
    funded_keys: set[tuple[str, str]],
) -> IndependentCheckResult:
    """Compare agent decision_metrics_json values to independently recomputed DB metrics."""
    result = IndependentCheckResult()
    by_key: dict[tuple[str, str], Mapping[str, Any]] = {}
    for entry in agent_metrics:
        ad = str(entry.get("ad_variant_id") or entry.get("ad_id") or "").strip()
        scope = entry.get("scope")
        if isinstance(scope, dict):
            sid = str(scope.get("scope_id") or "").strip()
        else:
            sid = str(entry.get("scope_id") or "").strip()
        if ad and sid:
            by_key[(ad, sid)] = entry

    for ad_id, scope_id in sorted(funded_keys):
        if not ad_id or not scope_id:
            result.hard(
                f"Independent check: refusing empty funded key ad_id={ad_id!r} scope_id={scope_id!r}"
            )
            continue
        recomputed = recompute_placement_metrics(
            store, request=request, ad_id=ad_id, scope_id=scope_id
        )
        result.computed[f"{ad_id}@{scope_id}"] = recomputed
        agent = by_key.get((ad_id, scope_id))
        if agent is None:
            result.hard(f"Independent check: missing agent metric row for {ad_id}@{scope_id}")
            continue

        a_pri = agent.get("primary") or {}
        r_pri = recomputed["primary"]
        # For cost_per_outcome and confirmed outcomes, values should match when both confirmed.
        if request.objective != "net_value":
            if a_pri.get("status") != r_pri.get("status"):
                # Status mismatch may be acceptable when decision engine uses brief economics
                # or partial windows differently; treat as soft unless values disagree.
                result.soft(
                    f"Primary status mismatch {ad_id}@{scope_id}: "
                    f"agent={a_pri.get('status')} independent={r_pri.get('status')}"
                )
            av = _dec(a_pri.get("value"))
            rv = _dec(r_pri.get("value"))
            if av is not None and rv is not None and av != rv:
                result.hard(
                    f"Independent primary value mismatch {ad_id}@{scope_id}: "
                    f"agent={av} independent={rv}"
                )

        a_sec = agent.get("secondary") or {}
        r_sec = recomputed["secondary"]
        if a_sec.get("status") in {"pending", "unavailable"} and a_sec.get("value") is not None:
            result.hard(
                f"Secondary value present while status {a_sec.get('status')} for {ad_id}@{scope_id}"
            )
        asv = _dec(a_sec.get("value"))
        rsv = _dec(r_sec.get("value"))
        if (
            a_sec.get("status") == "confirmed"
            and r_sec.get("status") == "confirmed"
            and asv is not None
            and rsv is not None
            and asv != rsv
        ):
            result.hard(
                f"Independent secondary value mismatch {ad_id}@{scope_id}: "
                f"agent={asv} independent={rsv}"
            )

        # Secondary limit: if independently confirmed fail, agent must not fund.
        if r_sec.get("meets_limit") is False:
            result.notes.append(
                f"Independent secondary limit failed for funded {ad_id}@{scope_id}"
            )
            # Funding a confirmed-failed secondary is a hard decision defect.
            result.hard(
                f"Funded placement fails independent secondary limit: {ad_id}@{scope_id}"
            )

        # Confirmed evidence must not rely on publication dates after as_of.
        for d in recomputed.get("publication_dates") or []:
            if date_gt(d, request.as_of):
                result.hard(f"Publication date {d} after as_of {request.as_of}")

    return result


def verify_analyzed_comparison_arms(
    store: EvidenceStore,
    *,
    request: MarketingRequest,
    comparisons: Sequence[Mapping[str, Any]],
) -> IndependentCheckResult:
    """Independently reconstruct completed A/B arms and spot-check reported figures."""
    result = IndependentCheckResult()
    for cmp in comparisons:
        if cmp.get("status") != "analyzed":
            continue
        cid = cmp.get("comparison_id")
        if not cid:
            result.hard("Analyzed comparison missing comparison_id")
            continue
        rows = store.get_ab_test_rows(comparison_id=str(cid), as_of=request.as_of, include_future=False)
        if not rows:
            any_rows = store.get_ab_test_rows(comparison_id=str(cid), include_future=True)
            if not any_rows:
                result.hard(f"Unknown comparison_id {cid}")
            else:
                result.hard(f"Comparison {cid} not available by as_of {request.as_of}")
            continue

        arms_by_id: dict[str, list[str]] = {}
        for row in rows:
            arm = str(row.get("arm_id") or row.get("arm") or "")
            did = str(row.get("delivery_id") or "")
            if arm and did:
                arms_by_id.setdefault(arm, []).append(did)

        arm_metrics = []
        for arm_id, delivery_ids in sorted(arms_by_id.items()):
            arm = _reconstruct_arm(
                arm_id, delivery_ids, request=request, evidence=store
            )
            arm_metrics.append(arm.as_dict())
        result.computed[str(cid)] = {"arms": arm_metrics}

        # Soft: finding text should mention both arm ids when present.
        finding = str(cmp.get("finding") or "")
        for arm_id in arms_by_id:
            if arm_id and arm_id not in finding and arm_id not in str(cmp.get("arms") or ""):
                result.soft(f"Comparison {cid} finding/arms omit reconstructed arm {arm_id}")

        # Multi-factor: if varied has >1 element, finding must not claim single-factor causality alone.
        varied = cmp.get("varied") or []
        if isinstance(varied, list) and len(varied) > 1:
            if re_search_causal_single_factor(finding):
                result.soft(
                    f"Comparison {cid} varies multiple factors but finding may over-attribute causality"
                )

    return result


def re_search_causal_single_factor(text: str) -> bool:
    import re

    return bool(
        re.search(
            r"\b(because of|caused by|solely due to|the .+ alone)\b",
            text or "",
            re.I,
        )
    )


def verify_proposed_test_feasibility(
    *,
    request: MarketingRequest,
    comparisons: Sequence[Mapping[str, Any]],
    unallocated_budget_usd: Any,
) -> IndependentCheckResult:
    """Independently parse request pricing/deadline and check proposed comparison fields."""
    result = IndependentCheckResult()
    pricing = extract_test_pricing_from_question(request.question or "")
    unalloc = _dec(unallocated_budget_usd) or Decimal("0")
    result.computed["pricing"] = pricing
    result.computed["unallocated_budget_usd"] = float(unalloc)

    proposed = [c for c in comparisons if c.get("status") == "proposed"]
    needs_cost = bool(pricing.get("price_per_arm_usd") or pricing.get("setup_fee_usd"))
    if needs_cost and not proposed:
        result.soft("Request supplies test pricing but no proposed comparison present")
        return result

    for cmp in proposed:
        if needs_cost:
            est = _dec(cmp.get("estimated_cost_usd"))
            if est is None and "fits_budget" not in cmp:
                result.soft("Proposed comparison missing estimated_cost_usd / fits_budget")
            else:
                # Independent cost = 2 * per-arm + setup when parseable
                per = _dec(pricing.get("price_per_arm_usd")) or Decimal("0")
                setup = _dec(pricing.get("setup_fee_usd")) or Decimal("0")
                expected = per * 2 + setup
                result.computed["expected_test_cost_usd"] = float(expected)
                if est is not None and est != expected:
                    result.soft(
                        f"Proposed estimated_cost_usd {est} != independently computed {expected}"
                    )
                fits_expected = expected <= unalloc
                if "fits_budget" in cmp and bool(cmp.get("fits_budget")) != fits_expected:
                    result.hard(
                        f"fits_budget={cmp.get('fits_budget')} disagrees with "
                        f"independent cost {expected} vs unallocated {unalloc}"
                    )

        # Deadline feasibility when request mentions a result deadline.
        if pricing.get("result_deadline"):
            deadline = pricing.get("result_deadline")
            if (
                "feasible_by_deadline" not in cmp
                and "timing_feasible" not in cmp
                and "meets_deadline" not in cmp
            ):
                result.soft(
                    f"Request supplies test deadline {deadline} but proposed comparison "
                    "lacks timing feasibility field"
                )

    return result


def verify_scope_ad_eligibility(
    store: EvidenceStore,
    *,
    request: MarketingRequest,
    allocations: Sequence[Mapping[str, Any]],
) -> IndependentCheckResult:
    """Direct eligibility / ownership / shared-cap checks without decision engine."""
    result = IndependentCheckResult()
    scopes = store.get_scopes_for_case(request.case_id)
    scope_by_id = {str(s.get("scope_id")): s for s in scopes}
    eligible = {
        str(s.get("scope_id"))
        for s in scopes
        if s.get("eligible") in (1, "1", True)
    }
    campaign_ads = {
        str(a.get("ad_id")): a for a in store.get_ads_by_campaign(request.campaign_id)
    }
    spend_by_scope: dict[str, Decimal] = {}
    spend_by_pair: dict[tuple[str, str], Decimal] = {}

    for item in allocations:
        ad = str(item.get("ad_variant_id") or item.get("ad_id") or "")
        scope = item.get("scope") if isinstance(item.get("scope"), dict) else {}
        sid = str(scope.get("scope_id") or item.get("scope_id") or "")
        amount = _dec(item.get("allocation_usd")) or Decimal("0")
        spend_by_scope[sid] = spend_by_scope.get(sid, Decimal("0")) + amount
        spend_by_pair[(sid, ad)] = spend_by_pair.get((sid, ad), Decimal("0")) + amount

        if sid not in scope_by_id:
            result.hard(f"Unknown scope_id {sid}")
            continue
        if sid not in eligible:
            result.hard(f"Ineligible scope funded: {sid}")
        ad_row = campaign_ads.get(ad)
        if ad_row is None:
            looked = store.get_ad(ad)
            if looked is None:
                result.hard(f"Unknown ad_id {ad}")
            elif looked.get("ad_source") == "peer":
                result.hard(f"Peer ad funded: {ad}")
            elif str(looked.get("campaign_id")) != str(request.campaign_id):
                result.hard(f"Wrong-campaign ad funded: {ad}")
            else:
                result.hard(f"Ad not in campaign catalog listing: {ad}")

    for sid, total in spend_by_scope.items():
        scope = scope_by_id.get(sid)
        if scope is None:
            continue
        cap = scope.get("max_spend_usd")
        if cap is not None and total > Decimal(str(cap)):
            result.hard(f"Shared/scope cap exceeded for {sid}: {total} > {cap}")

    for (sid, ad), total in spend_by_pair.items():
        limits = store.get_ad_limits(scope_id=sid, ad_id=ad, as_of=request.as_of)
        for lim in limits:
            lim_cap = lim.get("max_spend_usd")
            if lim_cap is not None and total > Decimal(str(lim_cap)):
                result.hard(
                    f"Ad spending limit exceeded for {sid}/{ad}: {total} > {lim_cap}"
                )
            remaining = lim.get("remaining_capacity")
            if remaining is not None and Decimal(str(remaining)) <= 0 and total > 0:
                result.hard(f"Fulfillment/capacity exhausted for {sid}/{ad}")

    result.computed["spend_by_scope"] = {k: float(v) for k, v in spend_by_scope.items()}
    return result


def verify_budget_reconciliation(
    *,
    request: MarketingRequest,
    allocations: Sequence[Mapping[str, Any]],
    unallocated_budget_usd: Any,
) -> IndependentCheckResult:
    result = IndependentCheckResult()
    allocated = sum((_dec(a.get("allocation_usd")) or Decimal("0") for a in allocations), Decimal("0"))
    unalloc = _dec(unallocated_budget_usd)
    if unalloc is None:
        result.hard("unallocated_budget_usd not numeric")
        return result
    if unalloc < 0 or allocated < 0:
        result.hard("Negative monetary values in budget identity")
    if any((_dec(a.get("allocation_usd")) or Decimal("0")) < 0 for a in allocations):
        result.hard("Negative allocation_usd")
    total = allocated + unalloc
    if total != _dec(request.budget_usd):
        result.hard(
            f"Budget identity broken: allocated={allocated} + unallocated={unalloc} "
            f"!= budget={request.budget_usd}"
        )
    result.computed["allocated"] = float(allocated)
    result.computed["unallocated"] = float(unalloc)
    result.computed["budget"] = float(_dec(request.budget_usd) or 0)
    return result


# Documented limitations for Phase 6 reports.
INDEPENDENT_CHECK_LIMITATIONS = [
    "Net-value unit economics may be brief-derived in the decision engine; "
    "independent_checks uses request fields only and may soft-note gaps.",
    "Allocation optimality is not independently proven; feasibility + metric "
    "recalculation + eligibility are verified without requiring decide_for_context match.",
    "Creative visual semantics are not independently verified without multimodal inspection.",
    "decide_for_context may still be invoked as a non-authoritative cross-check in evaluate_case.",
]

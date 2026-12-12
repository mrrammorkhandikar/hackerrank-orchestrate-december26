"""Decision-ready evidence aggregation for ad × scope candidates."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Literal, Sequence

from .context import CaseContext
from .db import RowDict
from .evidence import EvidenceStore
from .metric_resolve import MetricResolution, resolve_secondary_metric
from .metrics import (
    MetricResult,
    MetricStatus,
    check_secondary_limit,
    confirmed_qualifying_outcomes,
    cost_per_qualifying_outcome,
    net_contribution,
    secondary_rate,
)
from .models import MarketingRequest

CandidateClass = Literal[
    "supported",
    "ineligible",
    "secondary_limit_failed",
    "pending_evidence",
    "insufficient_evidence",
    "capacity_exhausted",
    "spending_cap_exhausted",
    "peer_ad",
    "requires_interpretation",
    "hold",
]


def _to_decimal(value: Any) -> Decimal | None:
    if value is None:
        return None
    if isinstance(value, Decimal):
        return value
    text = str(value).strip()
    if text == "":
        return None
    return Decimal(text)


def _latest_confirmed_or_pending(
    rows: Sequence[dict[str, Any]],
    *,
    group_key: str = "delivery_id",
) -> list[dict[str, Any]]:
    """Deduplicate successive snapshots: keep latest confirmed per group, else latest pending."""
    by_key: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        key = str(row.get(group_key) or row.get("source_id") or id(row))
        by_key.setdefault(key, []).append(row)

    selected: list[dict[str, Any]] = []
    for key in sorted(by_key):
        group = by_key[key]
        group_sorted = sorted(
            group,
            key=lambda r: (str(r.get("reported_on") or ""), str(r.get("report_id") or r.get("source_id") or "")),
        )
        confirmed = [r for r in group_sorted if r.get("available_for_decision") is True]
        if confirmed:
            selected.append(confirmed[-1])
            continue
        pending = [r for r in group_sorted if r.get("cutoff_status") == "pending"]
        if pending:
            selected.append(pending[-1])
            continue
        if group_sorted:
            selected.append(group_sorted[-1])
    return selected


def _pool_compatible(rows: Sequence[dict[str, Any]], definition_field: str = "measurement_definition") -> bool:
    """True when rows share a compatible measurement definition for pooling."""
    if len(rows) <= 1:
        return True
    defs = {(r.get(definition_field) or "").strip() for r in rows}
    # Empty definitions are treated as compatible with each other only.
    return len(defs) == 1


@dataclass
class AdScopeEvidence:
    """Reconstructed performance + constraints for one ad × scope combination."""

    ad_id: str
    scope_id: str
    case_id: str
    campaign_id: str | None
    ad_source: str | None
    eligible: bool
    delivery_ids: list[str] = field(default_factory=list)
    historical_spend_usd: Decimal = Decimal("0")
    impressions: int = 0
    clicks: int = 0
    interactions: int = 0
    video_starts: int = 0
    qualifying_outcomes: Decimal | None = None
    outcome_status: MetricStatus = "unavailable"
    primary: MetricResult | None = None
    secondary: MetricResult | None = None
    secondary_numerator: Decimal | None = None
    secondary_denominator: Decimal | None = None
    secondary_operator: str | None = None
    secondary_limit: Decimal | None = None
    secondary_meets_limit: bool | None = None
    secondary_resolution: MetricResolution | None = None
    scope_max_spend_usd: Decimal | None = None
    ad_max_spend_usd: Decimal | None = None
    remaining_capacity: Decimal | None = None
    capacity_unit_hint: str | None = None
    limit_ids: list[str] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list)
    uncertainty_reasons: list[str] = field(default_factory=list)
    exclusion_reasons: list[str] = field(default_factory=list)
    classification: CandidateClass = "insufficient_evidence"
    net_value: MetricResult | None = None
    estimated_outcomes_per_usd: Decimal | None = None
    raw_deliveries: list[RowDict] = field(default_factory=list, repr=False)
    raw_outcomes: list[RowDict] = field(default_factory=list, repr=False)
    raw_secondaries: list[RowDict] = field(default_factory=list, repr=False)
    raw_limits: list[RowDict] = field(default_factory=list, repr=False)

    @property
    def effective_spend_cap_usd(self) -> Decimal | None:
        caps: list[Decimal] = []
        if self.scope_max_spend_usd is not None:
            caps.append(self.scope_max_spend_usd)
        if self.ad_max_spend_usd is not None:
            caps.append(self.ad_max_spend_usd)
        if not caps:
            return None
        return min(caps)

    def decision_metric_entry(self, request: MarketingRequest) -> dict[str, Any]:
        primary = self.primary
        secondary = self.secondary
        entry: dict[str, Any] = {
            "ad_variant_id": self.ad_id,
            "scope": {"scope_id": self.scope_id},
        }
        if primary is not None:
            entry["primary"] = {
                "name": primary.name,
                "value": float(primary.value) if primary.value is not None else None,
                "unit": primary.unit,
                "status": primary.status,
            }
        else:
            entry["primary"] = {
                "name": request.objective,
                "value": None,
                "unit": "USD" if request.objective != "max_confirmed_outcomes" else "count",
                "status": self.outcome_status,
            }
        sec_name = request.secondary_metric
        if self.secondary_resolution and self.secondary_resolution.resolved_metric:
            sec_name = request.secondary_metric  # keep request name in output
        entry["secondary"] = {
            "name": sec_name,
            "value": float(secondary.value) if secondary and secondary.value is not None else None,
            "unit": (secondary.unit if secondary else "percent"),
            "status": (secondary.status if secondary else "unavailable"),
            "operator": request.secondary_operator,
            "limit": float(request.secondary_limit_pct),
            "meets_limit": self.secondary_meets_limit,
        }
        return entry


def _aggregate_engagement(deliveries: Sequence[RowDict]) -> tuple[Decimal, int, int, int, int]:
    spend = Decimal("0")
    impressions = clicks = interactions = video_starts = 0
    for d in deliveries:
        s = _to_decimal(d.get("spend_usd"))
        if s is not None:
            spend += s
        impressions += int(d.get("impressions") or 0)
        clicks += int(d.get("clicks") or 0)
        interactions += int(d.get("interactions") or 0)
        video_starts += int(d.get("video_starts") or 0)
    return spend, impressions, clicks, interactions, video_starts


def _build_primary(
    request: MarketingRequest,
    *,
    spend: Decimal,
    outcome_metric: MetricResult,
) -> tuple[MetricResult, Decimal | None]:
    outcomes = outcome_metric.value if outcome_metric.status == "confirmed" else None
    per_usd: Decimal | None = None
    if outcomes is not None and spend > 0:
        per_usd = outcomes / spend

    if request.objective == "cost_per_outcome":
        status: MetricStatus = "confirmed" if outcome_metric.status == "confirmed" else outcome_metric.status
        primary = cost_per_qualifying_outcome(
            spend,
            outcomes,
            name="cost_per_outcome",
            status_if_inputs_confirmed=status if status in ("confirmed", "partial_window", "projected") else "confirmed",
        )
        if outcome_metric.status != "confirmed":
            primary = MetricResult(
                name="cost_per_outcome",
                value=None,
                unit="USD",
                status=outcome_metric.status if outcome_metric.status != "unavailable" else "unavailable",
                details={"spend_usd": float(spend)},
            )
        return primary, per_usd

    if request.objective == "max_confirmed_outcomes":
        return (
            MetricResult(
                name="confirmed_outcomes",
                value=outcomes,
                unit="count",
                status=outcome_metric.status,
                details={"historical": True, "spend_usd": float(spend)},
            ),
            per_usd,
        )

    # net_value
    if outcome_metric.status != "confirmed" or outcomes is None:
        return (
            MetricResult(
                name="net_contribution",
                value=None,
                unit="USD",
                status=outcome_metric.status,
            ),
            per_usd,
        )
    net = net_contribution(
        qualifying_outcomes=outcomes,
        outcome_value_usd=request.outcome_value_usd,
        spend_usd=spend,
        incentive_cost_usd=request.incentive_cost_usd,
        name="net_contribution",
    )
    return net, per_usd


def build_ad_scope_evidence(
    *,
    ad_id: str,
    scope: RowDict,
    deliveries: Sequence[RowDict],
    request: MarketingRequest,
    evidence: EvidenceStore,
    ad: RowDict | None,
    allow_partial_window: bool = False,
    allow_projected: bool = False,
) -> AdScopeEvidence:
    scope_id = str(scope["scope_id"])
    eligible = scope.get("eligible") in (1, "1", True)
    scope_max = _to_decimal(scope.get("max_spend_usd"))

    delivery_ids = [str(d["delivery_id"]) for d in deliveries]
    spend, impressions, clicks, interactions, video_starts = _aggregate_engagement(deliveries)
    evidence_ids = list(delivery_ids)

    outcome_rows = evidence.get_outcome_reports_for_deliveries(
        delivery_ids,
        as_of=request.as_of,
        event=request.success_event,
        include_pending=True,
        include_future=False,
    )
    deduped_outcomes = _latest_confirmed_or_pending(outcome_rows)
    if not _pool_compatible(deduped_outcomes):
        # Fall back to confirmed-only rows that share the majority definition.
        confirmed_only = [r for r in deduped_outcomes if r.get("available_for_decision")]
        deduped_outcomes = confirmed_only if _pool_compatible(confirmed_only) else deduped_outcomes[:1]

    outcome_metric = confirmed_qualifying_outcomes(
        deduped_outcomes, success_event=request.success_event
    )
    evidence_ids.extend(
        str(r.get("report_id") or r.get("source_id"))
        for r in deduped_outcomes
        if r.get("report_id") or r.get("source_id")
    )

    # Secondary metrics available on these deliveries (all names for resolution).
    all_secs = evidence.get_secondary_reports_for_deliveries(
        delivery_ids,
        as_of=request.as_of,
        include_pending=True,
        include_future=False,
    )
    available_names = sorted({str(r["metric"]) for r in all_secs if r.get("metric")})
    hints = [str(r.get("measurement_definition") or "") for r in deduped_outcomes]
    resolution = resolve_secondary_metric(
        request.secondary_metric,
        available_names,
        measurement_hints=hints,
    )

    secondary_rows: list[dict[str, Any]] = []
    if resolution.resolved_metric:
        secondary_rows = [
            r for r in all_secs if r.get("metric") == resolution.resolved_metric
        ]
        secondary_rows = _latest_confirmed_or_pending(secondary_rows)
        if not _pool_compatible(secondary_rows):
            confirmed_only = [r for r in secondary_rows if r.get("available_for_decision")]
            secondary_rows = confirmed_only if _pool_compatible(confirmed_only) else secondary_rows[:1]

    evidence_ids.extend(
        str(r.get("report_id") or r.get("source_id"))
        for r in secondary_rows
        if r.get("report_id") or r.get("source_id")
    )

    uncertainty: list[str] = []
    if resolution.status in ("unavailable", "ambiguous"):
        uncertainty.append(resolution.explanation or "Secondary metric unresolved.")

    secondary_metric_result: MetricResult | None
    num: Decimal | None = None
    den: Decimal | None = None
    meets: bool | None = None

    if not resolution.available:
        secondary_metric_result = MetricResult(
            name=request.secondary_metric,
            value=None,
            unit="percent",
            status="unavailable",
            details={"resolution": resolution.status, "candidates": list(resolution.candidates)},
        )
    elif not secondary_rows:
        secondary_metric_result = MetricResult(
            name=request.secondary_metric,
            value=None,
            unit="percent",
            status="unavailable",
        )
        uncertainty.append("No secondary reports for resolved metric at cutoff.")
    elif any(
        r.get("cutoff_status") == "pending" or r.get("available_for_decision") is False
        for r in secondary_rows
    ) and not any(r.get("available_for_decision") for r in secondary_rows):
        # Pending-only evidence.
        pending = secondary_rows[0]
        num = _to_decimal(pending.get("numerator"))
        den = _to_decimal(pending.get("denominator"))
        secondary_metric_result = secondary_rate(
            num,
            den,
            name=request.secondary_metric,
            status="pending",
        )
        uncertainty.append("Secondary metric still pending settlement at as_of.")
        meets = None
    else:
        confirmed_secs = [r for r in secondary_rows if r.get("available_for_decision")]
        # Detect partial_window if request requires full window and window_days incomplete.
        status: MetricStatus = "confirmed"
        if allow_partial_window:
            # Caller may force partial; otherwise treat settled confirmed as confirmed.
            pass
        nums = [_to_decimal(r.get("numerator")) for r in confirmed_secs]
        dens = [_to_decimal(r.get("denominator")) for r in confirmed_secs]
        if any(v is None for v in nums) or any(v is None for v in dens):
            secondary_metric_result = MetricResult(
                name=request.secondary_metric,
                value=None,
                unit="percent",
                status="unavailable",
            )
            uncertainty.append("Secondary numerator/denominator incomplete.")
        else:
            num = sum((v for v in nums if v is not None), Decimal("0"))
            den = sum((v for v in dens if v is not None), Decimal("0"))
            # Measured zero is valid (num=0).
            secondary_metric_result = secondary_rate(
                num, den, name=request.secondary_metric, status=status
            )
            meets = check_secondary_limit(
                secondary_metric_result.value,
                request.secondary_operator,
                request.secondary_limit_pct,
                status=secondary_metric_result.status,
            )

    primary, per_usd = _build_primary(request, spend=spend, outcome_metric=outcome_metric)

    net = None
    if request.objective == "net_value" and primary and primary.name == "net_contribution":
        net = primary
    elif (
        request.outcome_value_usd is not None
        and outcome_metric.status == "confirmed"
        and outcome_metric.value is not None
    ):
        net = net_contribution(
            qualifying_outcomes=outcome_metric.value,
            outcome_value_usd=request.outcome_value_usd,
            spend_usd=spend,
            incentive_cost_usd=request.incentive_cost_usd,
        )

    limits = evidence.get_ad_limits(scope_id=scope_id, ad_id=ad_id, as_of=request.as_of)
    ad_cap: Decimal | None = None
    rem_cap: Decimal | None = None
    limit_ids: list[str] = []
    capacity_unit_hint: str | None = None
    for lim in limits:
        limit_ids.append(str(lim.get("limit_id")))
        evidence_ids.append(str(lim.get("limit_id")))
        lim_max = _to_decimal(lim.get("max_spend_usd"))
        if lim_max is not None:
            ad_cap = lim_max if ad_cap is None else min(ad_cap, lim_max)
        rem = _to_decimal(lim.get("remaining_capacity"))
        if rem is not None:
            rem_cap = rem if rem_cap is None else min(rem_cap, rem)
            reason = str(lim.get("reason") or "").lower()
            # Infer unit hint from limit narrative; never invent USD conversion.
            if any(tok in reason for tok in ("order", "pickup", "appointment", "fulfill", "stock", "unit")):
                capacity_unit_hint = "fulfillment_units"
            elif "spend" in reason or "$" in reason:
                capacity_unit_hint = "usd_or_spend_linked"
            else:
                capacity_unit_hint = capacity_unit_hint or "unspecified"

    summary = AdScopeEvidence(
        ad_id=ad_id,
        scope_id=scope_id,
        case_id=request.case_id,
        campaign_id=(ad or {}).get("campaign_id"),
        ad_source=(ad or {}).get("ad_source"),
        eligible=eligible,
        delivery_ids=delivery_ids,
        historical_spend_usd=spend,
        impressions=impressions,
        clicks=clicks,
        interactions=interactions,
        video_starts=video_starts,
        qualifying_outcomes=outcome_metric.value if outcome_metric.status == "confirmed" else None,
        outcome_status=outcome_metric.status,
        primary=primary,
        secondary=secondary_metric_result,
        secondary_numerator=num,
        secondary_denominator=den,
        secondary_operator=request.secondary_operator,
        secondary_limit=request.secondary_limit_pct,
        secondary_meets_limit=meets,
        secondary_resolution=resolution,
        scope_max_spend_usd=scope_max,
        ad_max_spend_usd=ad_cap,
        remaining_capacity=rem_cap,
        capacity_unit_hint=capacity_unit_hint,
        limit_ids=limit_ids,
        evidence_ids=sorted(set(evidence_ids)),
        uncertainty_reasons=uncertainty,
        net_value=net,
        estimated_outcomes_per_usd=per_usd,
        raw_deliveries=list(deliveries),
        raw_outcomes=list(deduped_outcomes),
        raw_secondaries=list(secondary_rows),
        raw_limits=list(limits),
    )

    # Classification (without request-level hold — applied later).
    summary.classification = classify_candidate(
        summary,
        request=request,
        allow_partial_window=allow_partial_window,
        allow_projected=allow_projected,
    )
    return summary


def classify_candidate(
    summary: AdScopeEvidence,
    *,
    request: MarketingRequest,
    allow_partial_window: bool = False,
    allow_projected: bool = False,
) -> CandidateClass:
    reasons: list[str] = []
    if summary.ad_source == "peer":
        reasons.append("Peer ads cannot receive client rollout allocations.")
        summary.exclusion_reasons = reasons
        return "peer_ad"
    if summary.campaign_id and summary.campaign_id != request.campaign_id:
        reasons.append("Ad belongs to a different campaign.")
        summary.exclusion_reasons = reasons
        return "ineligible"
    if not summary.eligible:
        reasons.append("Scope is not eligible for booking.")
        summary.exclusion_reasons = reasons
        return "ineligible"

    if summary.ad_max_spend_usd is not None and summary.ad_max_spend_usd <= 0:
        reasons.append("Ad spending cap is exhausted (max_spend_usd <= 0).")
        summary.exclusion_reasons = reasons
        return "spending_cap_exhausted"
    if summary.scope_max_spend_usd is not None and summary.scope_max_spend_usd <= 0:
        reasons.append("Scope spending cap is exhausted (max_spend_usd <= 0).")
        summary.exclusion_reasons = reasons
        return "spending_cap_exhausted"
    if summary.remaining_capacity is not None and summary.remaining_capacity <= 0:
        reasons.append("Fulfillment remaining_capacity is exhausted.")
        summary.exclusion_reasons = reasons
        return "capacity_exhausted"
    # Positive remaining_capacity with known non-USD units does not unlock spend above
    # max_spend_usd; when capacity is positive but max_spend is missing, withhold funding
    # rather than invent a dollar conversion from fulfillment units.
    if (
        summary.remaining_capacity is not None
        and summary.remaining_capacity > 0
        and summary.ad_max_spend_usd is None
        and summary.capacity_unit_hint == "fulfillment_units"
    ):
        reasons.append(
            "Positive remaining_capacity is in fulfillment units without a max_spend_usd "
            "conversion; funding withheld to avoid inventing a dollar cap."
        )
        summary.exclusion_reasons = reasons
        return "requires_interpretation"

    if summary.secondary_resolution and summary.secondary_resolution.ambiguous:
        reasons.append(summary.secondary_resolution.explanation or "Ambiguous secondary metric.")
        summary.exclusion_reasons = reasons
        return "requires_interpretation"

    sec = summary.secondary
    if sec is None or sec.status == "unavailable":
        reasons.append("Secondary metric unavailable at cutoff.")
        summary.exclusion_reasons = reasons
        return "insufficient_evidence"
    if sec.status == "pending":
        reasons.append("Secondary metric pending at cutoff.")
        summary.exclusion_reasons = reasons
        return "pending_evidence"
    if sec.status == "partial_window" and not allow_partial_window:
        reasons.append("Secondary metric covers only a partial measurement window.")
        summary.exclusion_reasons = reasons
        return "insufficient_evidence"
    if sec.status == "projected" and not allow_projected:
        reasons.append("Secondary metric is projected, not settled.")
        summary.exclusion_reasons = reasons
        return "insufficient_evidence"

    if summary.secondary_meets_limit is False:
        reasons.append("Secondary metric fails the request limit.")
        summary.exclusion_reasons = reasons
        return "secondary_limit_failed"
    if summary.secondary_meets_limit is None:
        reasons.append("Secondary limit compliance cannot be established.")
        summary.exclusion_reasons = reasons
        return "insufficient_evidence"

    primary = summary.primary
    if primary is None or primary.status in ("unavailable", "pending"):
        reasons.append("Primary metric not confirmed at cutoff.")
        summary.exclusion_reasons = reasons
        return "pending_evidence" if primary and primary.status == "pending" else "insufficient_evidence"
    if primary.status == "partial_window" and not allow_partial_window:
        reasons.append("Primary metric is partial-window only.")
        summary.exclusion_reasons = reasons
        return "insufficient_evidence"
    if primary.status == "projected" and not allow_projected:
        reasons.append("Primary metric is projected only.")
        summary.exclusion_reasons = reasons
        return "insufficient_evidence"

    if request.objective == "cost_per_outcome" and primary.value is None:
        reasons.append("Cost per outcome unavailable (e.g. zero outcomes).")
        summary.exclusion_reasons = reasons
        return "insufficient_evidence"
    if request.objective == "net_value":
        if primary.value is None:
            reasons.append("Net contribution unavailable.")
            summary.exclusion_reasons = reasons
            return "insufficient_evidence"

    summary.exclusion_reasons = []
    return "supported"


def collect_case_evidence(
    ctx: CaseContext,
    evidence: EvidenceStore,
    *,
    allow_partial_window: bool = False,
    allow_projected: bool = False,
) -> list[AdScopeEvidence]:
    """Build summaries for every ad × scope that has deliveries in the case."""
    request = ctx.request
    ads_by_id = {a["ad_id"]: a for a in ctx.campaign_ads}
    for peer in ctx.peer_ads:
        ads_by_id.setdefault(peer["ad_id"], peer)

    scopes_by_id = {s["scope_id"]: s for s in ctx.scopes}
    deliveries = evidence.get_deliveries_for_scopes(ctx.scope_ids(), as_of=request.as_of)
    grouped: dict[tuple[str, str], list[RowDict]] = {}
    for d in deliveries:
        key = (str(d["ad_id"]), str(d["scope_id"]))
        grouped.setdefault(key, []).append(d)

    summaries: list[AdScopeEvidence] = []
    for (ad_id, scope_id), dels in sorted(grouped.items()):
        scope = scopes_by_id.get(scope_id)
        if scope is None:
            continue
        ad = ads_by_id.get(ad_id) or evidence.get_ad(ad_id)
        summaries.append(
            build_ad_scope_evidence(
                ad_id=ad_id,
                scope=scope,
                deliveries=dels,
                request=request,
                evidence=evidence,
                ad=ad,
                allow_partial_window=allow_partial_window,
                allow_projected=allow_projected,
            )
        )
    return summaries

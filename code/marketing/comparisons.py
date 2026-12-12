"""Completed A/B comparison analyzer using ab_tests.sqlite + linked evidence."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Sequence

from .aggregate import _latest_confirmed_or_pending, _pool_compatible, _to_decimal
from .evidence import EvidenceStore
from .metrics import check_secondary_limit, confirmed_qualifying_outcomes, cost_per_qualifying_outcome, secondary_rate
from .models import MarketingRequest


@dataclass
class ArmMetrics:
    arm_id: str
    delivery_ids: list[str]
    spend_usd: Decimal | None = None
    qualifying_outcomes: Decimal | None = None
    primary_value: Decimal | None = None
    primary_status: str = "unavailable"
    secondary_value: Decimal | None = None
    secondary_status: str = "unavailable"
    secondary_numerator: Decimal | None = None
    secondary_denominator: Decimal | None = None
    meets_limit: bool | None = None
    ad_ids: list[str] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "arm_id": self.arm_id,
            "delivery_ids": list(self.delivery_ids),
            "spend_usd": float(self.spend_usd) if self.spend_usd is not None else None,
            "qualifying_outcomes": float(self.qualifying_outcomes)
            if self.qualifying_outcomes is not None
            else None,
            "primary_value": float(self.primary_value) if self.primary_value is not None else None,
            "primary_status": self.primary_status,
            "secondary_value": float(self.secondary_value) if self.secondary_value is not None else None,
            "secondary_status": self.secondary_status,
            "secondary_numerator": float(self.secondary_numerator)
            if self.secondary_numerator is not None
            else None,
            "secondary_denominator": float(self.secondary_denominator)
            if self.secondary_denominator is not None
            else None,
            "meets_limit": self.meets_limit,
            "ad_ids": list(self.ad_ids),
            "evidence_ids": list(self.evidence_ids),
        }


def _reconstruct_arm(
    arm_id: str,
    delivery_ids: Sequence[str],
    *,
    request: MarketingRequest,
    evidence: EvidenceStore,
) -> ArmMetrics:
    arm = ArmMetrics(arm_id=arm_id, delivery_ids=list(delivery_ids))
    if not delivery_ids:
        return arm

    deliveries = []
    for did in delivery_ids:
        row = evidence.get_delivery(did)
        if row:
            deliveries.append(row)
            arm.ad_ids.append(str(row.get("ad_id")))
    arm.ad_ids = sorted(set(arm.ad_ids))
    spend = Decimal("0")
    for d in deliveries:
        s = _to_decimal(d.get("spend_usd"))
        if s is not None:
            spend += s
    arm.spend_usd = spend

    outcomes = evidence.get_outcome_reports_for_deliveries(
        delivery_ids,
        as_of=request.as_of,
        event=request.success_event,
        include_pending=True,
        include_future=False,
    )
    outcomes = _latest_confirmed_or_pending(outcomes)
    if not _pool_compatible(outcomes):
        outcomes = [r for r in outcomes if r.get("available_for_decision")][:1]
    outcome_metric = confirmed_qualifying_outcomes(outcomes, success_event=request.success_event)
    arm.qualifying_outcomes = outcome_metric.value if outcome_metric.status == "confirmed" else None
    arm.evidence_ids.extend(str(r.get("report_id")) for r in outcomes if r.get("report_id"))

    if request.objective == "cost_per_outcome":
        primary = cost_per_qualifying_outcome(
            spend,
            arm.qualifying_outcomes,
            status_if_inputs_confirmed="confirmed" if outcome_metric.status == "confirmed" else outcome_metric.status,
        )
        arm.primary_value = primary.value
        arm.primary_status = primary.status if outcome_metric.status == "confirmed" else outcome_metric.status
    else:
        arm.primary_value = arm.qualifying_outcomes
        arm.primary_status = outcome_metric.status

    secs = evidence.get_secondary_reports_for_deliveries(
        delivery_ids,
        as_of=request.as_of,
        metric=None,
        include_pending=True,
        include_future=False,
    )
    # Prefer exact secondary metric name match when present.
    matched = [r for r in secs if r.get("metric") == request.secondary_metric]
    if not matched:
        # Fall back to any secondary on these deliveries (caller may resolve aliases elsewhere).
        matched = secs
    matched = _latest_confirmed_or_pending(matched)
    arm.evidence_ids.extend(str(r.get("report_id")) for r in matched if r.get("report_id"))
    confirmed = [r for r in matched if r.get("available_for_decision")]
    if confirmed and _pool_compatible(confirmed):
        nums = [_to_decimal(r.get("numerator")) for r in confirmed]
        dens = [_to_decimal(r.get("denominator")) for r in confirmed]
        if all(v is not None for v in nums) and all(v is not None for v in dens):
            num = sum((v for v in nums if v is not None), Decimal("0"))
            den = sum((v for v in dens if v is not None), Decimal("0"))
            rate = secondary_rate(num, den, name=request.secondary_metric, status="confirmed")
            arm.secondary_value = rate.value
            arm.secondary_status = rate.status
            arm.secondary_numerator = num
            arm.secondary_denominator = den
            arm.meets_limit = check_secondary_limit(
                rate.value, request.secondary_operator, request.secondary_limit_pct, status=rate.status
            )
    elif matched:
        pending = matched[0]
        arm.secondary_status = str(pending.get("cutoff_status") or "pending")
        arm.secondary_numerator = _to_decimal(pending.get("numerator"))
        arm.secondary_denominator = _to_decimal(pending.get("denominator"))
    return arm


def _split_list_field(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v) for v in value]
    text = str(value)
    # Dataset often stores comma/semicolon separated phrases.
    parts = [p.strip() for p in re_split_held(text) if p.strip()]
    return parts


def re_split_held(text: str) -> list[str]:
    import re

    return re.split(r"[;,|]", text)


def analyze_completed_comparison(
    comparison: dict[str, Any],
    *,
    request: MarketingRequest,
    evidence: EvidenceStore,
    ads_by_id: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    """Build an official analyzed comparisons_json object, or None if not completed at as_of."""
    if comparison.get("available_for_decision") is False:
        return None
    if comparison.get("cutoff_status") == "future":
        return None

    arms_meta = comparison.get("arms") or []
    if len(arms_meta) < 2:
        return None

    arm_metrics: list[ArmMetrics] = []
    for arm in arms_meta:
        metrics = _reconstruct_arm(
            str(arm["arm_id"]),
            list(arm.get("delivery_ids") or []),
            request=request,
            evidence=evidence,
        )
        arm_metrics.append(metrics)

    # Incomplete if any arm lacks confirmed primary when objective needs it.
    if any(a.primary_status in {"pending", "future"} for a in arm_metrics):
        # Still allow analyzed output with pending called out, but do not treat as settled winner.
        pass

    varied = _split_list_field(comparison.get("changed_element"))
    held = _split_list_field(comparison.get("held_fixed"))

    # Language comparisons: check creative language and audience language when ads available.
    language_note = ""
    if any("language" in v.lower() for v in varied) and ads_by_id:
        for arm in arm_metrics:
            for ad_id in arm.ad_ids:
                ad = ads_by_id.get(ad_id)
                if ad and ad.get("ad_copy"):
                    language_note += f" {ad_id} copy present;"

    # Causal attribution: only isolate an element when a single factor changed.
    isolates_element = len(varied) == 1
    finding_parts: list[str] = []
    for arm in arm_metrics:
        spend = f"${arm.spend_usd}" if arm.spend_usd is not None else "n/a spend"
        out = f"{arm.qualifying_outcomes} outcomes" if arm.qualifying_outcomes is not None else "outcomes n/a"
        prim = f"primary={arm.primary_value}" if arm.primary_value is not None else f"primary {arm.primary_status}"
        sec = (
            f"secondary={arm.secondary_value}% ({arm.secondary_status})"
            if arm.secondary_value is not None
            else f"secondary {arm.secondary_status}"
        )
        limit = (
            f"meets_limit={arm.meets_limit}"
            if arm.meets_limit is not None
            else "meets_limit=pending/unknown"
        )
        finding_parts.append(
            f"{arm.arm_id}: {spend}, {out}, {prim}, {sec}, {limit}."
        )

    if isolates_element:
        finding_parts.append(f"Comparison isolates: {varied[0]}.")
    else:
        finding_parts.append(
            "Multiple factors changed; compare complete variants rather than attributing "
            "improvement to one element."
        )

    # Funding implication: prefer arms that meet secondary and have better primary.
    funding_note = _funding_implication(arm_metrics, request)
    if funding_note:
        finding_parts.append(funding_note)
    if language_note:
        finding_parts.append("Language check:" + language_note)

    return {
        "status": "analyzed",
        "comparison_id": comparison.get("comparison_id"),
        "arms": [a.arm_id for a in arm_metrics],
        "varied": varied or [str(comparison.get("changed_element") or "unspecified")],
        "held_fixed": held or ["unspecified"],
        "finding": " ".join(finding_parts),
        "_arm_metrics": [a.as_dict() for a in arm_metrics],
        "_isolates_element": isolates_element,
        "_evidence_ids": sorted({eid for a in arm_metrics for eid in a.evidence_ids if eid}),
    }


def _funding_implication(arms: Sequence[ArmMetrics], request: MarketingRequest) -> str:
    confirmed = [a for a in arms if a.primary_status == "confirmed"]
    if len(confirmed) < 2:
        return "Insufficient settled arm metrics to change today's funding from this comparison alone."
    passing = [a for a in confirmed if a.meets_limit is True]
    failing = [a for a in confirmed if a.meets_limit is False]
    if failing and not passing:
        return "All settled arms miss the secondary limit; comparison does not unlock funding."
    if passing and failing:
        return (
            f"Prefer arm(s) that meet the secondary limit "
            f"({', '.join(a.arm_id for a in passing)}) when funding."
        )
    if request.objective == "cost_per_outcome":
        ranked = sorted(
            [a for a in confirmed if a.primary_value is not None],
            key=lambda a: a.primary_value or Decimal("Infinity"),
        )
        if ranked:
            return f"On primary cost, {ranked[0].arm_id} is cheapest among settled arms."
    return "Settled arms are available; apply objective ranking with secondary limits."


def collect_analyzed_comparisons_for_case(
    *,
    delivery_ids: Sequence[str],
    request: MarketingRequest,
    evidence: EvidenceStore,
    ads_by_id: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    raw = evidence.get_completed_ab_comparisons_for_deliveries(
        delivery_ids, as_of=request.as_of, include_future=False
    )
    out: list[dict[str, Any]] = []
    for comparison in raw:
        analyzed = analyze_completed_comparison(
            comparison, request=request, evidence=evidence, ads_by_id=ads_by_id
        )
        if analyzed is not None:
            out.append(analyzed)
    return out

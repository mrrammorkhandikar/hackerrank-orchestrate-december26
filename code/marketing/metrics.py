"""Reusable metric calculation utilities (Decimal for money-sensitive math)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Iterable, Literal, Sequence

MetricStatus = Literal[
    "confirmed",
    "pending",
    "unavailable",
    "partial_window",
    "projected",
]

MONEY_QUANT = Decimal("0.01")
RATE_QUANT = Decimal("0.01")


def _to_decimal(value: Any) -> Decimal | None:
    if value is None:
        return None
    if isinstance(value, Decimal):
        return value
    text = str(value).strip()
    if text == "":
        return None
    try:
        return Decimal(text)
    except (InvalidOperation, ValueError):
        return None


@dataclass(frozen=True)
class MetricResult:
    name: str
    value: Decimal | None
    unit: str | None
    status: MetricStatus
    details: dict[str, Any] | None = None

    def as_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "name": self.name,
            "value": float(self.value) if self.value is not None else None,
            "unit": self.unit,
            "status": self.status,
        }
        if self.details:
            payload.update(self.details)
        return payload


def confirmed_qualifying_outcomes(
    outcome_rows: Sequence[dict[str, Any]],
    *,
    success_event: str,
    require_available: bool = True,
) -> MetricResult:
    """Sum confirmed outcome counts for *success_event*.

    Does not invent counts from pending snapshots (null count / pending status).
    """
    total = Decimal("0")
    used_ids: list[str] = []
    pending_ids: list[str] = []
    matched = False

    for row in outcome_rows:
        if row.get("event") != success_event:
            continue
        matched = True
        status = row.get("cutoff_status")
        available = row.get("available_for_decision")
        count = row.get("count")
        report_id = row.get("report_id") or row.get("source_id")

        if status == "pending" or available is False:
            pending_ids.append(str(report_id))
            continue
        if require_available and available is False:
            pending_ids.append(str(report_id))
            continue
        if count is None:
            pending_ids.append(str(report_id))
            continue
        if status in (None, "confirmed") or available is True:
            total += Decimal(int(count))
            used_ids.append(str(report_id))

    if used_ids:
        return MetricResult(
            name=success_event,
            value=total,
            unit="count",
            status="confirmed",
            details={"report_ids": used_ids, "pending_report_ids": pending_ids},
        )
    if pending_ids or matched:
        return MetricResult(
            name=success_event,
            value=None,
            unit="count",
            status="pending",
            details={"report_ids": used_ids, "pending_report_ids": pending_ids},
        )
    return MetricResult(
        name=success_event,
        value=None,
        unit="count",
        status="unavailable",
        details={"report_ids": [], "pending_report_ids": []},
    )


def cost_per_qualifying_outcome(
    spend_usd: Any,
    qualifying_outcomes: Any,
    *,
    name: str = "cost_per_outcome",
    status_if_inputs_confirmed: MetricStatus = "confirmed",
) -> MetricResult:
    spend = _to_decimal(spend_usd)
    outcomes = _to_decimal(qualifying_outcomes)
    if spend is None or outcomes is None:
        return MetricResult(name=name, value=None, unit="USD", status="unavailable")
    if outcomes == 0:
        return MetricResult(
            name=name,
            value=None,
            unit="USD",
            status="unavailable",
            details={"spend_usd": float(spend), "qualifying_outcomes": 0},
        )
    value = (spend / outcomes).quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)
    return MetricResult(
        name=name,
        value=value,
        unit="USD",
        status=status_if_inputs_confirmed,
        details={
            "spend_usd": float(spend),
            "qualifying_outcomes": int(outcomes) if outcomes == outcomes.to_integral_value() else float(outcomes),
        },
    )


def secondary_rate(
    numerator: Any,
    denominator: Any,
    *,
    name: str,
    as_percent: bool = True,
    status: MetricStatus | None = None,
) -> MetricResult:
    num = _to_decimal(numerator)
    den = _to_decimal(denominator)
    unit = "percent" if as_percent else "rate"

    if status == "pending":
        return MetricResult(
            name=name,
            value=None,
            unit=unit,
            status="pending",
            details={
                "numerator": None if num is None else int(num) if num == num.to_integral_value() else float(num),
                "denominator": None if den is None else int(den) if den == den.to_integral_value() else float(den),
            },
        )

    if num is None or den is None:
        return MetricResult(
            name=name,
            value=None,
            unit=unit,
            status="unavailable",
            details={"numerator": None if num is None else float(num), "denominator": None if den is None else float(den)},
        )
    if den == 0:
        return MetricResult(
            name=name,
            value=None,
            unit=unit,
            status="unavailable",
            details={"numerator": float(num), "denominator": 0},
        )

    raw = (num / den) * (Decimal("100") if as_percent else Decimal("1"))
    value = raw.quantize(RATE_QUANT, rounding=ROUND_HALF_UP)
    return MetricResult(
        name=name,
        value=value,
        unit=unit,
        status=status or "confirmed",
        details={
            "numerator": int(num) if num == num.to_integral_value() else float(num),
            "denominator": int(den) if den == den.to_integral_value() else float(den),
        },
    )


def secondary_rate_from_report(
    report: dict[str, Any],
    *,
    name: str | None = None,
    as_percent: bool = True,
) -> MetricResult:
    metric_name = name or str(report.get("metric") or "secondary_metric")
    cutoff = report.get("cutoff_status")
    if cutoff == "pending" or (
        report.get("available_for_decision") is False and cutoff != "confirmed"
    ):
        # Pending snapshots may expose denominator only; do not invent numerator.
        return secondary_rate(
            report.get("numerator"),
            report.get("denominator"),
            name=metric_name,
            as_percent=as_percent,
            status="pending",
        )
    if cutoff == "future":
        return MetricResult(name=metric_name, value=None, unit="percent" if as_percent else "rate", status="unavailable")
    return secondary_rate(
        report.get("numerator"),
        report.get("denominator"),
        name=metric_name,
        as_percent=as_percent,
        status="confirmed" if report.get("numerator") is not None else "unavailable",
    )


def check_secondary_limit(
    value: Any,
    operator: str,
    limit: Any,
    *,
    status: MetricStatus = "confirmed",
) -> bool | None:
    """Return True/False when comparable; None when pending/unavailable/missing."""
    if status in ("pending", "unavailable", "partial_window", "projected"):
        return None
    measured = _to_decimal(value)
    threshold = _to_decimal(limit)
    if measured is None or threshold is None:
        return None
    op = operator.strip()
    if op == "<=":
        return measured <= threshold
    if op == ">=":
        return measured >= threshold
    if op == "<":
        return measured < threshold
    if op == ">":
        return measured > threshold
    if op == "==":
        return measured == threshold
    raise ValueError(f"Unsupported secondary operator: {operator!r}")


def net_contribution(
    *,
    qualifying_outcomes: Any,
    outcome_value_usd: Any,
    spend_usd: Any,
    incentive_cost_usd: Any = None,
    name: str = "net_contribution",
) -> MetricResult:
    outcomes = _to_decimal(qualifying_outcomes)
    unit_value = _to_decimal(outcome_value_usd)
    spend = _to_decimal(spend_usd)
    incentive = _to_decimal(incentive_cost_usd) or Decimal("0")

    if outcomes is None or unit_value is None or spend is None:
        return MetricResult(name=name, value=None, unit="USD", status="unavailable")

    gross = outcomes * unit_value
    incentives_total = outcomes * incentive
    value = (gross - incentives_total - spend).quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)
    return MetricResult(
        name=name,
        value=value,
        unit="USD",
        status="confirmed",
        details={
            "qualifying_outcomes": float(outcomes),
            "outcome_value_usd": float(unit_value),
            "incentive_cost_usd": float(incentive),
            "spend_usd": float(spend),
        },
    )


def aggregate_spend(delivery_rows: Iterable[dict[str, Any]]) -> Decimal:
    total = Decimal("0")
    for row in delivery_rows:
        spend = _to_decimal(row.get("spend_usd"))
        if spend is None:
            continue
        if row.get("available_for_decision") is False and row.get("cutoff_status") == "future":
            continue
        total += spend
    return total


def aggregate_confirmed_outcomes(
    outcome_rows: Sequence[dict[str, Any]],
    *,
    success_event: str,
) -> Decimal | None:
    result = confirmed_qualifying_outcomes(outcome_rows, success_event=success_event)
    if result.status != "confirmed" or result.value is None:
        return None
    return result.value

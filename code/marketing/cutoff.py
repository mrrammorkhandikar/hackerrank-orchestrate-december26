"""Historical as_of cutoff helpers for evidence availability."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Literal

EvidenceStatus = Literal[
    "confirmed",
    "pending",
    "unavailable",
    "partial_window",
    "projected",
    "future",
]


def parse_iso_date(value: str | date | None) -> date | None:
    if value is None:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    text = str(value).strip()
    if not text:
        return None
    return date.fromisoformat(text[:10])


def date_le(left: str | date | None, right: str | date | None) -> bool:
    """True when left and right parse and left <= right."""
    a = parse_iso_date(left)
    b = parse_iso_date(right)
    if a is None or b is None:
        return False
    return a <= b


def date_gt(left: str | date | None, right: str | date | None) -> bool:
    a = parse_iso_date(left)
    b = parse_iso_date(right)
    if a is None or b is None:
        return False
    return a > b


@dataclass(frozen=True)
class CutoffAssessment:
    """Classification of a dated evidence row relative to as_of."""

    status: EvidenceStatus
    available_for_decision: bool
    reason: str


def assess_delivery(delivery_date: str | None, as_of: str) -> CutoffAssessment:
    if parse_iso_date(delivery_date) is None:
        return CutoffAssessment("unavailable", False, "missing delivery_date")
    if date_gt(delivery_date, as_of):
        return CutoffAssessment("future", False, "delivery_date after as_of")
    return CutoffAssessment("confirmed", True, "delivery_date on or before as_of")


def assess_dated_report(
    *,
    reported_on: str | None,
    settles_on: str | None,
    as_of: str,
    value_present: bool,
) -> CutoffAssessment:
    """Classify outcome/secondary-style reports.

    Rules:
    - reported_on after as_of → future / not published yet
    - reported_on on/before as_of and settles_on after as_of → pending
    - reported_on on/before as_of, value missing, settles_on missing → pending
    - reported_on on/before as_of, value present, settles_on null or <= as_of → confirmed
    """
    reported = parse_iso_date(reported_on)
    if reported is None:
        return CutoffAssessment("unavailable", False, "missing reported_on")
    as_of_date = parse_iso_date(as_of)
    if as_of_date is None:
        raise ValueError(f"Invalid as_of date: {as_of!r}")

    if reported > as_of_date:
        return CutoffAssessment("future", False, "reported_on after as_of")

    settles = parse_iso_date(settles_on)
    if settles is not None and settles > as_of_date:
        return CutoffAssessment(
            "pending",
            False,
            "visible by reported_on but settles_on after as_of",
        )

    if not value_present:
        return CutoffAssessment(
            "pending",
            False,
            "published by as_of but measured value not yet present",
        )

    if settles is not None and settles <= as_of_date:
        return CutoffAssessment("confirmed", True, "settled on or before as_of")

    return CutoffAssessment("confirmed", True, "reported_on on or before as_of")


def assess_ad_limit(
    *,
    effective_on: str | None,
    reported_on: str | None,
    as_of: str,
) -> CutoffAssessment:
    if parse_iso_date(reported_on) is None or parse_iso_date(effective_on) is None:
        return CutoffAssessment("unavailable", False, "missing effective_on or reported_on")
    if date_gt(reported_on, as_of):
        return CutoffAssessment("future", False, "reported_on after as_of")
    if date_gt(effective_on, as_of):
        return CutoffAssessment("future", False, "effective_on after as_of")
    return CutoffAssessment("confirmed", True, "limit effective and reported by as_of")


def assess_simple_reported(reported_on: str | None, as_of: str) -> CutoffAssessment:
    if parse_iso_date(reported_on) is None:
        return CutoffAssessment("unavailable", False, "missing reported_on")
    if date_gt(reported_on, as_of):
        return CutoffAssessment("future", False, "reported_on after as_of")
    return CutoffAssessment("confirmed", True, "reported_on on or before as_of")


def value_present_for_outcome(row: dict[str, Any]) -> bool:
    return row.get("count") is not None


def value_present_for_secondary(row: dict[str, Any]) -> bool:
    return row.get("numerator") is not None and row.get("denominator") is not None

"""Structured request constraints parsed from columns + natural-language question."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any, Literal

from .models import MarketingRequest

ConstraintKind = Literal[
    "fixed_booking",
    "min_spend",
    "max_spend",
    "shared_spend_cap",
    "ad_economics",
    "incentive_cost",
    "fulfillment_capacity",
    "allocation_increment",
    "positive_contribution",
    "measurement_window",
    "stress_test",
    "hold_or_no_funding",
    "allow_partial_window",
    "allow_projected",
    "other",
]


@dataclass
class StructuredConstraint:
    kind: ConstraintKind
    description: str
    resolved: bool = True
    value: Any = None
    applies_to: dict[str, Any] = field(default_factory=dict)
    source: str = "question"  # question | columns | external
    confidence: float = 1.0


@dataclass
class RequestConstraints:
    """Machine-readable constraints for the allocation engine.

    An LLM interpreter can populate the same structure via
    ``RequestConstraints.from_external``. AI-only fields never override
    authoritative dataset eligibility, budget, or as_of cutoff rules.
    """

    hold_all_funding: bool = False
    require_positive_contribution: bool = False
    allow_partial_window: bool = False
    allow_projected: bool = False
    min_total_spend_usd: Decimal | None = None
    max_total_spend_usd: Decimal | None = None
    allocation_increment_usd: Decimal | None = None
    fixed_bookings: list[dict[str, Any]] = field(default_factory=list)
    shared_caps: list[dict[str, Any]] = field(default_factory=list)
    ad_economics: list[dict[str, Any]] = field(default_factory=list)
    stress_tests: list[str] = field(default_factory=list)
    measurement_window_days: int | None = None
    items: list[StructuredConstraint] = field(default_factory=list)
    unresolved: list[StructuredConstraint] = field(default_factory=list)
    # Phase 4 extensions (validated AI / NL extras)
    creative_observation_requirements: list[dict[str, Any]] = field(default_factory=list)
    ab_comparison_requirements: list[dict[str, Any]] = field(default_factory=list)
    peer_benchmark_requirements: list[dict[str, Any]] = field(default_factory=list)
    proposed_test: dict[str, Any] | None = None
    excerpts: list[dict[str, str]] = field(default_factory=list)
    block_funding_on_unresolved: bool = False

    def as_dict(self) -> dict[str, Any]:
        return {
            "hold_all_funding": self.hold_all_funding,
            "require_positive_contribution": self.require_positive_contribution,
            "allow_partial_window": self.allow_partial_window,
            "allow_projected": self.allow_projected,
            "min_total_spend_usd": str(self.min_total_spend_usd) if self.min_total_spend_usd is not None else None,
            "max_total_spend_usd": str(self.max_total_spend_usd) if self.max_total_spend_usd is not None else None,
            "allocation_increment_usd": (
                str(self.allocation_increment_usd) if self.allocation_increment_usd is not None else None
            ),
            "fixed_bookings": list(self.fixed_bookings),
            "shared_caps": list(self.shared_caps),
            "ad_economics": list(self.ad_economics),
            "stress_tests": list(self.stress_tests),
            "measurement_window_days": self.measurement_window_days,
            "creative_observation_requirements": list(self.creative_observation_requirements),
            "ab_comparison_requirements": list(self.ab_comparison_requirements),
            "peer_benchmark_requirements": list(self.peer_benchmark_requirements),
            "proposed_test": self.proposed_test,
            "excerpts": list(self.excerpts),
            "block_funding_on_unresolved": self.block_funding_on_unresolved,
            "items": [
                {
                    "kind": c.kind,
                    "description": c.description,
                    "resolved": c.resolved,
                    "value": c.value if not isinstance(c.value, Decimal) else str(c.value),
                    "applies_to": c.applies_to,
                    "source": c.source,
                    "confidence": c.confidence,
                }
                for c in self.items
            ],
            "unresolved": [
                {
                    "kind": c.kind,
                    "description": c.description,
                    "resolved": False,
                    "source": c.source,
                    "confidence": c.confidence,
                }
                for c in self.unresolved
            ],
        }

    @classmethod
    def from_external(cls, payload: dict[str, Any]) -> RequestConstraints:
        """Build constraints from an external (e.g. LLM) structured payload."""
        rc = cls()
        rc.hold_all_funding = bool(payload.get("hold_all_funding", False))
        rc.require_positive_contribution = bool(payload.get("require_positive_contribution", False))
        rc.allow_partial_window = bool(payload.get("allow_partial_window", False))
        rc.allow_projected = bool(payload.get("allow_projected", False))
        rc.block_funding_on_unresolved = bool(payload.get("block_funding_on_unresolved", False))
        for key in ("min_total_spend_usd", "max_total_spend_usd", "allocation_increment_usd"):
            if payload.get(key) is not None:
                setattr(rc, key, Decimal(str(payload[key])))
        rc.fixed_bookings = list(payload.get("fixed_bookings") or [])
        rc.shared_caps = list(payload.get("shared_caps") or [])
        rc.ad_economics = list(payload.get("ad_economics") or [])
        rc.stress_tests = list(payload.get("stress_tests") or [])
        if payload.get("measurement_window_days") is not None:
            rc.measurement_window_days = int(payload["measurement_window_days"])
        rc.creative_observation_requirements = list(payload.get("creative_observation_requirements") or [])
        rc.ab_comparison_requirements = list(payload.get("ab_comparison_requirements") or [])
        rc.peer_benchmark_requirements = list(payload.get("peer_benchmark_requirements") or [])
        rc.proposed_test = payload.get("proposed_test")
        rc.excerpts = list(payload.get("excerpts") or [])
        for item in payload.get("items") or []:
            rc.items.append(
                StructuredConstraint(
                    kind=item.get("kind", "other"),
                    description=item.get("description", ""),
                    resolved=bool(item.get("resolved", True)),
                    value=item.get("value"),
                    applies_to=dict(item.get("applies_to") or {}),
                    source=item.get("source", "external"),
                    confidence=float(item.get("confidence", 1.0)),
                )
            )
        for item in payload.get("unresolved") or []:
            rc.unresolved.append(
                StructuredConstraint(
                    kind=item.get("kind", "other"),
                    description=item.get("description", ""),
                    resolved=False,
                    source=item.get("source", "external"),
                    confidence=float(item.get("confidence", 0.0)),
                )
            )
        return rc

    def funding_blocked_by_unresolved(self) -> bool:
        """True when unresolved funding-like constraints must not silently permit spend."""
        if self.block_funding_on_unresolved and self.unresolved:
            return True
        funding_kinds = {
            "fixed_booking",
            "shared_spend_cap",
            "min_spend",
            "max_spend",
            "hold_or_no_funding",
        }
        return any(u.kind in funding_kinds for u in self.unresolved)


_HOLD_PATTERNS = (
    re.compile(r"\bhold\s+(?:all\s+)?(?:funding|budget|spend|dollars?)\b", re.I),
    re.compile(r"\bdo\s+not\s+(?:fund|book|allocate|spend)\b", re.I),
    re.compile(r"\bno\s+(?:funding|booking|allocation)\s+today\b", re.I),
    re.compile(r"\bleave\s+(?:the\s+)?(?:entire\s+)?budget\s+unallocated\b", re.I),
)

_STRESS_PATTERNS = (
    re.compile(r"\bstress[- ]test\b", re.I),
    re.compile(r"\bone\s+additional\s+(?:return|uninstall|cancellation|failure|substitution)\b", re.I),
    re.compile(r"\bif\s+one\s+.*\b(?:failed|reversed|return)", re.I),
    re.compile(r"\bcushion\b", re.I),
    re.compile(r"\btolerate\b", re.I),
)

_POSITIVE_CONTRIBUTION = (
    re.compile(r"\bpositive\s+(?:net\s+)?contribution\b", re.I),
    re.compile(r"\bnet\s+contribution\s+per\s+dollar\b", re.I),
)

_PARTIAL_WINDOW = (
    re.compile(r"\bpartial[- ]window\b", re.I),
    re.compile(r"\bincomplete\s+(?:review|measurement)\s+window\b", re.I),
)

_PROJECTED = (
    re.compile(r"\bprojected\b", re.I),
    re.compile(r"\bforecast(?:ed)?\b", re.I),
)

_WINDOW_DAYS = re.compile(r"\b(\d+)[-\s]?day\b", re.I)
_MIN_SPEND = re.compile(r"\b(?:at\s+least|minimum|min)\s+\$?\s*(\d+(?:\.\d+)?)\b", re.I)
_MAX_SPEND = re.compile(r"\b(?:at\s+most|maximum|max|no\s+more\s+than)\s+\$?\s*(\d+(?:\.\d+)?)\b", re.I)
_INCREMENT = re.compile(r"\b(?:increments?\s+of|multiples?\s+of)\s+\$?\s*(\d+(?:\.\d+)?)\b", re.I)
_FIXED_BOOKING = re.compile(
    r"\b(?:book|buy|fund|reserve)\s+(?:exactly|only)\s+\$?\s*(\d+(?:\.\d+)?)\b",
    re.I,
)


def _dec(text: str) -> Decimal | None:
    try:
        return Decimal(text)
    except (InvalidOperation, ValueError):
        return None


def interpret_request_constraints(
    request: MarketingRequest,
    *,
    external: dict[str, Any] | None = None,
) -> RequestConstraints:
    """Parse structured constraints from request columns and question text.

    Does not hardcode case_id answers. Unreliable fragments become unresolved.
    """
    if external is not None:
        base = RequestConstraints.from_external(external)
    else:
        base = RequestConstraints()

    # Column-derived economics.
    if request.outcome_value_usd is not None:
        item = StructuredConstraint(
            kind="ad_economics",
            description=f"outcome_value_usd={request.outcome_value_usd}",
            value=request.outcome_value_usd,
            source="columns",
        )
        base.items.append(item)
        base.ad_economics.append(
            {"outcome_value_usd": str(request.outcome_value_usd)}
        )
    if request.incentive_cost_usd is not None:
        item = StructuredConstraint(
            kind="incentive_cost",
            description=f"incentive_cost_usd={request.incentive_cost_usd}",
            value=request.incentive_cost_usd,
            source="columns",
        )
        base.items.append(item)

    if request.budget_usd == 0:
        base.hold_all_funding = True
        base.items.append(
            StructuredConstraint(
                kind="hold_or_no_funding",
                description="Request budget_usd is 0; nothing can be funded.",
                source="columns",
            )
        )

    if request.objective == "net_value":
        base.require_positive_contribution = True
        base.items.append(
            StructuredConstraint(
                kind="positive_contribution",
                description="net_value objective requires non-negative contribution when funding.",
                source="columns",
                confidence=0.9,
            )
        )

    question = request.question or ""

    for pat in _HOLD_PATTERNS:
        if pat.search(question):
            base.hold_all_funding = True
            base.items.append(
                StructuredConstraint(
                    kind="hold_or_no_funding",
                    description=f"Detected hold/no-funding instruction via /{pat.pattern}/.",
                    source="question",
                    confidence=0.8,
                )
            )
            break

    for pat in _STRESS_PATTERNS:
        if pat.search(question):
            snippet = pat.search(question).group(0)  # type: ignore[union-attr]
            base.stress_tests.append(snippet)
            base.items.append(
                StructuredConstraint(
                    kind="stress_test",
                    description=f"Stress-test language detected ({snippet}); does not change funding eligibility alone.",
                    source="question",
                    confidence=0.7,
                )
            )
            break

    for pat in _POSITIVE_CONTRIBUTION:
        if pat.search(question):
            base.require_positive_contribution = True
            base.items.append(
                StructuredConstraint(
                    kind="positive_contribution",
                    description="Question requires positive contribution framing.",
                    source="question",
                    confidence=0.75,
                )
            )
            break

    for pat in _PARTIAL_WINDOW:
        if pat.search(question):
            base.allow_partial_window = True
            base.items.append(
                StructuredConstraint(
                    kind="allow_partial_window",
                    description="Question explicitly references partial-window analysis.",
                    source="question",
                    confidence=0.7,
                )
            )
            break

    for pat in _PROJECTED:
        if pat.search(question) and re.search(r"\b(?:may|can|permit|allow|use)\b", question, re.I):
            base.allow_projected = True
            base.items.append(
                StructuredConstraint(
                    kind="allow_projected",
                    description="Question appears to permit projected/forecast evidence.",
                    source="question",
                    confidence=0.55,
                )
            )
            break

    window_match = _WINDOW_DAYS.search(question)
    if window_match:
        days = int(window_match.group(1))
        if days in (1, 2, 7, 14, 30):
            base.measurement_window_days = days
            base.items.append(
                StructuredConstraint(
                    kind="measurement_window",
                    description=f"Detected {days}-day measurement window mention.",
                    value=days,
                    source="question",
                    confidence=0.5,
                )
            )

    min_m = _MIN_SPEND.search(question)
    if min_m:
        val = _dec(min_m.group(1))
        if val is not None and val <= request.budget_usd:
            base.min_total_spend_usd = val
            base.items.append(
                StructuredConstraint(
                    kind="min_spend",
                    description=f"Minimum spend language for ${val}.",
                    value=val,
                    source="question",
                    confidence=0.45,
                )
            )
        elif val is not None:
            base.unresolved.append(
                StructuredConstraint(
                    kind="min_spend",
                    description=f"Min spend ${val} exceeds budget; left unresolved.",
                    resolved=False,
                    value=val,
                    source="question",
                    confidence=0.45,
                )
            )

    max_m = _MAX_SPEND.search(question)
    if max_m:
        val = _dec(max_m.group(1))
        if val is not None:
            base.max_total_spend_usd = val
            base.items.append(
                StructuredConstraint(
                    kind="max_spend",
                    description=f"Maximum spend language for ${val}.",
                    value=val,
                    source="question",
                    confidence=0.45,
                )
            )

    inc_m = _INCREMENT.search(question)
    if inc_m:
        val = _dec(inc_m.group(1))
        if val is not None and val > 0:
            base.allocation_increment_usd = val
            base.items.append(
                StructuredConstraint(
                    kind="allocation_increment",
                    description=f"Allocation increment ${val}.",
                    value=val,
                    source="question",
                    confidence=0.5,
                )
            )

    fixed_m = _FIXED_BOOKING.search(question)
    if fixed_m:
        val = _dec(fixed_m.group(1))
        if val is not None:
            booking = {"allocation_usd": str(val)}
            base.fixed_bookings.append(booking)
            base.items.append(
                StructuredConstraint(
                    kind="fixed_booking",
                    description=f"Fixed booking amount language for ${val}.",
                    value=val,
                    source="question",
                    confidence=0.4,
                )
            )

    # Flag only when the question uses explicit budget/allocation constraint language
    # we failed to structure (avoid ordinary words like "required ports").
    constraintish = re.search(
        r"\b(?:must\s+allocate|funding\s+constraint|spend\s+constraint|cap\s+at|"
        r"allocation\s+increment|hold\s+all\s+(?:funding|budget)|do\s+not\s+fund|"
        r"fixed\s+booking|minimum\s+spend|maximum\s+spend)\b",
        question,
        re.I,
    )
    if constraintish and not any(
        i.kind
        in {
            "hold_or_no_funding",
            "min_spend",
            "max_spend",
            "fixed_booking",
            "allocation_increment",
            "shared_spend_cap",
        }
        for i in base.items
    ):
        base.unresolved.append(
            StructuredConstraint(
                kind="other",
                description=(
                    f"Constraint-like language detected ({constraintish.group(0)!r}) "
                    "but not fully structured; left unresolved for LLM interpreter."
                ),
                resolved=False,
                source="question",
                confidence=0.35,
            )
        )

    return base

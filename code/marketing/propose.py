"""Proposed A/B experiment designer with optional cost and deadline feasibility."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from typing import Any

from .constraints import RequestConstraints
from .models import MarketingRequest


@dataclass
class ProposedTestSpec:
    arms: list[str]
    varied: list[str]
    held_fixed: list[str]
    decision_rule: str
    price_per_arm_usd: Decimal | None = None
    setup_fee_usd: Decimal | None = None
    delivery_days: int | None = None
    reporting_days: int | None = None
    result_deadline: str | None = None


def _dec(value: Any) -> Decimal | None:
    if value is None:
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


def _parse_date(text: str | None) -> date | None:
    if not text:
        return None
    for fmt in ("%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(str(text)[:10], fmt).date()
        except ValueError:
            continue
    return None


def extract_test_pricing_from_question(question: str) -> dict[str, Any]:
    """Conservative extraction of test prices / fees / durations from question text."""
    out: dict[str, Any] = {}
    # $25 of media for each arm / $25-per-arm
    m = re.search(
        r"\$\s*(\d+(?:\.\d+)?)\s*(?:of\s+media\s+)?"
        r"(?:for\s+each\s+arm|per\s*-?\s*arm|/arm|-per-arm|per-arm\s+minimum)",
        question,
        re.I,
    )
    if not m:
        m = re.search(r"\$\s*(\d+(?:\.\d+)?)\s*-per-arm", question, re.I)
    if m:
        out["price_per_arm_usd"] = m.group(1)
    m = re.search(r"\$\s*(\d+(?:\.\d+)?)\s*(?:setup|one-time)\s+fee", question, re.I)
    if m:
        out["setup_fee_usd"] = m.group(1)
    m = re.search(r"(\d+)\s*day(?:s)?\s+(?:of\s+)?(?:delivery|flight|run)", question, re.I)
    if m:
        out["delivery_days"] = int(m.group(1))
    m = re.search(r"(\d+)\s*day(?:s)?\s+(?:of\s+)?(?:reporting|settlement|to\s+settle)", question, re.I)
    if m:
        out["reporting_days"] = int(m.group(1))
    m = re.search(r"(?:result|results)\s+(?:by|before|deadline)\s+(\d{4}-\d{2}-\d{2})", question, re.I)
    if m:
        out["result_deadline"] = m.group(1)
    return out


def build_proposed_comparison(
    spec: ProposedTestSpec,
    *,
    request: MarketingRequest,
    unallocated_after_rollout_usd: Decimal,
    constraints: RequestConstraints | None = None,
) -> dict[str, Any]:
    """Build a proposed comparisons_json object. Does not invent missing prices/durations."""
    if len(spec.varied) > 1 and any(
        tok in " ".join(spec.varied).lower() for tok in ("isolate", "single element", "opening")
    ):
        # Caller should avoid multi-variable isolation claims; still emit but note it.
        pass

    obj: dict[str, Any] = {
        "status": "proposed",
        "comparison_id": None,
        "arms": list(spec.arms),
        "varied": list(spec.varied),
        "held_fixed": list(spec.held_fixed),
        "decision_rule": spec.decision_rule,
    }

    # Merge pricing from constraints.proposed_test and explicit spec.
    proposed = (constraints.proposed_test if constraints else None) or {}
    price = spec.price_per_arm_usd or _dec(proposed.get("price_per_arm_usd"))
    setup = spec.setup_fee_usd or _dec(proposed.get("setup_fee_usd"))
    delivery_days = spec.delivery_days
    if delivery_days is None and proposed.get("delivery_days") is not None:
        delivery_days = int(proposed["delivery_days"])
    reporting_days = spec.reporting_days
    if reporting_days is None and proposed.get("reporting_days") is not None:
        reporting_days = int(proposed["reporting_days"])
    deadline = spec.result_deadline or proposed.get("result_deadline")

    if price is not None:
        n_arms = max(2, len(spec.arms) if spec.arms else 2)
        estimated = price * Decimal(n_arms)
        if setup is not None:
            estimated += setup
        available = unallocated_after_rollout_usd
        obj["estimated_cost_usd"] = float(estimated) if estimated != estimated.to_integral_value() else int(estimated)
        obj["available_for_test_usd"] = (
            float(available) if available != available.to_integral_value() else int(available)
        )
        obj["fits_budget"] = bool(estimated <= available)

    if deadline:
        obj["result_deadline"] = deadline
        start = _parse_date(request.as_of)
        due = _parse_date(str(deadline))
        if start and due and delivery_days is not None and reporting_days is not None:
            ready = start + timedelta(days=int(delivery_days) + int(reporting_days))
            obj["fits_deadline"] = ready <= due
            obj["delivery_days"] = int(delivery_days)
            obj["reporting_days"] = int(reporting_days)
            if not obj["fits_deadline"]:
                obj["timing_note"] = (
                    f"Estimated ready date {ready.isoformat()} is after deadline {due.isoformat()}."
                )
        elif delivery_days is not None or reporting_days is not None:
            obj["timing_note"] = (
                "Result deadline provided but delivery/reporting durations are incomplete; "
                "timing feasibility uncertain."
            )
            # Only include fits_deadline when fully calculable.
        else:
            obj["timing_note"] = "Result deadline provided without delivery/reporting durations."

    return obj


def default_decision_rule(request: MarketingRequest, *, change_label: str) -> str:
    return (
        f"Switch if {change_label} improves {request.objective.replace('_', ' ')} "
        f"and {request.secondary_metric} stays {request.secondary_operator} "
        f"{request.secondary_limit_pct}% after both arms settle."
    )


def propose_from_request_signals(
    *,
    request: MarketingRequest,
    constraints: RequestConstraints,
    unallocated_after_rollout_usd: Decimal,
    funded_ad_ids: list[str],
    creative_hints: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Heuristic proposed tests when the question asks for a test / opening / copy change."""
    q = request.question or ""
    wants_test = bool(
        re.search(
            r"\b(propose|test|testable|experiment|A/B|ab test|follow-up|isolate|"
            r"future test|controlled test|two-arm|sketch the)\b",
            q,
            re.I,
        )
    )
    if not wants_test and not constraints.ab_comparison_requirements and not constraints.proposed_test:
        return []

    pricing = extract_test_pricing_from_question(q)
    if constraints.proposed_test:
        for k, v in constraints.proposed_test.items():
            pricing.setdefault(k, v)

    hints = creative_hints or []
    if any(re.search(r"opening|timestamp|shot|scene", q, re.I) for _ in [0]):
        base_ad = funded_ad_ids[0] if funded_ad_ids else (hints[0].get("ad_variant_id") if hints else "current ad")
        ref = None
        for h in hints:
            if h.get("reference"):
                ref = h["reference"]
                break
        arms = ["current opening", "alternate opening shown first"]
        varied = ["opening scene"]
        held = ["audience", "copy", "CTA", "offer", "placement"]
        rule = default_decision_rule(request, change_label="the opening edit")
        if ref:
            rule += f" Reference window {ref}."
        spec = ProposedTestSpec(
            arms=arms,
            varied=varied,
            held_fixed=held,
            decision_rule=rule,
            price_per_arm_usd=_dec(pricing.get("price_per_arm_usd")),
            setup_fee_usd=_dec(pricing.get("setup_fee_usd")),
            delivery_days=int(pricing["delivery_days"]) if pricing.get("delivery_days") is not None else None,
            reporting_days=int(pricing["reporting_days"]) if pricing.get("reporting_days") is not None else None,
            result_deadline=pricing.get("result_deadline"),
        )
        return [build_proposed_comparison(spec, request=request, unallocated_after_rollout_usd=unallocated_after_rollout_usd, constraints=constraints)]

    # Generic copy / element test
    ad_label = funded_ad_ids[0] if funded_ad_ids else "current ad"
    element = "copy"
    for h in hints:
        if h.get("element"):
            element = str(h["element"])
            ad_label = h.get("ad_variant_id") or ad_label
            break
    spec = ProposedTestSpec(
        arms=[f"Current {ad_label}", f"{ad_label} with proposed {element} change"],
        varied=[element],
        held_fixed=["audience", "placement", "offer", "budget"],
        decision_rule=default_decision_rule(request, change_label=f"the {element} change"),
        price_per_arm_usd=_dec(pricing.get("price_per_arm_usd")),
        setup_fee_usd=_dec(pricing.get("setup_fee_usd")),
        delivery_days=int(pricing["delivery_days"]) if pricing.get("delivery_days") is not None else None,
        reporting_days=int(pricing["reporting_days"]) if pricing.get("reporting_days") is not None else None,
        result_deadline=pricing.get("result_deadline"),
    )
    return [
        build_proposed_comparison(
            spec,
            request=request,
            unallocated_after_rollout_usd=unallocated_after_rollout_usd,
            constraints=constraints,
        )
    ]

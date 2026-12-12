"""AI-assisted request interpretation with source-excerpt validation."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any

from .ai.provider import AIProvider, AIResponse, create_provider
from .constraints import RequestConstraints, StructuredConstraint, interpret_request_constraints
from .models import MarketingRequest

PROMPT_VERSION = "interpret-v1"

SCHEMA_HINT = """
{
  "hold_all_funding": false,
  "require_positive_contribution": false,
  "allow_partial_window": false,
  "allow_projected": false,
  "min_total_spend_usd": null,
  "max_total_spend_usd": null,
  "allocation_increment_usd": null,
  "fixed_bookings": [{"ad_id": null, "scope_id": null, "allocation_usd": "0", "excerpt": "..."}],
  "shared_caps": [{"scope_ids": [], "ad_ids": [], "max_spend_usd": "0", "excerpt": "..."}],
  "ad_economics": [],
  "incentive_cost_usd": null,
  "fulfillment_capacity": [],
  "measurement_window_days": null,
  "stress_tests": [{"description": "...", "excerpt": "..."}],
  "explicit_hold_conditions": [],
  "creative_observation_requirements": [{"description": "...", "excerpt": "..."}],
  "ab_comparison_requirements": [{"description": "...", "excerpt": "..."}],
  "proposed_test": {
    "price_per_arm_usd": null,
    "setup_fee_usd": null,
    "delivery_days": null,
    "reporting_days": null,
    "result_deadline": null,
    "excerpt": "..."
  },
  "peer_benchmark_requirements": [{"description": "...", "excerpt": "..."}],
  "items": [{"kind": "...", "description": "...", "value": null, "excerpt": "..."}],
  "unresolved": []
}
Only include values explicitly present in the request text or structured columns.
Every extracted constraint must include the supporting excerpt from the question/brief.
Do not invent IDs, dates, or monetary values.
"""


@dataclass
class InterpretationResult:
    constraints: RequestConstraints
    provider_mode: str
    raw_payload: dict[str, Any] | None = None
    validation_errors: list[str] = field(default_factory=list)
    repaired: bool = False
    response: AIResponse | None = None

    def as_external_payload(self) -> dict[str, Any]:
        return self.constraints.as_dict()


def _money_in_text(text: str, amount: Decimal) -> bool:
    # Accept 25, 25.0, $25, $25.00
    patterns = [
        rf"\$?\s*{re.escape(str(amount))}\b",
        rf"\$?\s*{re.escape(format(amount, 'f'))}\b",
        rf"\$?\s*{re.escape(str(int(amount)))}\b" if amount == amount.to_integral_value() else None,
    ]
    for pat in patterns:
        if pat and re.search(pat, text, re.I):
            return True
    return False


def _excerpt_in_source(excerpt: str | None, source: str) -> bool:
    if not excerpt:
        return False
    norm_ex = " ".join(str(excerpt).lower().split())
    norm_src = " ".join(source.lower().split())
    if not norm_ex:
        return False
    if norm_ex in norm_src:
        return True
    # Allow short fuzzy containment of key tokens
    tokens = [t for t in re.findall(r"[a-z0-9$]+", norm_ex) if len(t) > 2]
    if len(tokens) >= 3 and sum(1 for t in tokens if t in norm_src) >= max(3, len(tokens) - 1):
        return True
    return False


def validate_extracted_payload(
    payload: dict[str, Any],
    request: MarketingRequest,
    *,
    brief_text: str = "",
) -> tuple[dict[str, Any], list[str]]:
    """Validate AI-extracted constraints against source text; drop inventions."""
    source = f"{request.question}\n{brief_text}"
    errors: list[str] = []
    cleaned: dict[str, Any] = {
        "hold_all_funding": bool(payload.get("hold_all_funding", False)),
        "require_positive_contribution": bool(payload.get("require_positive_contribution", False)),
        "allow_partial_window": bool(payload.get("allow_partial_window", False)),
        "allow_projected": bool(payload.get("allow_projected", False)),
        "fixed_bookings": [],
        "shared_caps": [],
        "ad_economics": [],
        "stress_tests": [],
        "items": [],
        "unresolved": [],
        "creative_observation_requirements": [],
        "ab_comparison_requirements": [],
        "peer_benchmark_requirements": [],
        "proposed_test": None,
        "excerpts": [],
    }

    # Booleans must be supported by language or columns.
    if cleaned["hold_all_funding"] and request.budget_usd > 0:
        if not re.search(r"\b(hold|do not fund|no funding|leave .* unallocated)\b", source, re.I):
            errors.append("Rejected hold_all_funding without supporting excerpt.")
            cleaned["hold_all_funding"] = False

    for key in ("min_total_spend_usd", "max_total_spend_usd", "allocation_increment_usd"):
        raw = payload.get(key)
        if raw is None:
            continue
        try:
            val = Decimal(str(raw))
        except (InvalidOperation, ValueError):
            errors.append(f"Invalid decimal for {key}: {raw!r}")
            continue
        if not _money_in_text(source, val) and str(val) not in {
            str(request.budget_usd),
            str(request.outcome_value_usd or ""),
            str(request.incentive_cost_usd or ""),
        }:
            errors.append(f"Rejected {key}={val} not found in source text.")
            continue
        cleaned[key] = str(val)

    for booking in payload.get("fixed_bookings") or []:
        if not isinstance(booking, dict):
            continue
        excerpt = booking.get("excerpt") or booking.get("source_excerpt")
        amount = booking.get("allocation_usd")
        if amount is None:
            errors.append("Dropped fixed booking without allocation_usd.")
            continue
        try:
            amount_d = Decimal(str(amount))
        except (InvalidOperation, ValueError):
            errors.append(f"Invalid fixed booking amount {amount!r}")
            continue
        if not _money_in_text(source, amount_d):
            errors.append(f"Dropped fixed booking ${amount_d}: amount not in source.")
            continue
        if excerpt and not _excerpt_in_source(str(excerpt), source):
            errors.append("Dropped fixed booking: excerpt not found in source.")
            continue
        cleaned["fixed_bookings"].append(
            {
                "ad_id": booking.get("ad_id") or booking.get("ad_variant_id"),
                "scope_id": booking.get("scope_id"),
                "allocation_usd": str(amount_d),
                "excerpt": excerpt,
            }
        )

    for cap in payload.get("shared_caps") or []:
        if not isinstance(cap, dict):
            continue
        excerpt = cap.get("excerpt") or cap.get("source_excerpt")
        amount = cap.get("max_spend_usd")
        if amount is None:
            errors.append("Dropped shared cap without max_spend_usd.")
            continue
        try:
            amount_d = Decimal(str(amount))
        except (InvalidOperation, ValueError):
            errors.append(f"Invalid shared cap amount {amount!r}")
            continue
        if not _money_in_text(source, amount_d):
            errors.append(f"Dropped shared cap ${amount_d}: amount not in source.")
            continue
        cleaned["shared_caps"].append(
            {
                "scope_ids": list(cap.get("scope_ids") or []),
                "ad_ids": list(cap.get("ad_ids") or []),
                "max_spend_usd": str(amount_d),
                "excerpt": excerpt,
            }
        )

    for item in payload.get("stress_tests") or []:
        if isinstance(item, str):
            if item.lower() in source.lower():
                cleaned["stress_tests"].append(item)
            else:
                errors.append(f"Dropped stress_test without source support: {item!r}")
        elif isinstance(item, dict):
            desc = item.get("description") or ""
            excerpt = item.get("excerpt") or desc
            if _excerpt_in_source(str(excerpt), source) or desc.lower() in source.lower():
                cleaned["stress_tests"].append(desc or str(excerpt))
            else:
                errors.append("Dropped stress_test without supporting excerpt.")

    for key in (
        "creative_observation_requirements",
        "ab_comparison_requirements",
        "peer_benchmark_requirements",
    ):
        for item in payload.get(key) or []:
            if not isinstance(item, dict):
                continue
            excerpt = item.get("excerpt") or item.get("description")
            if excerpt and _excerpt_in_source(str(excerpt), source):
                cleaned[key].append(
                    {
                        "description": item.get("description") or str(excerpt),
                        "excerpt": excerpt,
                    }
                )
            elif excerpt and str(excerpt).lower() in source.lower():
                cleaned[key].append(
                    {
                        "description": item.get("description") or str(excerpt),
                        "excerpt": excerpt,
                    }
                )
            else:
                errors.append(f"Dropped {key} item without supporting excerpt.")

    proposed = payload.get("proposed_test")
    if isinstance(proposed, dict):
        safe_prop: dict[str, Any] = {"excerpt": proposed.get("excerpt")}
        for field_name in (
            "price_per_arm_usd",
            "setup_fee_usd",
            "delivery_days",
            "reporting_days",
            "result_deadline",
            "arms",
            "varied",
            "held_fixed",
        ):
            if proposed.get(field_name) is None:
                continue
            val = proposed[field_name]
            if field_name.endswith("_usd"):
                try:
                    amount_d = Decimal(str(val))
                except (InvalidOperation, ValueError):
                    errors.append(f"Invalid proposed_test.{field_name}")
                    continue
                if not _money_in_text(source, amount_d):
                    errors.append(f"Dropped invented proposed_test.{field_name}={amount_d}")
                    continue
                safe_prop[field_name] = str(amount_d)
            elif field_name.endswith("_days"):
                if str(val) not in source and not re.search(rf"\b{re.escape(str(val))}\s*day", source, re.I):
                    errors.append(f"Dropped invented proposed_test.{field_name}={val}")
                    continue
                safe_prop[field_name] = val
            elif field_name == "result_deadline":
                if str(val) not in source:
                    errors.append(f"Dropped invented result_deadline={val}")
                    continue
                safe_prop[field_name] = val
            else:
                safe_prop[field_name] = val
        cleaned["proposed_test"] = safe_prop

    # Merge explicit items with excerpts.
    for item in payload.get("items") or []:
        if not isinstance(item, dict):
            continue
        excerpt = item.get("excerpt") or item.get("source_excerpt")
        if excerpt and not _excerpt_in_source(str(excerpt), source):
            errors.append(f"Dropped item without valid excerpt: {item.get('kind')}")
            continue
        cleaned["items"].append(
            {
                "kind": item.get("kind", "other"),
                "description": item.get("description", ""),
                "resolved": bool(item.get("resolved", True)),
                "value": item.get("value"),
                "applies_to": dict(item.get("applies_to") or {}),
                "source": "external",
                "confidence": float(item.get("confidence", 0.6)),
                "excerpt": excerpt,
            }
        )

    for item in payload.get("unresolved") or []:
        if isinstance(item, dict):
            cleaned["unresolved"].append(item)

    # Never allow AI to override authoritative budget / eligibility via invented max above budget.
    if cleaned.get("max_total_spend_usd") is not None:
        if Decimal(str(cleaned["max_total_spend_usd"])) > request.budget_usd:
            cleaned["max_total_spend_usd"] = str(request.budget_usd)
            errors.append("Clamped max_total_spend_usd to request budget.")

    return cleaned, errors


def merge_constraints_conservatively(
    base: RequestConstraints,
    ai_payload: dict[str, Any],
) -> RequestConstraints:
    """Merge AI constraints into base; conflicts resolve toward the stricter rule."""
    merged = RequestConstraints.from_external({**base.as_dict(), **{k: v for k, v in ai_payload.items() if k in {
        "hold_all_funding",
        "require_positive_contribution",
        "allow_partial_window",
        "allow_projected",
        "min_total_spend_usd",
        "max_total_spend_usd",
        "allocation_increment_usd",
        "fixed_bookings",
        "shared_caps",
        "ad_economics",
        "stress_tests",
        "measurement_window_days",
        "items",
        "unresolved",
        "creative_observation_requirements",
        "ab_comparison_requirements",
        "peer_benchmark_requirements",
        "proposed_test",
        "excerpts",
    }}})

    # Conservative OR for holds / positive contribution.
    merged.hold_all_funding = base.hold_all_funding or bool(ai_payload.get("hold_all_funding"))
    merged.require_positive_contribution = base.require_positive_contribution or bool(
        ai_payload.get("require_positive_contribution")
    )
    # Partial/projected: only allow if either side allows AND not contradicted by hold.
    merged.allow_partial_window = base.allow_partial_window or bool(ai_payload.get("allow_partial_window"))
    merged.allow_projected = base.allow_projected or bool(ai_payload.get("allow_projected"))

    # Prefer the lower max / higher min when both present.
    def _min_opt(a: Decimal | None, b: Decimal | None) -> Decimal | None:
        vals = [v for v in (a, b) if v is not None]
        return min(vals) if vals else None

    def _max_opt(a: Decimal | None, b: Decimal | None) -> Decimal | None:
        vals = [v for v in (a, b) if v is not None]
        return max(vals) if vals else None

    ai_max = Decimal(str(ai_payload["max_total_spend_usd"])) if ai_payload.get("max_total_spend_usd") is not None else None
    ai_min = Decimal(str(ai_payload["min_total_spend_usd"])) if ai_payload.get("min_total_spend_usd") is not None else None
    merged.max_total_spend_usd = _min_opt(base.max_total_spend_usd, ai_max)
    merged.min_total_spend_usd = _max_opt(base.min_total_spend_usd, ai_min)

    # Deduplicate bookings / caps by JSON signature.
    def _dedupe(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        seen: set[str] = set()
        out: list[dict[str, Any]] = []
        for row in rows:
            sig = json.dumps(row, sort_keys=True, default=str)
            if sig in seen:
                continue
            seen.add(sig)
            out.append(row)
        return out

    merged.fixed_bookings = _dedupe(list(base.fixed_bookings) + list(ai_payload.get("fixed_bookings") or []))
    merged.shared_caps = _dedupe(list(base.shared_caps) + list(ai_payload.get("shared_caps") or []))
    merged.stress_tests = list(dict.fromkeys(list(base.stress_tests) + list(ai_payload.get("stress_tests") or [])))
    merged.creative_observation_requirements = list(ai_payload.get("creative_observation_requirements") or [])
    merged.ab_comparison_requirements = list(ai_payload.get("ab_comparison_requirements") or [])
    merged.peer_benchmark_requirements = list(ai_payload.get("peer_benchmark_requirements") or [])
    merged.proposed_test = ai_payload.get("proposed_test") or base.proposed_test

    # Unresolved funding-like items stay unresolved (do not silently clear).
    if base.unresolved:
        merged.unresolved.extend(base.unresolved)
    return merged


def interpret_request_with_ai(
    request: MarketingRequest,
    *,
    provider: AIProvider | None = None,
    brief_text: str = "",
    max_repair_attempts: int = 1,
) -> InterpretationResult:
    """Interpret complex NL requests; validated AI payload merges into RequestConstraints."""
    base = interpret_request_constraints(request)
    prov = provider or create_provider()

    prompt = (
        "Extract structured marketing request constraints as JSON.\n"
        f"case_id={request.case_id}\n"
        f"campaign_id={request.campaign_id}\n"
        f"as_of={request.as_of}\n"
        f"budget_usd={request.budget_usd}\n"
        f"objective={request.objective}\n"
        f"success_event={request.success_event}\n"
        f"secondary_metric={request.secondary_metric} {request.secondary_operator} {request.secondary_limit_pct}\n"
        f"outcome_value_usd={request.outcome_value_usd}\n"
        f"incentive_cost_usd={request.incentive_cost_usd}\n"
        f"decision_deadline={request.decision_deadline}\n"
        f"QUESTION:\n{request.question}\n"
        f"BRIEF_EXCERPT:\n{brief_text[:4000]}\n"
    )

    response = prov.generate_json(
        prompt,
        system="You extract constraints. Never invent IDs, dates, or money.",
        schema_hint=SCHEMA_HINT,
        prompt_version=PROMPT_VERSION,
    )

    payload = response.json_data if isinstance(response.json_data, dict) else None
    errors: list[str] = []
    repaired = False

    if payload is None:
        errors.append("AI response was not valid JSON.")
        if max_repair_attempts > 0 and response.mode != "deterministic_fallback":
            repair = prov.generate_json(
                prompt + "\nPrevious response was invalid JSON. Return valid JSON only.",
                system="Return valid JSON only.",
                schema_hint=SCHEMA_HINT,
                prompt_version=PROMPT_VERSION + "-repair",
            )
            if isinstance(repair.json_data, dict):
                payload = repair.json_data
                response = repair
                repaired = True
            else:
                errors.append("Repair attempt still produced invalid JSON.")
                return InterpretationResult(
                    constraints=base,
                    provider_mode=response.mode,
                    raw_payload=None,
                    validation_errors=errors,
                    repaired=repaired,
                    response=response,
                )
        else:
            return InterpretationResult(
                constraints=base,
                provider_mode=response.mode,
                raw_payload=None,
                validation_errors=errors,
                response=response,
            )

    cleaned, val_errors = validate_extracted_payload(payload, request, brief_text=brief_text)
    errors.extend(val_errors)
    merged = merge_constraints_conservatively(base, cleaned)

    # Attach AI-only extension fields onto merged constraints.
    merged.creative_observation_requirements = list(cleaned.get("creative_observation_requirements") or [])
    merged.ab_comparison_requirements = list(cleaned.get("ab_comparison_requirements") or [])
    merged.peer_benchmark_requirements = list(cleaned.get("peer_benchmark_requirements") or [])
    merged.proposed_test = cleaned.get("proposed_test")

    # Conservative: unresolved AI funding constraints remain unresolved.
    if cleaned.get("unresolved"):
        for item in cleaned["unresolved"]:
            if isinstance(item, dict):
                merged.unresolved.append(
                    StructuredConstraint(
                        kind=item.get("kind", "other"),
                        description=item.get("description", "Unresolved AI constraint"),
                        resolved=False,
                        source="external",
                        confidence=float(item.get("confidence", 0.3)),
                    )
                )

    return InterpretationResult(
        constraints=merged,
        provider_mode=response.mode,
        raw_payload=cleaned,
        validation_errors=errors,
        repaired=repaired,
        response=response,
    )

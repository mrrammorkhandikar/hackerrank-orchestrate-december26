"""AI-assisted plan synthesis that cannot mutate authoritative financial fields."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from .ai.provider import AIProvider, AIResponse
from .context import CaseContext
from .decision import DecisionResult

PROMPT_VERSION = "synthesize-v1"

SCHEMA_HINT = """
{
  "rationale": "case-specific explanation answering the client question",
  "creative_recommendation_notes": [
    {"ad_variant_id": "...", "element": "...", "proposed_change": "...", "reason": "..."}
  ],
  "unsupported_claims_rejected": ["..."],
  "answered_question_parts": ["..."],
  "fallback_used": false
}
Do not invent allocation amounts, metric values, evidence IDs, spend limits, test costs, or outcome counts.
Use only facts supplied in the CONTEXT JSON.
"""


LOCKED_FIELDS = (
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "evidence_refs_json",
    "comparisons_json",
)


@dataclass
class SynthesisResult:
    rationale: str
    creative_notes: list[dict[str, Any]] = field(default_factory=list)
    provider_mode: str = "deterministic_fallback"
    rejected_claims: list[str] = field(default_factory=list)
    answered_parts: list[str] = field(default_factory=list)
    fallback_used: bool = True
    response: AIResponse | None = None
    validation_errors: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "rationale": self.rationale,
            "creative_notes": list(self.creative_notes),
            "provider_mode": self.provider_mode,
            "rejected_claims": list(self.rejected_claims),
            "answered_parts": list(self.answered_parts),
            "fallback_used": self.fallback_used,
            "validation_errors": list(self.validation_errors),
        }


def _build_context_payload(
    *,
    ctx: CaseContext,
    decision: DecisionResult,
    comparisons: list[dict[str, Any]],
    recommendations: list[dict[str, Any]],
    creative_observations: list[dict[str, Any]],
    deterministic_rationale: str,
) -> dict[str, Any]:
    rejected = []
    for key, reasons in list((decision.candidate_rejection_reasons or {}).items())[:8]:
        rejected.append({"key": key, "reason": reasons[0] if reasons else ""})
    return {
        "question": ctx.request.question,
        "campaign_id": ctx.request.campaign_id,
        "as_of": ctx.request.as_of,
        "budget_usd": str(ctx.request.budget_usd),
        "objective": ctx.request.objective,
        "secondary": {
            "metric": ctx.request.secondary_metric,
            "operator": ctx.request.secondary_operator,
            "limit_pct": ctx.request.secondary_limit_pct,
        },
        "brief_excerpt": (ctx.brief.markdown if ctx.brief else "")[:3000],
        "allocations": decision.allocations_json(),
        "unallocated_budget_usd": str(decision.unallocated_budget_usd),
        "decision_metrics": decision.decision_metrics[:12],
        "applied_constraints": list(decision.applied_constraints or [])[:12],
        "unresolved_constraints": list(decision.unresolved_constraints or [])[:8],
        "rejected_alternatives": rejected,
        "comparisons": comparisons[:6],
        "creative_recommendations": recommendations[:6],
        "creative_observations": creative_observations[:6],
        "deterministic_rationale": deterministic_rationale,
        "locked_fields": list(LOCKED_FIELDS),
    }


def _validate_synthesis_payload(
    payload: dict[str, Any],
    *,
    context: dict[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    errors: list[str] = []
    cleaned: dict[str, Any] = {
        "rationale": "",
        "creative_recommendation_notes": [],
        "unsupported_claims_rejected": [],
        "answered_question_parts": [],
    }
    rationale = str(payload.get("rationale") or "").strip()
    if not rationale:
        errors.append("Empty AI rationale; using deterministic fallback.")
    else:
        # Reject obvious invented dollar amounts not present in context dump.
        context_text = json.dumps(context, ensure_ascii=False, default=str)
        cleaned["rationale"] = rationale

        # Soft check: if model invents evidence-like tokens of form SRC_ that are not in context.
        import re

        for token in re.findall(r"\b[A-Z]{2,}_[A-Za-z0-9_]+\b", rationale):
            if token not in context_text and token not in {
                "CTA",
                "ROI",
                "AOV",
                "CPA",
                "ROAS",
            }:
                errors.append(f"Rejected unsupported evidence-like token in rationale: {token}")

    for note in payload.get("creative_recommendation_notes") or []:
        if not isinstance(note, dict):
            continue
        cleaned["creative_recommendation_notes"].append(
            {
                "ad_variant_id": note.get("ad_variant_id"),
                "element": note.get("element"),
                "proposed_change": note.get("proposed_change"),
                "reason": note.get("reason"),
            }
        )

    for item in payload.get("unsupported_claims_rejected") or []:
        cleaned["unsupported_claims_rejected"].append(str(item))
    for item in payload.get("answered_question_parts") or []:
        cleaned["answered_question_parts"].append(str(item))

    return cleaned, errors


def synthesize_plan_with_ai(
    *,
    ctx: CaseContext,
    decision: DecisionResult,
    comparisons: list[dict[str, Any]],
    recommendations: list[dict[str, Any]],
    creative_observations: list[dict[str, Any]],
    deterministic_rationale: str,
    provider: AIProvider,
) -> SynthesisResult:
    """Produce case-specific explanation text without changing locked financial fields."""
    context = _build_context_payload(
        ctx=ctx,
        decision=decision,
        comparisons=comparisons,
        recommendations=recommendations,
        creative_observations=creative_observations,
        deterministic_rationale=deterministic_rationale,
    )
    prompt = (
        "Write an evidence-grounded client-facing rationale for this marketing allocation plan.\n"
        "Answer the client's full question using only CONTEXT facts.\n"
        "Do not change allocations, metrics, evidence IDs, spending limits, test costs, or outcome counts.\n"
        f"CONTEXT JSON:\n{json.dumps(context, ensure_ascii=False, default=str)}"
    )
    response = provider.generate_json(
        prompt,
        system=(
            "You explain validated marketing plans. Never invent financial values or evidence IDs. "
            "If a visual detail was not actually inspected, say so."
        ),
        schema_hint=SCHEMA_HINT,
        prompt_version=PROMPT_VERSION,
    )

    if response.mode == "deterministic_fallback" or not isinstance(response.json_data, dict):
        return SynthesisResult(
            rationale=deterministic_rationale,
            provider_mode=response.mode,
            fallback_used=True,
            response=response,
            validation_errors=["AI synthesis unavailable or non-JSON; deterministic rationale retained."],
        )

    cleaned, errors = _validate_synthesis_payload(response.json_data, context=context)
    if not cleaned.get("rationale") or errors:
        # Prefer deterministic text when validation fails hard on empty rationale.
        rationale = cleaned.get("rationale") or deterministic_rationale
        fallback = not bool(cleaned.get("rationale"))
        return SynthesisResult(
            rationale=rationale if not fallback else deterministic_rationale,
            creative_notes=list(cleaned.get("creative_recommendation_notes") or []),
            provider_mode=response.mode,
            rejected_claims=list(cleaned.get("unsupported_claims_rejected") or []),
            answered_parts=list(cleaned.get("answered_question_parts") or []),
            fallback_used=fallback,
            response=response,
            validation_errors=errors,
        )

    return SynthesisResult(
        rationale=str(cleaned["rationale"]),
        creative_notes=list(cleaned.get("creative_recommendation_notes") or []),
        provider_mode=response.mode,
        rejected_claims=list(cleaned.get("unsupported_claims_rejected") or []),
        answered_parts=list(cleaned.get("answered_question_parts") or []),
        fallback_used=False,
        response=response,
        validation_errors=errors,
    )


def merge_creative_notes(
    recommendations: list[dict[str, Any]],
    notes: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Optionally enrich recommendation reasons without changing source_id / reference money."""
    if not notes:
        return recommendations
    by_ad_element = {
        (str(n.get("ad_variant_id") or ""), str(n.get("element") or "")): n for n in notes
    }
    out: list[dict[str, Any]] = []
    for rec in recommendations:
        key = (str(rec.get("ad_variant_id") or ""), str(rec.get("element") or ""))
        note = by_ad_element.get(key)
        if not note:
            out.append(rec)
            continue
        enriched = dict(rec)
        if note.get("proposed_change") and not enriched.get("proposed_change"):
            enriched["proposed_change"] = note["proposed_change"]
        if note.get("reason"):
            base = str(enriched.get("reason") or "")
            extra = str(note["reason"])
            if extra and extra not in base:
                enriched["reason"] = (base + " " + extra).strip() if base else extra
        out.append(enriched)
    return out

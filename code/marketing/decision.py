"""Campaign decision engine: evidence → constraints → candidates → allocation."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from .aggregate import AdScopeEvidence, collect_case_evidence
from .constraints import RequestConstraints, interpret_request_constraints
from .context import CaseContext, build_case_context
from .evidence import EvidenceStore
from .optimize import (
    AllocationLine,
    OptimizationResult,
    optimize_budget,
    validate_allocation_feasibility,
)
from .paths import DatasetPaths
from .validate import AllocationValidationResult, validate_allocation_record


@dataclass
class DecisionResult:
    case_id: str
    allocations: list[AllocationLine] = field(default_factory=list)
    unallocated_budget_usd: Decimal = Decimal("0")
    decision_metrics: list[dict[str, Any]] = field(default_factory=list)
    candidate_rejection_reasons: dict[str, list[str]] = field(default_factory=dict)
    evidence_refs: list[dict[str, str]] = field(default_factory=list)
    objective_calculation: dict[str, Any] = field(default_factory=dict)
    applied_constraints: list[dict[str, Any]] = field(default_factory=list)
    unresolved_constraints: list[dict[str, Any]] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)
    rationale: str = ""
    validation_results: list[str] = field(default_factory=list)
    candidates: list[AdScopeEvidence] = field(default_factory=list, repr=False)
    optimization: OptimizationResult | None = None
    constraints: RequestConstraints | None = None

    def allocations_json(self) -> list[dict[str, Any]]:
        return [a.as_output() for a in self.allocations]

    def as_output_record(self) -> dict[str, Any]:
        """Shape compatible with output.csv allocation columns (Phase 3 subset)."""
        return {
            "case_id": self.case_id,
            "allocations_json": self.allocations_json(),
            "unallocated_budget_usd": float(self.unallocated_budget_usd)
            if self.unallocated_budget_usd != self.unallocated_budget_usd.to_integral_value()
            else int(self.unallocated_budget_usd),
            "decision_metrics_json": self.decision_metrics,
            "creative_recommendations_json": [],
            "comparisons_json": [],
            "evidence_refs_json": self.evidence_refs,
            "rationale": self.rationale,
        }

    def as_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "allocations": self.allocations_json(),
            "unallocated_budget_usd": str(self.unallocated_budget_usd),
            "decision_metrics": self.decision_metrics,
            "candidate_rejection_reasons": self.candidate_rejection_reasons,
            "evidence_refs": self.evidence_refs,
            "objective_calculation": self.objective_calculation,
            "applied_constraints": self.applied_constraints,
            "unresolved_constraints": self.unresolved_constraints,
            "assumptions": self.assumptions,
            "rationale": self.rationale,
            "validation_results": self.validation_results,
        }


def _build_rationale(
    ctx: CaseContext,
    result: DecisionResult,
    supported: list[AdScopeEvidence],
) -> str:
    req = ctx.request
    parts: list[str] = []
    parts.append(
        f"Objective={req.objective}; budget=${req.budget_usd}; "
        f"secondary {req.secondary_metric} {req.secondary_operator} {req.secondary_limit_pct}%."
    )
    if result.allocations:
        funded = ", ".join(
            f"{a.ad_id}@{a.scope_id}=${a.allocation_usd}" for a in result.allocations
        )
        parts.append(f"Funded {funded}.")
    else:
        parts.append("No rollout allocations; budget left unallocated.")
    parts.append(f"Unallocated ${result.unallocated_budget_usd}.")
    if supported:
        parts.append(f"{len(supported)} supported candidate(s) after evidence filters.")
    rejected = sum(len(v) for v in result.candidate_rejection_reasons.values())
    if rejected:
        parts.append("Rejected candidates retained with reasons for audit.")
    parts.append(
        "Creative recommendations and A/B synthesis deferred to Phase 4; "
        "historical metrics labeled from as_of-cutoff evidence only."
    )
    return " ".join(parts)


def decide_for_context(
    ctx: CaseContext,
    evidence: EvidenceStore,
    *,
    external_constraints: dict[str, Any] | None = None,
    strategy: str = "auto",
) -> DecisionResult:
    request = ctx.request
    constraints = interpret_request_constraints(request, external=external_constraints)

    summaries = collect_case_evidence(
        ctx,
        evidence,
        allow_partial_window=constraints.allow_partial_window,
        allow_projected=constraints.allow_projected,
    )

    # Apply hold globally.
    if constraints.hold_all_funding:
        for s in summaries:
            if s.classification == "supported":
                s.classification = "hold"
                s.exclusion_reasons = ["Request holds funding / zero budget."]

    # Re-classify net-value negatives if required.
    if constraints.require_positive_contribution:
        for s in summaries:
            if s.classification != "supported":
                continue
            if s.net_value is None or s.net_value.value is None or s.net_value.value <= 0:
                s.classification = "insufficient_evidence"
                s.exclusion_reasons = [
                    "Net contribution is missing or not positive; funding withheld."
                ]

    supported = [s for s in summaries if s.classification == "supported"]
    if constraints.exclusive_booking_packages:
        from .optimize import resolve_exclusive_package_scopes

        resolve_exclusive_package_scopes(constraints, ctx.scopes)
    opt = optimize_budget(summaries, request, constraints, strategy=strategy)  # type: ignore[arg-type]

    rejection: dict[str, list[str]] = {}
    for s in summaries:
        if s.classification == "supported":
            continue
        key = f"{s.ad_id}@{s.scope_id}"
        reasons = list(s.exclusion_reasons) or [s.classification]
        rejection[key] = reasons

    # Decision metrics: include all summaries that affect the decision
    # (supported + notable rejects with confirmed metrics), stable order.
    metrics: list[dict[str, Any]] = []
    for s in summaries:
        if not s.delivery_ids:
            continue
        metrics.append(s.decision_metric_entry(request))

    # Evidence refs from funded + key rejects.
    refs: list[dict[str, str]] = []
    funded_keys = {(a.ad_id, a.scope_id) for a in opt.allocations}
    for s in summaries:
        if (s.ad_id, s.scope_id) in funded_keys or s.classification != "supported":
            for eid in s.evidence_ids[:8]:
                detail = f"{s.ad_id}@{s.scope_id} ({s.classification})"
                refs.append({"source_id": eid, "detail": detail})

    # Deduplicate refs by source_id preserving order.
    seen_refs: set[str] = set()
    uniq_refs: list[dict[str, str]] = []
    for ref in refs:
        if ref["source_id"] in seen_refs:
            continue
        seen_refs.add(ref["source_id"])
        uniq_refs.append(ref)

    assumptions = [
        "Pooled numerators/denominators across compatible deliveries; rates not averaged.",
        "Latest confirmed snapshot kept per delivery when successive reports exist.",
        "Future-dated reports after as_of excluded from booking decisions.",
        "Proposed A/B test costs do not reduce unallocated_budget_usd.",
        "Creative and comparison synthesis not produced in Phase 3.",
    ]
    if constraints.allow_partial_window:
        assumptions.append("Partial-window analysis permitted by request constraints.")
    if constraints.allow_projected:
        assumptions.append("Projected metrics permitted by request constraints.")

    objective_calc = {
        "objective": request.objective,
        "method": opt.method,
        "objective_score": str(opt.objective_score) if opt.objective_score is not None else None,
        "notes": list(opt.notes),
        "supported_candidate_count": len(supported),
        "label": "historical_metrics_and_forecast_separately",
    }

    result = DecisionResult(
        case_id=request.case_id,
        allocations=list(opt.allocations),
        unallocated_budget_usd=opt.unallocated_budget_usd,
        decision_metrics=metrics,
        candidate_rejection_reasons=rejection,
        evidence_refs=uniq_refs,
        objective_calculation=objective_calc,
        applied_constraints=[c for c in constraints.as_dict()["items"] if c.get("resolved")],
        unresolved_constraints=constraints.as_dict()["unresolved"],
        assumptions=assumptions,
        candidates=summaries,
        optimization=opt,
        constraints=constraints,
    )
    result.rationale = _build_rationale(ctx, result, supported)

    feasibility = validate_allocation_feasibility(opt.allocations, summaries, request)
    result.validation_results = feasibility
    return result


def decide_case(
    case_id: str,
    *,
    paths: DatasetPaths | None = None,
    evidence: EvidenceStore | None = None,
    prefer_sample: bool = True,
    external_constraints: dict[str, Any] | None = None,
    strategy: str = "auto",
) -> DecisionResult:
    dataset = paths or DatasetPaths.from_repo_root()
    owns = evidence is None
    store = evidence or EvidenceStore.open(dataset)
    try:
        ctx = build_case_context(
            case_id, paths=dataset, evidence=store, prefer_sample=prefer_sample
        )
        return decide_for_context(
            ctx,
            store,
            external_constraints=external_constraints,
            strategy=strategy,
        )
    finally:
        if owns:
            store.close()


def validate_decision_against_request(
    decision: DecisionResult,
    *,
    evidence: EvidenceStore,
    prefer_sample: bool = True,
    paths: DatasetPaths | None = None,
) -> AllocationValidationResult:
    dataset = paths or DatasetPaths.from_repo_root()
    ctx = build_case_context(
        decision.case_id, paths=dataset, evidence=evidence, prefer_sample=prefer_sample
    )
    record = {
        "case_id": decision.case_id,
        "allocations_json": decision.allocations_json(),
        "unallocated_budget_usd": str(decision.unallocated_budget_usd),
        "decision_metrics_json": decision.decision_metrics,
        "creative_recommendations_json": [],
        "comparisons_json": [],
        "evidence_refs_json": decision.evidence_refs,
        "rationale": decision.rationale,
    }
    return validate_allocation_record(record, request=ctx.request, evidence=evidence)

"""Sample replay harness: run decision engine vs official sample outputs."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from .decision import DecisionResult, decide_case
from .evidence import EvidenceStore
from .paths import DatasetPaths
from .requests_loader import load_sample_requests


def _dec(value: Any) -> Decimal:
    return Decimal(str(value))


def _alloc_key(item: dict[str, Any]) -> tuple[str, str, Decimal]:
    ad = str(item.get("ad_variant_id") or item.get("ad_id"))
    scope = item.get("scope")
    if isinstance(scope, dict):
        sid = str(scope.get("scope_id"))
    else:
        sid = str(item.get("scope_id"))
    return ad, sid, _dec(item.get("allocation_usd"))


def _alloc_set(items: list[dict[str, Any]]) -> set[tuple[str, str, Decimal]]:
    return {_alloc_key(i) for i in items}


def _pair_set(items: list[dict[str, Any]]) -> set[tuple[str, str]]:
    return {(a, s) for a, s, _ in (_alloc_key(i) for i in items)}


@dataclass
class CaseReplayComparison:
    case_id: str
    success: bool
    error: str | None = None
    exact_allocation_match: bool = False
    alternative_valid: bool = False
    incorrect_allocation: bool = False
    budget_violation: bool = False
    eligibility_violation: bool = False
    secondary_violation: bool = False
    metric_mismatch: bool = False
    unresolved_constraints: list[str] = field(default_factory=list)
    categories: list[str] = field(default_factory=list)
    details: dict[str, Any] = field(default_factory=dict)
    generated: DecisionResult | None = None
    gold_allocations: list[dict[str, Any]] = field(default_factory=list)


def load_sample_outputs(paths: DatasetPaths | None = None) -> dict[str, dict[str, str]]:
    dataset = paths or DatasetPaths.from_repo_root()
    with dataset.sample_output_csv.open(encoding="utf-8", newline="") as fh:
        return {row["case_id"]: row for row in csv.DictReader(fh)}


def compare_decision_to_gold(
    decision: DecisionResult,
    gold_row: dict[str, str],
    *,
    feasibility_errors: list[str] | None = None,
) -> CaseReplayComparison:
    gold_alloc = json.loads(gold_row["allocations_json"])
    gold_unalloc = _dec(gold_row["unallocated_budget_usd"])
    gen_alloc = decision.allocations_json()
    gen_unalloc = decision.unallocated_budget_usd

    cmp = CaseReplayComparison(
        case_id=decision.case_id,
        success=True,
        generated=decision,
        gold_allocations=gold_alloc,
    )
    cmp.unresolved_constraints = [
        c.get("description", "") for c in decision.unresolved_constraints
    ]

    gen_set = _alloc_set(gen_alloc)
    gold_set = _alloc_set(gold_alloc)
    cmp.exact_allocation_match = gen_set == gold_set and gen_unalloc == gold_unalloc

    feasibility_errors = feasibility_errors or decision.validation_results
    if feasibility_errors:
        cmp.budget_violation = any("budget" in e.lower() for e in feasibility_errors)
        cmp.eligibility_violation = any(
            "ineligible" in e.lower() or "peer" in e.lower() for e in feasibility_errors
        )
        cmp.secondary_violation = any("secondary" in e.lower() for e in feasibility_errors)

    if cmp.exact_allocation_match:
        cmp.categories.append("exact_allocation_match")
    else:
        # Alternative validity: same pairs optional; must be feasible and not worse objective.
        if feasibility_errors:
            cmp.incorrect_allocation = True
            cmp.categories.append("incorrect_allocation")
            cmp.details["feasibility_errors"] = feasibility_errors
        else:
            # Demonstrate alternative validity only when objective score is defined
            # and allocation is feasible with equal/better score vs gold reconstruction.
            gold_pairs = _pair_set(gold_alloc)
            gen_pairs = _pair_set(gen_alloc)
            cmp.details["gold_pairs"] = sorted(gold_pairs)
            cmp.details["gen_pairs"] = sorted(gen_pairs)
            cmp.details["gold_alloc"] = gold_alloc
            cmp.details["gen_alloc"] = gen_alloc
            cmp.details["gold_unalloc"] = str(gold_unalloc)
            cmp.details["gen_unalloc"] = str(gen_unalloc)

            # Without gold objective score recomputation here, only mark alternative_valid
            # when pairs+amounts differ but pairs match and amounts are feasible under caps
            # with identical unallocated — still require explicit demonstration.
            if gen_pairs == gold_pairs and gen_unalloc == gold_unalloc and gen_set != gold_set:
                # Same placements different amounts — treat as incorrect unless proven.
                cmp.incorrect_allocation = True
                cmp.categories.append("amount_mismatch")
            elif not gen_alloc and not gold_alloc and gen_unalloc == gold_unalloc:
                cmp.exact_allocation_match = True
                cmp.categories.append("exact_allocation_match")
            else:
                # Feasible but different plan — mark as alternative only if objective notes say so.
                opt = decision.optimization
                if opt and opt.feasible and not feasibility_errors:
                    cmp.alternative_valid = False  # require explicit proof below
                    cmp.incorrect_allocation = True
                    cmp.categories.append("allocation_mismatch")
                else:
                    cmp.incorrect_allocation = True
                    cmp.categories.append("incorrect_allocation")

    # Metric comparison (soft): funded rows' meets_limit should not be false.
    gold_metrics = json.loads(gold_row.get("decision_metrics_json") or "[]")
    gen_metrics = decision.decision_metrics
    cmp.details["gold_metric_count"] = len(gold_metrics)
    cmp.details["gen_metric_count"] = len(gen_metrics)

    funded = {(a.ad_id, a.scope_id) for a in decision.allocations}
    for m in gen_metrics:
        ad = m.get("ad_variant_id")
        sid = (m.get("scope") or {}).get("scope_id")
        if (ad, sid) not in funded:
            continue
        sec = m.get("secondary") or {}
        if sec.get("meets_limit") is False:
            cmp.secondary_violation = True
            cmp.categories.append("secondary_constraint_violation")

    # Compare primary/secondary values for overlapping ad-scope keys when both confirmed.
    # Also flag required gold metric entries that are missing from the generated plan.
    gold_by = {
        (m.get("ad_variant_id"), (m.get("scope") or {}).get("scope_id")): m for m in gold_metrics
    }
    gen_by = {
        (m.get("ad_variant_id"), (m.get("scope") or {}).get("scope_id")): m for m in gen_metrics
    }
    missing_required_metrics: list[str] = []
    for key, g in gold_by.items():
        # Required when gold lists a funded placement metric or any confirmed primary.
        gold_is_funded = key in {(a, s) for a, s, _ in (_alloc_key(i) for i in gold_alloc)}
        gp = g.get("primary") or {}
        if gold_is_funded or gp.get("status") == "confirmed":
            if key not in gen_by:
                missing_required_metrics.append(f"{key[0]}@{key[1]}")
                cmp.metric_mismatch = True
    cmp.details["missing_required_metrics"] = missing_required_metrics

    for m in gen_metrics:
        key = (m.get("ad_variant_id"), (m.get("scope") or {}).get("scope_id"))
        g = gold_by.get(key)
        if not g:
            continue
        gp = g.get("primary") or {}
        mp = m.get("primary") or {}
        if gp.get("status") == "confirmed" and mp.get("status") == "confirmed":
            if gp.get("value") is not None and mp.get("value") is not None:
                if abs(float(gp["value"]) - float(mp["value"])) > 0.05:
                    cmp.metric_mismatch = True
        gs = g.get("secondary") or {}
        ms = m.get("secondary") or {}
        if gs.get("status") == "confirmed" and ms.get("status") == "confirmed":
            if gs.get("value") is not None and ms.get("value") is not None:
                if abs(float(gs["value"]) - float(ms["value"])) > 0.05:
                    cmp.metric_mismatch = True
            if gs.get("meets_limit") != ms.get("meets_limit"):
                cmp.metric_mismatch = True
    if cmp.metric_mismatch:
        cmp.categories.append("metric_reconstruction_mismatch")
    if missing_required_metrics:
        cmp.categories.append("missing_required_metric_entries")

    if cmp.unresolved_constraints:
        cmp.categories.append("unresolved_request_constraints")

    cmp.categories = sorted(set(cmp.categories))
    return cmp


def prove_alternative_validity(
    decision: DecisionResult,
    gold_row: dict[str, str],
) -> bool:
    """Return True only when generated plan is feasible and objective-competitive vs gold.

    Rebuilds gold lines into the same OptimizationResult scoring function.
    Empty plans never count as valid alternatives to a non-empty gold plan.
    """
    from .optimize import AllocationLine, _objective_score

    if decision.validation_results:
        return False
    gold_alloc = json.loads(gold_row["allocations_json"])
    gold_lines = [
        AllocationLine(
            ad_id=str(i.get("ad_variant_id")),
            scope_id=str((i.get("scope") or {}).get("scope_id")),
            allocation_usd=_dec(i.get("allocation_usd")),
        )
        for i in gold_alloc
    ]
    if gold_lines and not decision.allocations:
        return False
    if not gold_lines and decision.allocations:
        # Funding when gold held budget requires stronger justification than score alone.
        return False

    # Gold pairs must all be supported in our candidate set.
    supported = {
        (c.ad_id, c.scope_id)
        for c in decision.candidates
        if c.classification == "supported"
    }
    for ln in gold_lines:
        if (ln.ad_id, ln.scope_id) not in supported and ln.allocation_usd > 0:
            # Gold funded something we marked unsupported — cannot claim parity.
            return False

    objective = (decision.objective_calculation or {}).get("objective")
    if objective is None:
        return False

    class _Req:
        pass

    req = _Req()
    req.objective = objective
    req.outcome_value_usd = None
    req.incentive_cost_usd = None

    gen_score = _objective_score(decision.allocations, decision.candidates, req)  # type: ignore[arg-type]
    gold_score = _objective_score(gold_lines, decision.candidates, req)  # type: ignore[arg-type]
    # Also require not leaving more money idle than gold when both fund supported ads.
    gen_total = sum((ln.allocation_usd for ln in decision.allocations), Decimal("0"))
    gold_total = sum((ln.allocation_usd for ln in gold_lines), Decimal("0"))
    if gen_total + Decimal("0.01") < gold_total and gen_score < gold_score + Decimal("1"):
        return False
    return gen_score >= gold_score and not decision.validation_results


def replay_case(
    case_id: str,
    *,
    paths: DatasetPaths | None = None,
    evidence: EvidenceStore | None = None,
    gold: dict[str, dict[str, str]] | None = None,
) -> CaseReplayComparison:
    dataset = paths or DatasetPaths.from_repo_root()
    gold_map = gold or load_sample_outputs(dataset)
    if case_id not in gold_map:
        return CaseReplayComparison(
            case_id=case_id,
            success=False,
            error=f"No sample gold output for {case_id}",
            categories=["runtime_failure"],
        )
    try:
        decision = decide_case(case_id, paths=dataset, evidence=evidence, prefer_sample=True)
        cmp = compare_decision_to_gold(decision, gold_map[case_id])
        if cmp.incorrect_allocation and not cmp.exact_allocation_match:
            if prove_alternative_validity(decision, gold_map[case_id]):
                cmp.alternative_valid = True
                cmp.incorrect_allocation = False
                cmp.categories = [
                    c for c in cmp.categories if c not in ("incorrect_allocation", "allocation_mismatch")
                ]
                cmp.categories.append("alternative_valid_allocation")
                cmp.categories = sorted(set(cmp.categories))
        return cmp
    except Exception as exc:  # noqa: BLE001 — harness must capture failures
        return CaseReplayComparison(
            case_id=case_id,
            success=False,
            error=f"{type(exc).__name__}: {exc}",
            categories=["runtime_failure"],
        )


def replay_all_samples(
    *,
    paths: DatasetPaths | None = None,
) -> list[CaseReplayComparison]:
    dataset = paths or DatasetPaths.from_repo_root()
    requests = load_sample_requests(dataset)
    gold = load_sample_outputs(dataset)
    results: list[CaseReplayComparison] = []
    with EvidenceStore.open(dataset) as store:
        for req in requests:
            results.append(replay_case(req.case_id, paths=dataset, evidence=store, gold=gold))
    return results


def format_case_report(cmp: CaseReplayComparison, *, verbose: bool = True) -> str:
    lines = [
        f"case_id={cmp.case_id} success={cmp.success} exact={cmp.exact_allocation_match} "
        f"alt_valid={cmp.alternative_valid} incorrect={cmp.incorrect_allocation}"
    ]
    if cmp.error:
        lines.append(f"  ERROR: {cmp.error}")
    if cmp.categories:
        lines.append(f"  categories: {', '.join(cmp.categories)}")
    if verbose and cmp.generated is not None:
        lines.append(f"  gen_alloc: {cmp.generated.allocations_json()}")
        lines.append(f"  gen_unalloc: {cmp.generated.unallocated_budget_usd}")
        lines.append(f"  gold_alloc: {cmp.gold_allocations}")
        if cmp.details.get("gold_unalloc"):
            lines.append(f"  gold_unalloc: {cmp.details['gold_unalloc']}")
        supported = [c for c in cmp.generated.candidates if c.classification == "supported"]
        lines.append(f"  supported: {[(c.ad_id, c.scope_id, c.primary.value if c.primary else None) for c in supported]}")
        rejected = list(cmp.generated.candidate_rejection_reasons.items())[:8]
        if rejected:
            lines.append(f"  rejected_sample: {rejected}")
    return "\n".join(lines)


def summarize_replay(results: list[CaseReplayComparison]) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "total": len(results),
        "successful_executions": sum(1 for r in results if r.success),
        "runtime_failures": [r.case_id for r in results if not r.success],
        "exact_allocation_matches": [r.case_id for r in results if r.exact_allocation_match],
        "alternative_valid": [r.case_id for r in results if r.alternative_valid],
        "incorrect_allocations": [r.case_id for r in results if r.incorrect_allocation],
        "budget_violations": [r.case_id for r in results if r.budget_violation],
        "eligibility_violations": [r.case_id for r in results if r.eligibility_violation],
        "secondary_violations": [r.case_id for r in results if r.secondary_violation],
        "metric_mismatches": [r.case_id for r in results if r.metric_mismatch],
        "unresolved_constraints": {
            r.case_id: r.unresolved_constraints for r in results if r.unresolved_constraints
        },
        "failures_by_case": {},
    }
    for r in results:
        if r.exact_allocation_match and r.success:
            continue
        summary["failures_by_case"][r.case_id] = {
            "error": r.error,
            "categories": r.categories,
            "details": {
                k: r.details[k]
                for k in ("gen_alloc", "gold_alloc", "gen_unalloc", "gold_unalloc", "feasibility_errors")
                if k in r.details
            },
        }
        if r.generated is not None and "gen_alloc" not in summary["failures_by_case"][r.case_id]["details"]:
            summary["failures_by_case"][r.case_id]["details"]["gen_alloc"] = r.generated.allocations_json()
            summary["failures_by_case"][r.case_id]["details"]["gen_unalloc"] = str(
                r.generated.unallocated_budget_usd
            )
            summary["failures_by_case"][r.case_id]["details"]["gold_alloc"] = r.gold_allocations
    return summary

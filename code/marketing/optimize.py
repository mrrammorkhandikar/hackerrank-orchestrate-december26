"""Budget allocation engine for supported campaign objectives."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from itertools import product
from typing import Any, Literal, Sequence

from .aggregate import AdScopeEvidence
from .constraints import RequestConstraints
from .models import MarketingRequest

MONEY = Decimal("0.01")
ZERO = Decimal("0")


@dataclass(frozen=True)
class AllocationLine:
    ad_id: str
    scope_id: str
    allocation_usd: Decimal

    def as_output(self) -> dict[str, Any]:
        # Emit integers when whole dollars to match sample style; keep floats otherwise.
        amount: int | float
        if self.allocation_usd == self.allocation_usd.to_integral_value():
            amount = int(self.allocation_usd)
        else:
            amount = float(self.allocation_usd)
        return {
            "ad_variant_id": self.ad_id,
            "scope": {"scope_id": self.scope_id},
            "allocation_usd": amount,
        }


@dataclass
class OptimizationResult:
    allocations: list[AllocationLine] = field(default_factory=list)
    unallocated_budget_usd: Decimal = ZERO
    objective_score: Decimal | None = None
    method: str = "greedy"
    notes: list[str] = field(default_factory=list)
    feasible: bool = True

    def total_allocated(self) -> Decimal:
        return sum((a.allocation_usd for a in self.allocations), ZERO)


def _money(value: Decimal) -> Decimal:
    return value.quantize(MONEY, rounding=ROUND_HALF_UP)


def _rank_key(summary: AdScopeEvidence, request: MarketingRequest) -> tuple:
    """Sort key: lower is better for cost; higher objectives use negated scores."""
    primary = summary.primary
    if request.objective == "cost_per_outcome":
        cpa = primary.value if primary and primary.value is not None else Decimal("Infinity")
        return (cpa, summary.ad_id, summary.scope_id)
    if request.objective == "max_confirmed_outcomes":
        # Prefer higher historical outcomes-per-dollar, then higher outcomes.
        rate = summary.estimated_outcomes_per_usd or ZERO
        outcomes = summary.qualifying_outcomes or ZERO
        return (-rate, -outcomes, summary.ad_id, summary.scope_id)
    # net_value: maximize contribution per historical dollar.
    if summary.historical_spend_usd > 0 and summary.net_value and summary.net_value.value is not None:
        per_dollar = summary.net_value.value / summary.historical_spend_usd
    elif summary.estimated_outcomes_per_usd is not None and request.outcome_value_usd is not None:
        incentive = request.incentive_cost_usd or ZERO
        per_dollar = summary.estimated_outcomes_per_usd * (request.outcome_value_usd - incentive) - Decimal("1")
    else:
        per_dollar = Decimal("-Infinity")
    return (-per_dollar, summary.ad_id, summary.scope_id)


def _candidate_cap(summary: AdScopeEvidence, scope_remaining: Decimal | None) -> Decimal:
    caps: list[Decimal] = []
    if scope_remaining is not None:
        caps.append(scope_remaining)
    if summary.ad_max_spend_usd is not None:
        caps.append(summary.ad_max_spend_usd)
    if not caps:
        return Decimal("Infinity")
    return min(caps)


def _passes_positive_contribution(
    summary: AdScopeEvidence,
    request: MarketingRequest,
    constraints: RequestConstraints,
) -> bool:
    if not constraints.require_positive_contribution:
        return True
    if request.objective != "net_value" and request.outcome_value_usd is None:
        return True
    # Historical net contribution must be strictly positive to fund.
    if summary.net_value is None or summary.net_value.value is None:
        return False
    return summary.net_value.value > 0


def _quantize_increment(amount: Decimal, increment: Decimal | None) -> Decimal:
    if increment is None or increment <= 0:
        return _money(amount)
    # Round down to whole increments.
    units = (amount / increment).to_integral_value(rounding=ROUND_DOWN)
    return _money(units * increment)


def _shared_cap_remaining(
    constraints: RequestConstraints,
    *,
    ad_id: str,
    scope_id: str,
    spent_by_group: dict[str, Decimal],
) -> Decimal | None:
    """Return the tightest remaining shared-cap headroom for this ad/scope, if any."""
    limits: list[Decimal] = []
    for idx, cap in enumerate(constraints.shared_caps):
        try:
            max_spend = Decimal(str(cap.get("max_spend_usd")))
        except Exception:  # noqa: BLE001
            continue
        scope_ids = set(cap.get("scope_ids") or [])
        ad_ids = set(cap.get("ad_ids") or [])
        applies = False
        if scope_ids and scope_id in scope_ids:
            applies = True
        if ad_ids and ad_id in ad_ids:
            applies = True
        if not scope_ids and not ad_ids:
            # Cap applies to the whole plan when membership is unspecified.
            applies = True
        if not applies:
            continue
        group_key = f"shared-{idx}"
        used = spent_by_group.get(group_key, ZERO)
        limits.append(max(ZERO, max_spend - used))
    if not limits:
        return None
    return min(limits)


def _apply_shared_cap_spend(
    constraints: RequestConstraints,
    *,
    ad_id: str,
    scope_id: str,
    amount: Decimal,
    spent_by_group: dict[str, Decimal],
) -> None:
    for idx, cap in enumerate(constraints.shared_caps):
        scope_ids = set(cap.get("scope_ids") or [])
        ad_ids = set(cap.get("ad_ids") or [])
        applies = False
        if scope_ids and scope_id in scope_ids:
            applies = True
        if ad_ids and ad_id in ad_ids:
            applies = True
        if not scope_ids and not ad_ids:
            applies = True
        if not applies:
            continue
        group_key = f"shared-{idx}"
        spent_by_group[group_key] = spent_by_group.get(group_key, ZERO) + amount


def resolve_exclusive_package_scopes(
    constraints: RequestConstraints,
    scopes: Sequence[dict[str, Any]],
) -> None:
    """Attach scope_id to package legs using region/city hints from case scopes."""
    by_region: dict[str, list[str]] = {}
    for s in scopes:
        sid = str(s.get("scope_id") or "")
        if not sid:
            continue
        for field_name in ("region", "city", "market", "country"):
            val = str(s.get(field_name) or "").strip().lower()
            if val:
                by_region.setdefault(val, []).append(sid)
    for package in constraints.exclusive_booking_packages:
        for leg in package.get("legs") or []:
            if leg.get("scope_id"):
                continue
            hint = str(leg.get("region_hint") or "").strip().lower()
            matches = by_region.get(hint) or []
            if len(matches) == 1:
                leg["scope_id"] = matches[0]
            elif len(matches) > 1:
                # Prefer eligible scopes when annotated.
                eligible = [
                    str(s.get("scope_id"))
                    for s in scopes
                    if str(s.get("scope_id")) in matches and s.get("eligible") in (1, "1", True)
                ]
                if len(eligible) == 1:
                    leg["scope_id"] = eligible[0]
                elif eligible:
                    leg["scope_id"] = eligible[0]
                else:
                    leg["scope_id"] = matches[0]


def _package_secondary_ok(package: dict[str, Any], request: MarketingRequest) -> bool | None:
    uninstalls = Decimal("0")
    installs = Decimal("0")
    have = False
    for leg in package.get("legs") or []:
        if leg.get("projected_uninstalls") is None or leg.get("projected_installs") is None:
            continue
        have = True
        uninstalls += Decimal(str(leg["projected_uninstalls"]))
        installs += Decimal(str(leg["projected_installs"]))
    if not have or installs <= 0:
        return None
    rate = (uninstalls / installs * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    op = request.secondary_operator
    limit = request.secondary_limit_pct
    if op == "<=":
        return rate <= limit
    if op == ">=":
        return rate >= limit
    if op == "<":
        return rate < limit
    if op == ">":
        return rate > limit
    return None


def allocate_exclusive_booking_packages(
    candidates: Sequence[AdScopeEvidence],
    request: MarketingRequest,
    constraints: RequestConstraints,
) -> OptimizationResult:
    """Choose at most one mutually exclusive fixed booking package using projected counts."""
    budget = request.budget_usd
    scope_caps: dict[str, Decimal | None] = {}
    candidate_by_key = {(c.ad_id, c.scope_id): c for c in candidates}
    for c in candidates:
        scope_caps.setdefault(c.scope_id, c.scope_max_spend_usd)

    best: dict[str, Any] | None = None
    best_score = Decimal("-1")
    notes: list[str] = []

    for package in constraints.exclusive_booking_packages:
        legs = list(package.get("legs") or [])
        if not legs:
            continue
        if any(not leg.get("scope_id") or not leg.get("ad_id") for leg in legs):
            notes.append(f"Package {package.get('label')!r} missing resolved ad/scope; skipped.")
            continue
        total_cost = sum((Decimal(str(leg["allocation_usd"])) for leg in legs), ZERO)
        if total_cost > budget:
            notes.append(f"Package {package.get('label')!r} exceeds budget; skipped.")
            continue
        # Scope / ad caps
        feasible = True
        for leg in legs:
            sid = str(leg["scope_id"])
            amount = Decimal(str(leg["allocation_usd"]))
            cap = scope_caps.get(sid)
            if cap is not None and amount > cap:
                feasible = False
                notes.append(f"Package {package.get('label')!r} exceeds scope cap {sid}.")
                break
            cand = candidate_by_key.get((str(leg["ad_id"]), sid))
            if cand is not None and cand.ad_max_spend_usd is not None and amount > cand.ad_max_spend_usd:
                feasible = False
                notes.append(f"Package {package.get('label')!r} exceeds ad cap {leg['ad_id']}.")
                break
            # Prefer eligible scopes; reject ineligible.
            if cand is not None and not cand.eligible:
                feasible = False
                notes.append(f"Package {package.get('label')!r} uses ineligible scope {sid}.")
                break
        if not feasible:
            continue

        sec_ok = _package_secondary_ok(package, request)
        if sec_ok is False:
            notes.append(
                f"Package {package.get('label')!r} fails projected secondary "
                f"{request.secondary_metric} {request.secondary_operator} {request.secondary_limit_pct}."
            )
            continue

        outcomes = sum((Decimal(str(leg.get("projected_outcomes") or 0)) for leg in legs), ZERO)
        if request.objective == "cost_per_outcome":
            score = (outcomes / total_cost) if total_cost > 0 else ZERO
        elif request.objective == "net_value":
            unit = request.outcome_value_usd or ZERO
            incentive = request.incentive_cost_usd or ZERO
            score = outcomes * (unit - incentive) - total_cost
        else:
            score = outcomes

        if score > best_score:
            best_score = score
            best = package

    if best is None:
        return OptimizationResult(
            allocations=[],
            unallocated_budget_usd=_money(request.budget_usd),
            objective_score=ZERO,
            method="exclusive_packages_none_feasible",
            notes=notes or ["No exclusive booking package cleared limits and caps."],
        )

    lines = [
        AllocationLine(
            ad_id=str(leg["ad_id"]),
            scope_id=str(leg["scope_id"]),
            allocation_usd=_money(Decimal(str(leg["allocation_usd"]))),
        )
        for leg in best["legs"]
    ]
    allocated = sum((ln.allocation_usd for ln in lines), ZERO)
    notes.append(f"Selected exclusive booking package {best.get('label')!r}.")
    return OptimizationResult(
        allocations=lines,
        unallocated_budget_usd=_money(request.budget_usd - allocated),
        objective_score=best_score,
        method="exclusive_booking_package",
        notes=notes,
    )


def greedy_allocate(
    candidates: Sequence[AdScopeEvidence],
    request: MarketingRequest,
    constraints: RequestConstraints,
) -> OptimizationResult:
    budget = request.budget_usd
    if constraints.max_total_spend_usd is not None:
        budget = min(budget, constraints.max_total_spend_usd)

    if constraints.hold_all_funding or budget <= 0:
        return OptimizationResult(
            allocations=[],
            unallocated_budget_usd=_money(request.budget_usd),
            objective_score=ZERO,
            method="hold",
            notes=["Funding held; full budget left unallocated."],
        )

    if constraints.exclusive_booking_packages:
        return allocate_exclusive_booking_packages(candidates, request, constraints)

    if constraints.funding_blocked_by_unresolved():
        return OptimizationResult(
            allocations=[],
            unallocated_budget_usd=_money(request.budget_usd),
            objective_score=ZERO,
            method="unresolved_hold",
            notes=[
                "Unresolved funding-like constraints present; "
                "conservatively leaving budget unallocated rather than inventing support."
            ],
        )

    supported = [
        c
        for c in candidates
        if c.classification == "supported" and _passes_positive_contribution(c, request, constraints)
    ]
    ranked = sorted(supported, key=lambda c: _rank_key(c, request))

    scope_remaining: dict[str, Decimal | None] = {}
    for c in candidates:
        if c.scope_id not in scope_remaining:
            scope_remaining[c.scope_id] = c.scope_max_spend_usd

    remaining_budget = budget
    lines: list[AllocationLine] = []
    notes: list[str] = []
    shared_spent: dict[str, Decimal] = {}

    # Optional fixed bookings first (when ad/scope specified).
    for booking in constraints.fixed_bookings:
        ad_id = booking.get("ad_id") or booking.get("ad_variant_id")
        scope_id = booking.get("scope_id")
        amount = Decimal(str(booking.get("allocation_usd")))
        if not ad_id or not scope_id:
            notes.append("Fixed booking missing ad/scope; deferred to unresolved handling.")
            continue
        match = next((c for c in ranked if c.ad_id == ad_id and c.scope_id == scope_id), None)
        if match is None:
            notes.append(f"Fixed booking {ad_id}@{scope_id} not in supported set; skipped.")
            continue
        cap = _candidate_cap(match, scope_remaining.get(scope_id))
        shared_rem = _shared_cap_remaining(
            constraints, ad_id=ad_id, scope_id=scope_id, spent_by_group=shared_spent
        )
        if shared_rem is not None:
            cap = min(cap, shared_rem)
        take = min(amount, cap, remaining_budget)
        take = _quantize_increment(take, constraints.allocation_increment_usd)
        if take <= 0:
            continue
        lines.append(AllocationLine(ad_id=ad_id, scope_id=scope_id, allocation_usd=take))
        remaining_budget -= take
        if scope_remaining.get(scope_id) is not None:
            scope_remaining[scope_id] = scope_remaining[scope_id] - take  # type: ignore[operator]
        _apply_shared_cap_spend(
            constraints, ad_id=ad_id, scope_id=scope_id, amount=take, spent_by_group=shared_spent
        )
        ranked = [c for c in ranked if not (c.ad_id == ad_id and c.scope_id == scope_id)]

    for cand in ranked:
        if remaining_budget <= 0:
            break
        cap = _candidate_cap(cand, scope_remaining.get(cand.scope_id))
        shared_rem = _shared_cap_remaining(
            constraints,
            ad_id=cand.ad_id,
            scope_id=cand.scope_id,
            spent_by_group=shared_spent,
        )
        if shared_rem is not None:
            cap = min(cap, shared_rem)
        take = min(cap, remaining_budget)
        take = _quantize_increment(take, constraints.allocation_increment_usd)
        if take <= 0:
            continue
        lines.append(
            AllocationLine(ad_id=cand.ad_id, scope_id=cand.scope_id, allocation_usd=take)
        )
        remaining_budget -= take
        if scope_remaining.get(cand.scope_id) is not None:
            scope_remaining[cand.scope_id] = scope_remaining[cand.scope_id] - take  # type: ignore[operator]
        _apply_shared_cap_spend(
            constraints,
            ad_id=cand.ad_id,
            scope_id=cand.scope_id,
            amount=take,
            spent_by_group=shared_spent,
        )

    allocated = sum((ln.allocation_usd for ln in lines), ZERO)
    # Unallocated is always vs the request budget (not reduced by proposed tests).
    unallocated = _money(request.budget_usd - allocated)
    if unallocated < 0:
        # Should never happen; mark infeasible.
        return OptimizationResult(
            allocations=lines,
            unallocated_budget_usd=unallocated,
            method="greedy",
            feasible=False,
            notes=notes + ["Budget over-allocation detected."],
        )

    score = _objective_score(lines, candidates, request)
    return OptimizationResult(
        allocations=lines,
        unallocated_budget_usd=unallocated,
        objective_score=score,
        method="greedy",
        notes=notes,
    )


def _objective_score(
    lines: Sequence[AllocationLine],
    candidates: Sequence[AdScopeEvidence],
    request: MarketingRequest,
) -> Decimal:
    by_key = {(c.ad_id, c.scope_id): c for c in candidates}
    if request.objective == "cost_per_outcome":
        # Spend-weighted average CPA (lower better) — return negative for max-style compare.
        # Empty plans score as -Infinity so they never beat a feasible funded plan.
        total_spend = ZERO
        weighted = ZERO
        for ln in lines:
            c = by_key.get((ln.ad_id, ln.scope_id))
            if not c or not c.primary or c.primary.value is None:
                continue
            total_spend += ln.allocation_usd
            weighted += ln.allocation_usd * c.primary.value
        if total_spend == 0:
            return Decimal("-Infinity")
        avg = weighted / total_spend
        # Primary: fill supported capacity in CPA order (spend dominates tiny CPA deltas).
        # Secondary: prefer lower average CPA. Scaled so +$1 spend outweighs CPA gaps.
        return total_spend * Decimal("1000") - avg
    if request.objective == "max_confirmed_outcomes":
        total = ZERO
        for ln in lines:
            c = by_key.get((ln.ad_id, ln.scope_id))
            if not c or c.estimated_outcomes_per_usd is None:
                continue
            total += ln.allocation_usd * c.estimated_outcomes_per_usd
        return total
    # net_value: maximize projected contribution (never reward spend for its own sake).
    total = ZERO
    for ln in lines:
        c = by_key.get((ln.ad_id, ln.scope_id))
        if not c or c.historical_spend_usd <= 0 or not c.net_value or c.net_value.value is None:
            continue
        per_dollar = c.net_value.value / c.historical_spend_usd
        # Skip non-positive contribution placements even if somehow present.
        if per_dollar <= 0:
            continue
        total += ln.allocation_usd * per_dollar
    return total


def enumerate_allocate(
    candidates: Sequence[AdScopeEvidence],
    request: MarketingRequest,
    constraints: RequestConstraints,
    *,
    max_candidates: int = 8,
) -> OptimizationResult:
    """Exact enumeration for small discrete / interacting problems.

    Each supported candidate is treated as choose amount in
    {0, min(cap, budget)} with optional increments. For continuous caps,
    we evaluate the greedy corner points: 0 or full capped amount.
    Falls back to greedy when the search space is large.
    """
    supported = [
        c
        for c in candidates
        if c.classification == "supported" and _passes_positive_contribution(c, request, constraints)
    ]
    if constraints.hold_all_funding or request.budget_usd <= 0:
        return greedy_allocate(candidates, request, constraints)

    if len(supported) > max_candidates:
        result = greedy_allocate(candidates, request, constraints)
        result.notes.append("Enumeration skipped (too many candidates); used greedy.")
        return result

    if constraints.funding_blocked_by_unresolved():
        return greedy_allocate(candidates, request, constraints)

    # Build discrete options per candidate: 0 or capped amount (and increment grid if small).
    options: list[list[tuple[AdScopeEvidence, Decimal]]] = []
    incomplete_search = False
    for c in supported:
        cap = _candidate_cap(c, c.scope_max_spend_usd)
        if cap is Decimal("Infinity"):
            cap = request.budget_usd
        cap = min(cap, request.budget_usd)
        shared_rem = _shared_cap_remaining(
            constraints, ad_id=c.ad_id, scope_id=c.scope_id, spent_by_group={}
        )
        if shared_rem is not None:
            cap = min(cap, shared_rem)
        amounts = {ZERO, _quantize_increment(cap, constraints.allocation_increment_usd)}
        if constraints.allocation_increment_usd and constraints.allocation_increment_usd > 0:
            step = constraints.allocation_increment_usd
            x = step
            while x < cap:
                amounts.add(_quantize_increment(x, step))
                x += step
                if len(amounts) > 12:
                    incomplete_search = True
                    break
        options.append([(c, a) for a in sorted(amounts)])

    best: OptimizationResult | None = None
    for combo in product(*options):
        scope_used: dict[str, Decimal] = {}
        shared_spent: dict[str, Decimal] = {}
        lines: list[AllocationLine] = []
        total = ZERO
        feasible = True
        for c, amount in combo:
            if amount <= 0:
                continue
            used = scope_used.get(c.scope_id, ZERO)
            scope_cap = c.scope_max_spend_usd
            if scope_cap is not None and used + amount > scope_cap:
                feasible = False
                break
            if c.ad_max_spend_usd is not None and amount > c.ad_max_spend_usd:
                feasible = False
                break
            shared_rem = _shared_cap_remaining(
                constraints,
                ad_id=c.ad_id,
                scope_id=c.scope_id,
                spent_by_group=shared_spent,
            )
            if shared_rem is not None and amount > shared_rem:
                feasible = False
                break
            total += amount
            if total > request.budget_usd:
                feasible = False
                break
            scope_used[c.scope_id] = used + amount
            _apply_shared_cap_spend(
                constraints,
                ad_id=c.ad_id,
                scope_id=c.scope_id,
                amount=amount,
                spent_by_group=shared_spent,
            )
            lines.append(AllocationLine(c.ad_id, c.scope_id, amount))
        if not feasible:
            continue
        unallocated = _money(request.budget_usd - total)
        score = _objective_score(lines, candidates, request)
        # Prefer better score; tie-break: more allocated when scores equal for max objectives,
        # less spend when cost_per_outcome scores equal with empty vs non-empty carefully.
        cand_result = OptimizationResult(
            allocations=lines,
            unallocated_budget_usd=unallocated,
            objective_score=score,
            method="enumerate",
            notes=(["Bounded enumeration truncated amount grid; search may be incomplete."] if incomplete_search else []),
        )
        if best is None:
            best = cand_result
            continue
        assert best.objective_score is not None
        if score > best.objective_score:
            best = cand_result
        elif score == best.objective_score:
            if request.objective == "net_value":
                # Prefer higher contribution, then less spend when contribution equal.
                if total < best.total_allocated():
                    best = cand_result
            elif request.objective == "cost_per_outcome":
                # Prefer funding supported spend when CPA equal — more allocated OK if score equal.
                if total > best.total_allocated():
                    best = cand_result
            else:
                if total > best.total_allocated():
                    best = cand_result

    if best is None:
        return greedy_allocate(candidates, request, constraints)
    if incomplete_search and "Bounded enumeration truncated amount grid; search may be incomplete." not in best.notes:
        best.notes.append("Bounded enumeration truncated amount grid; search may be incomplete.")
    return best


def optimize_budget(
    candidates: Sequence[AdScopeEvidence],
    request: MarketingRequest,
    constraints: RequestConstraints,
    *,
    strategy: Literal["auto", "greedy", "enumerate"] = "auto",
) -> OptimizationResult:
    """Select an allocation strategy.

    Greedy is optimal for independent continuous allocations with constant
    marginal performance under nested caps. Enumeration is used when fixed
    bookings, increments, or shared-cap interactions make greedy risky and
    the candidate set is small.
    """
    if strategy == "greedy":
        return greedy_allocate(candidates, request, constraints)
    if strategy == "enumerate":
        return enumerate_allocate(candidates, request, constraints)

    needs_exact = bool(
        constraints.fixed_bookings
        or constraints.allocation_increment_usd
        or constraints.shared_caps
    )
    supported = [c for c in candidates if c.classification == "supported"]

    # Fixed bookings / increments / explicit shared caps: exact search on small sets.
    # Ranked greedy remains optimal for independent continuous allocations with
    # constant marginal performance (including multiple ads sharing a scope cap
    # when filled in objective order). Do not optimize portfolio-average CPA via
    # enumeration — that under-allocates cheaper single placements.
    if needs_exact and len(supported) <= 8:
        enumerated = enumerate_allocate(candidates, request, constraints)
        greedy = greedy_allocate(candidates, request, constraints)
        e_score = (
            enumerated.objective_score
            if enumerated.objective_score is not None
            else Decimal("-Infinity")
        )
        g_score = (
            greedy.objective_score if greedy.objective_score is not None else Decimal("-Infinity")
        )
        # Prefer the plan that spends supported budget when scores are close.
        if e_score > g_score and enumerated.total_allocated() >= greedy.total_allocated():
            return enumerated
        return greedy

    return greedy_allocate(candidates, request, constraints)


def validate_allocation_feasibility(
    lines: Sequence[AllocationLine],
    candidates: Sequence[AdScopeEvidence],
    request: MarketingRequest,
) -> list[str]:
    """Return human-readable feasibility violations (empty if OK)."""
    errors: list[str] = []
    by_key = {(c.ad_id, c.scope_id): c for c in candidates}
    total = ZERO
    scope_spend: dict[str, Decimal] = {}
    for ln in lines:
        total += ln.allocation_usd
        if ln.allocation_usd < 0:
            errors.append(f"Negative allocation for {ln.ad_id}@{ln.scope_id}")
        c = by_key.get((ln.ad_id, ln.scope_id))
        if c is None:
            errors.append(f"Unknown candidate {ln.ad_id}@{ln.scope_id}")
            continue
        if c.classification != "supported":
            errors.append(f"Funding non-supported candidate {ln.ad_id}@{ln.scope_id} ({c.classification})")
        if not c.eligible:
            errors.append(f"Ineligible scope {ln.scope_id}")
        if c.ad_source == "peer":
            errors.append(f"Peer ad {ln.ad_id}")
        scope_spend[ln.scope_id] = scope_spend.get(ln.scope_id, ZERO) + ln.allocation_usd
        if c.ad_max_spend_usd is not None and ln.allocation_usd > c.ad_max_spend_usd:
            errors.append(f"Ad cap exceeded for {ln.ad_id}@{ln.scope_id}")
    for scope_id, spent in scope_spend.items():
        caps = [
            c.scope_max_spend_usd
            for c in candidates
            if c.scope_id == scope_id and c.scope_max_spend_usd is not None
        ]
        if caps and spent > min(caps):
            errors.append(f"Scope cap exceeded for {scope_id}")
    if total > request.budget_usd:
        errors.append("Total allocations exceed request budget")
    return errors

"""Phase 3 decision-engine tests (synthetic + sample-backed)."""

from __future__ import annotations

import unittest
from decimal import Decimal
from unittest import mock

from _support import PATHS

from marketing.aggregate import AdScopeEvidence, classify_candidate, collect_case_evidence
from marketing.constraints import interpret_request_constraints
from marketing.context import build_case_context
from marketing.decision import decide_case, decide_for_context
from marketing.evidence import EvidenceStore
from marketing.metric_resolve import resolve_secondary_metric
from marketing.metrics import MetricResult
from marketing.models import MarketingRequest
from marketing.optimize import AllocationLine, greedy_allocate, optimize_budget, validate_allocation_feasibility
from marketing.constraints import RequestConstraints
from marketing.replay import replay_all_samples, replay_case


def _req(**overrides) -> MarketingRequest:
    base = {
        "case_id": "synthetic",
        "campaign_id": "campaign_01",
        "question": "Allocate the budget.",
        "as_of": "2026-06-01",
        "decision_deadline": "2026-06-10",
        "budget_usd": "100",
        "objective": "cost_per_outcome",
        "success_event": "order",
        "outcome_value_usd": "",
        "incentive_cost_usd": "",
        "secondary_metric": "return_rate",
        "secondary_operator": "<=",
        "secondary_limit_pct": "10",
    }
    base.update({k: str(v) if v is not None else "" for k, v in overrides.items()})
    return MarketingRequest.from_csv_row(base)


def _summary(
    ad_id: str,
    scope_id: str,
    *,
    cpa: Decimal,
    meets: bool = True,
    eligible: bool = True,
    scope_max: Decimal | None = Decimal("50"),
    ad_max: Decimal | None = None,
    rem: Decimal | None = None,
    classification: str = "supported",
    ad_source: str = "campaign",
    outcomes: Decimal = Decimal("10"),
    spend: Decimal = Decimal("50"),
    net: Decimal | None = None,
) -> AdScopeEvidence:
    primary = MetricResult(name="cost_per_outcome", value=cpa, unit="USD", status="confirmed")
    secondary = MetricResult(
        name="return_rate",
        value=Decimal("5") if meets else Decimal("20"),
        unit="percent",
        status="confirmed",
    )
    s = AdScopeEvidence(
        ad_id=ad_id,
        scope_id=scope_id,
        case_id="synthetic",
        campaign_id="campaign_01",
        ad_source=ad_source,
        eligible=eligible,
        delivery_ids=[f"d-{ad_id}-{scope_id}"],
        historical_spend_usd=spend,
        qualifying_outcomes=outcomes,
        outcome_status="confirmed",
        primary=primary,
        secondary=secondary,
        secondary_numerator=Decimal("1"),
        secondary_denominator=Decimal("20"),
        secondary_operator="<=",
        secondary_limit=Decimal("10"),
        secondary_meets_limit=meets,
        scope_max_spend_usd=scope_max,
        ad_max_spend_usd=ad_max,
        remaining_capacity=rem,
        estimated_outcomes_per_usd=(outcomes / spend) if spend else None,
        classification=classification,  # type: ignore[arg-type]
    )
    if net is not None:
        s.net_value = MetricResult(name="net_contribution", value=net, unit="USD", status="confirmed")
    return s


class DuplicateSnapshotTests(unittest.TestCase):
    def test_latest_confirmed_snapshot_used_case_01(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            ctx = build_case_context("case_01", paths=PATHS, evidence=store)
            summaries = collect_case_evidence(ctx, store)
            boston_text = next(s for s in summaries if s.ad_id == "ad_12" and s.scope_id == "scope_110")
            self.assertEqual(boston_text.qualifying_outcomes, Decimal("8"))
            self.assertEqual(boston_text.primary.value, Decimal("9.00"))


class PooledMetricTests(unittest.TestCase):
    def test_secondary_rate_not_averaged(self) -> None:
        # Pool 1/10 and 1/10 → 10%, not average of two rates.
        from marketing.metrics import secondary_rate

        pooled = secondary_rate(2, 20, name="r")
        self.assertEqual(pooled.value, Decimal("10.00"))


class MetricResolveTests(unittest.TestCase):
    def test_exact_match(self) -> None:
        r = resolve_secondary_metric("seven_day_uninstall_rate", ["seven_day_uninstall_rate", "other"])
        self.assertEqual(r.status, "exact")
        self.assertEqual(r.resolved_metric, "seven_day_uninstall_rate")

    def test_ambiguous_overlap_unavailable(self) -> None:
        r = resolve_secondary_metric(
            "return_rate",
            ["air_monarch_return_rate", "playset_return_rate", "fold8_switcher_return_rate"],
        )
        self.assertTrue(r.status in ("ambiguous", "unavailable") or r.ambiguous or r.resolved_metric is None)

    def test_alias_kit_metrics(self) -> None:
        r = resolve_secondary_metric(
            "kit_request_rejection_rate",
            ["kit_eligibility_rejection_rate"],
        )
        self.assertEqual(r.status, "alias")
        self.assertEqual(r.resolved_metric, "kit_eligibility_rejection_rate")


class PendingUnavailableTests(unittest.TestCase):
    def test_case_01_seattle_text_pending(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            ctx = build_case_context("case_01", paths=PATHS, evidence=store)
            summaries = collect_case_evidence(ctx, store)
            seattle_text = next(s for s in summaries if s.ad_id == "ad_12" and s.scope_id == "scope_29")
            self.assertEqual(seattle_text.classification, "pending_evidence")
            self.assertEqual(seattle_text.secondary.status, "pending")


class ZeroOutcomeTests(unittest.TestCase):
    def test_zero_outcomes_cost_unavailable(self) -> None:
        from marketing.metrics import cost_per_qualifying_outcome

        r = cost_per_qualifying_outcome(50, 0)
        self.assertEqual(r.status, "unavailable")


class EligibilityPeerTests(unittest.TestCase):
    def test_ineligible_and_peer_rejected(self) -> None:
        req = _req()
        ineligible = _summary("ad_a", "scope_a", cpa=Decimal("1"), eligible=False)
        ineligible.classification = classify_candidate(ineligible, request=req)
        self.assertEqual(ineligible.classification, "ineligible")

        peer = _summary("ad_b", "scope_b", cpa=Decimal("1"), ad_source="peer")
        peer.classification = classify_candidate(peer, request=req)
        self.assertEqual(peer.classification, "peer_ad")


class SharedCapTests(unittest.TestCase):
    def test_multiple_ads_share_scope_cap(self) -> None:
        req = _req(budget_usd="100")
        cands = [
            _summary("ad_cheap", "scope_x", cpa=Decimal("2"), scope_max=Decimal("75"), ad_max=Decimal("30")),
            _summary("ad_other", "scope_x", cpa=Decimal("4"), scope_max=Decimal("75")),
            _summary("ad_y", "scope_y", cpa=Decimal("3"), scope_max=Decimal("89")),
        ]
        constraints = RequestConstraints()
        result = greedy_allocate(cands, req, constraints)
        by = {(a.ad_id, a.scope_id): a.allocation_usd for a in result.allocations}
        self.assertEqual(by[("ad_cheap", "scope_x")], Decimal("30"))
        self.assertEqual(by[("ad_y", "scope_y")], Decimal("70"))  # budget left after 30
        # scope_x remaining was 45 but budget exhausted by scope_y ranking? 
        # Rank: cheap@x (2), y (3), other@x (4). After cheap 30, y gets min(89,70)=70. Done.
        self.assertNotIn(("ad_other", "scope_x"), by)


class AdCapAndCapacityTests(unittest.TestCase):
    def test_ad_cap_zero_exhausted(self) -> None:
        req = _req()
        s = _summary("ad_z", "scope_z", cpa=Decimal("2"), ad_max=Decimal("0"))
        self.assertEqual(classify_candidate(s, request=req), "spending_cap_exhausted")

    def test_remaining_capacity_zero(self) -> None:
        req = _req()
        s = _summary("ad_z", "scope_z", cpa=Decimal("2"), rem=Decimal("0"))
        self.assertEqual(classify_candidate(s, request=req), "capacity_exhausted")


class SecondaryOperatorTests(unittest.TestCase):
    def test_both_operators(self) -> None:
        from marketing.metrics import check_secondary_limit

        self.assertTrue(check_secondary_limit(5, "<=", 10))
        self.assertFalse(check_secondary_limit(12, "<=", 10))
        self.assertTrue(check_secondary_limit(95, ">=", 90))
        self.assertFalse(check_secondary_limit(80, ">=", 90))


class NetContributionTests(unittest.TestCase):
    def test_negative_contribution_rejected(self) -> None:
        req = _req(objective="net_value", outcome_value_usd="5", budget_usd="100")
        constraints = interpret_request_constraints(req)
        self.assertTrue(constraints.require_positive_contribution)
        good = _summary("ad_g", "scope_g", cpa=Decimal("3"), net=Decimal("20"), spend=Decimal("40"), outcomes=Decimal("12"))
        bad = _summary("ad_b", "scope_b", cpa=Decimal("2"), net=Decimal("-5"), spend=Decimal("40"), outcomes=Decimal("5"))
        # Simulate decision reclassification
        for s in (good, bad):
            if s.net_value and s.net_value.value is not None and s.net_value.value <= 0:
                s.classification = "insufficient_evidence"
        result = greedy_allocate([good, bad], req, constraints)
        ads = {a.ad_id for a in result.allocations}
        self.assertIn("ad_g", ads)
        self.assertNotIn("ad_b", ads)


class DecimalBudgetTests(unittest.TestCase):
    def test_budget_reconciliation_and_precision(self) -> None:
        decision = decide_case("case_01", paths=PATHS, prefer_sample=True)
        total = sum((a.allocation_usd for a in decision.allocations), Decimal("0"))
        self.assertEqual(total + decision.unallocated_budget_usd, Decimal("180.0"))
        self.assertIsInstance(decision.unallocated_budget_usd, Decimal)


class ZeroBudgetHoldTests(unittest.TestCase):
    def test_zero_budget(self) -> None:
        decision = decide_case("case_34", paths=PATHS, prefer_sample=True)
        self.assertEqual(decision.allocations, [])
        self.assertEqual(decision.unallocated_budget_usd, Decimal("0"))

    def test_full_budget_hold_case_13(self) -> None:
        decision = decide_case("case_13", paths=PATHS, prefer_sample=True)
        self.assertEqual(decision.allocations, [])
        self.assertEqual(decision.unallocated_budget_usd, Decimal("200.0"))


class FutureLeakageTests(unittest.TestCase):
    def test_as_of_excludes_future_secondary(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            # case_01 pending seattle text must not become confirmed
            ctx = build_case_context("case_01", paths=PATHS, evidence=store)
            decision = decide_for_context(ctx, store)
            funded = {(a.ad_id, a.scope_id) for a in decision.allocations}
            self.assertNotIn(("ad_12", "scope_29"), funded)


class DeterminismTests(unittest.TestCase):
    def test_repeatable(self) -> None:
        a = decide_case("case_01", paths=PATHS, prefer_sample=True)
        b = decide_case("case_01", paths=PATHS, prefer_sample=True)
        self.assertEqual(a.allocations_json(), b.allocations_json())
        self.assertEqual(a.unallocated_budget_usd, b.unallocated_budget_usd)


class SyntheticOptimumTests(unittest.TestCase):
    def test_known_optimal_greedy(self) -> None:
        req = _req(budget_usd="100")
        cands = [
            _summary("a1", "s1", cpa=Decimal("5"), scope_max=Decimal("40")),
            _summary("a2", "s2", cpa=Decimal("3"), scope_max=Decimal("60")),
            _summary("a3", "s3", cpa=Decimal("4"), scope_max=Decimal("50")),
        ]
        result = optimize_budget(cands, req, RequestConstraints(), strategy="greedy")
        by = {(a.ad_id, a.scope_id): a.allocation_usd for a in result.allocations}
        self.assertEqual(by[("a2", "s2")], Decimal("60"))
        self.assertEqual(by[("a3", "s3")], Decimal("40"))
        self.assertEqual(result.unallocated_budget_usd, Decimal("0.00"))

    def test_feasibility_validator(self) -> None:
        req = _req(budget_usd="10")
        cands = [_summary("a1", "s1", cpa=Decimal("2"), scope_max=Decimal("5"))]
        lines = [AllocationLine("a1", "s1", Decimal("6"))]
        errors = validate_allocation_feasibility(lines, cands, req)
        self.assertTrue(any("cap" in e.lower() or "budget" in e.lower() for e in errors))


class ConstraintParseTests(unittest.TestCase):
    def test_unsupported_left_unresolved_or_structured(self) -> None:
        req = _req(question="Please apply the undocumented tango constraint from legal.")
        constraints = interpret_request_constraints(req)
        # No silent tango handling — either empty applied or unresolved long-form.
        self.assertFalse(any("tango" in (c.description or "").lower() and c.resolved for c in constraints.items))

    def test_external_constraints_interface(self) -> None:
        req = _req()
        external = {"hold_all_funding": True, "items": [], "unresolved": []}
        constraints = interpret_request_constraints(req, external=external)
        self.assertTrue(constraints.hold_all_funding)


class SampleReplaySmokeTests(unittest.TestCase):
    def test_case_01_exact(self) -> None:
        cmp = replay_case("case_01", paths=PATHS)
        self.assertTrue(cmp.success)
        self.assertTrue(cmp.exact_allocation_match)

    def test_all_samples_execute(self) -> None:
        results = replay_all_samples(paths=PATHS)
        self.assertEqual(len(results), 37)
        self.assertTrue(all(r.success for r in results))
        exact = sum(1 for r in results if r.exact_allocation_match)
        # Engine should match official sample allocations on this fixture set.
        self.assertEqual(exact, 37)


class PartialWindowProjectedTests(unittest.TestCase):
    def test_partial_window_rejected_by_default(self) -> None:
        req = _req()
        s = _summary("ad_p", "scope_p", cpa=Decimal("2"))
        s.secondary = MetricResult(name="return_rate", value=Decimal("5"), unit="percent", status="partial_window")
        s.secondary_meets_limit = True
        self.assertEqual(classify_candidate(s, request=req), "insufficient_evidence")
        self.assertEqual(
            classify_candidate(s, request=req, allow_partial_window=True),
            "supported",
        )


if __name__ == "__main__":
    unittest.main()

"""Phase 4 constraint validation + Phase 3 audit regression tests."""

from __future__ import annotations

import unittest
from decimal import Decimal

from marketing.aggregate import AdScopeEvidence, classify_candidate
from marketing.ai_interpret import merge_constraints_conservatively, validate_extracted_payload
from marketing.constraints import RequestConstraints, interpret_request_constraints
from marketing.metrics import MetricResult
from marketing.models import MarketingRequest
from marketing.optimize import enumerate_allocate, greedy_allocate, optimize_budget
from marketing.replay import compare_decision_to_gold
from marketing.decision import DecisionResult
from marketing.optimize import AllocationLine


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


def _summary(**kwargs) -> AdScopeEvidence:
    cpa = kwargs.pop("cpa", Decimal("5"))
    primary = MetricResult(name="cost_per_outcome", value=cpa, unit="USD", status="confirmed")
    secondary = MetricResult(name="return_rate", value=Decimal("5"), unit="percent", status="confirmed")
    s = AdScopeEvidence(
        ad_id=kwargs.get("ad_id", "ad_a"),
        scope_id=kwargs.get("scope_id", "scope_a"),
        case_id="synthetic",
        campaign_id="campaign_01",
        ad_source=kwargs.get("ad_source", "campaign"),
        eligible=kwargs.get("eligible", True),
        delivery_ids=["d1"],
        historical_spend_usd=kwargs.get("spend", Decimal("50")),
        qualifying_outcomes=kwargs.get("outcomes", Decimal("10")),
        outcome_status="confirmed",
        primary=primary,
        secondary=secondary,
        secondary_meets_limit=True,
        scope_max_spend_usd=kwargs.get("scope_max", Decimal("80")),
        ad_max_spend_usd=kwargs.get("ad_max"),
        remaining_capacity=kwargs.get("rem"),
        capacity_unit_hint=kwargs.get("unit_hint"),
        classification="supported",
        net_value=kwargs.get("net_metric"),
        estimated_outcomes_per_usd=Decimal("0.2"),
    )
    return s


class ConstraintValidationTests(unittest.TestCase):
    def test_rejects_invented_money(self) -> None:
        req = _req(question="Propose a test for the Seattle opening shot.")
        payload = {
            "fixed_bookings": [{"allocation_usd": "999", "excerpt": "Seattle opening"}],
            "proposed_test": {"price_per_arm_usd": "25", "excerpt": "no price here"},
        }
        cleaned, errors = validate_extracted_payload(payload, req)
        self.assertEqual(cleaned["fixed_bookings"], [])
        self.assertTrue(any("Dropped" in e for e in errors))

    def test_keeps_amount_present_in_text(self) -> None:
        req = _req(question="Book exactly $40 on the approved placement and reserve $25 per arm.")
        payload = {
            "fixed_bookings": [{"allocation_usd": "40", "scope_id": "scope_a", "excerpt": "Book exactly $40"}],
            "proposed_test": {"price_per_arm_usd": "25", "excerpt": "$25 per arm"},
        }
        cleaned, errors = validate_extracted_payload(payload, req)
        self.assertEqual(len(cleaned["fixed_bookings"]), 1)
        self.assertEqual(cleaned["proposed_test"]["price_per_arm_usd"], "25")

    def test_merge_conflicts_prefer_stricter_max(self) -> None:
        base = RequestConstraints(max_total_spend_usd=Decimal("50"))
        merged = merge_constraints_conservatively(base, {"max_total_spend_usd": "30"})
        self.assertEqual(merged.max_total_spend_usd, Decimal("30"))

    def test_unresolved_funding_blocks_allocation(self) -> None:
        req = _req(budget_usd="100")
        c = _summary(ad_id="ad_a", scope_id="scope_a", cpa=Decimal("4"), scope_max=Decimal("100"))
        constraints = RequestConstraints(
            unresolved=[],
            block_funding_on_unresolved=True,
        )
        constraints.unresolved.append(
            __import__("marketing.constraints", fromlist=["StructuredConstraint"]).StructuredConstraint(
                kind="fixed_booking",
                description="ambiguous booking",
                resolved=False,
            )
        )
        # Without block flag, funding_kinds unresolved also blocks.
        result = greedy_allocate([c], req, constraints)
        self.assertEqual(result.allocations, [])
        self.assertEqual(result.method, "unresolved_hold")


class AuditFixTests(unittest.TestCase):
    def test_shared_caps_enforced_in_greedy(self) -> None:
        req = _req(budget_usd="100")
        a = _summary(ad_id="ad_a", scope_id="s1", cpa=Decimal("3"), scope_max=Decimal("80"))
        b = _summary(ad_id="ad_b", scope_id="s2", cpa=Decimal("4"), scope_max=Decimal("80"))
        constraints = RequestConstraints(
            shared_caps=[{"scope_ids": ["s1", "s2"], "max_spend_usd": "50"}]
        )
        result = greedy_allocate([a, b], req, constraints)
        total = sum((ln.allocation_usd for ln in result.allocations), Decimal("0"))
        self.assertLessEqual(total, Decimal("50"))

    def test_shared_caps_enforced_in_enumerate(self) -> None:
        req = _req(budget_usd="100")
        a = _summary(ad_id="ad_a", scope_id="s1", cpa=Decimal("3"), scope_max=Decimal("80"))
        b = _summary(ad_id="ad_b", scope_id="s2", cpa=Decimal("4"), scope_max=Decimal("80"))
        constraints = RequestConstraints(
            shared_caps=[{"ad_ids": ["ad_a", "ad_b"], "max_spend_usd": "40"}],
            allocation_increment_usd=Decimal("20"),
        )
        result = enumerate_allocate([a, b], req, constraints)
        total = sum((ln.allocation_usd for ln in result.allocations), Decimal("0"))
        self.assertLessEqual(total, Decimal("40"))

    def test_positive_fulfillment_capacity_without_spend_cap(self) -> None:
        s = _summary(rem=Decimal("12"), ad_max=None, unit_hint="fulfillment_units")
        s.classification = "supported"
        klass = classify_candidate(s, request=_req())
        self.assertEqual(klass, "requires_interpretation")

    def test_net_value_does_not_fund_nonpositive_contribution(self) -> None:
        req = _req(objective="net_value", outcome_value_usd="5", budget_usd="50")
        net = MetricResult(name="net_contribution", value=Decimal("-10"), unit="USD", status="confirmed")
        s = _summary(cpa=Decimal("1"), net_metric=net, spend=Decimal("50"), outcomes=Decimal("2"))
        s.primary = net
        constraints = RequestConstraints(require_positive_contribution=True)
        result = optimize_budget([s], req, constraints, strategy="greedy")
        self.assertEqual(result.allocations, [])

    def test_enumeration_reports_incomplete_search(self) -> None:
        req = _req(budget_usd="100")
        a = _summary(ad_id="ad_a", scope_id="s1", cpa=Decimal("3"), scope_max=Decimal("100"))
        constraints = RequestConstraints(allocation_increment_usd=Decimal("1"))
        result = enumerate_allocate([a], req, constraints)
        self.assertTrue(any("incomplete" in n.lower() for n in result.notes))

    def test_metric_comparison_detects_missing_required_entries(self) -> None:
        decision = DecisionResult(
            case_id="synthetic",
            allocations=[AllocationLine("ad_a", "scope_a", Decimal("10"))],
            unallocated_budget_usd=Decimal("90"),
            decision_metrics=[],
        )
        gold = {
            "allocations_json": json_dumps(
                [{"ad_variant_id": "ad_a", "scope": {"scope_id": "scope_a"}, "allocation_usd": 10}]
            ),
            "unallocated_budget_usd": "90",
            "decision_metrics_json": json_dumps(
                [
                    {
                        "ad_variant_id": "ad_a",
                        "scope": {"scope_id": "scope_a"},
                        "primary": {"name": "cost_per_outcome", "value": 5, "status": "confirmed"},
                        "secondary": {"name": "return_rate", "value": 4, "status": "confirmed", "meets_limit": True},
                    }
                ]
            ),
        }
        cmp = compare_decision_to_gold(decision, gold)
        self.assertTrue(cmp.metric_mismatch)
        self.assertIn("missing_required_metric_entries", cmp.categories)


def json_dumps(obj) -> str:
    import json

    return json.dumps(obj)


if __name__ == "__main__":
    unittest.main()

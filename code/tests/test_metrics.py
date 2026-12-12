"""Metric calculation unit tests."""

from __future__ import annotations

import unittest
from decimal import Decimal

import _support  # noqa: F401  # ensures code/ is on sys.path

from marketing.metrics import (
    check_secondary_limit,
    confirmed_qualifying_outcomes,
    cost_per_qualifying_outcome,
    net_contribution,
    secondary_rate,
)


class CostPerOutcomeTests(unittest.TestCase):
    def test_basic_ratio(self) -> None:
        result = cost_per_qualifying_outcome(72, 12)
        self.assertEqual(result.status, "confirmed")
        self.assertEqual(result.value, Decimal("6.00"))

    def test_zero_denominator(self) -> None:
        result = cost_per_qualifying_outcome(72, 0)
        self.assertEqual(result.status, "unavailable")
        self.assertIsNone(result.value)

    def test_missing_inputs(self) -> None:
        result = cost_per_qualifying_outcome(None, 10)
        self.assertEqual(result.status, "unavailable")


class SecondaryRateTests(unittest.TestCase):
    def test_percent_rate(self) -> None:
        result = secondary_rate(3, 25, name="seven_day_uninstall_rate")
        self.assertEqual(result.value, Decimal("12.00"))
        self.assertEqual(result.unit, "percent")

    def test_zero_denominator_unavailable(self) -> None:
        result = secondary_rate(1, 0, name="x")
        self.assertEqual(result.status, "unavailable")

    def test_missing_numerator(self) -> None:
        result = secondary_rate(None, 28, name="x")
        self.assertEqual(result.status, "unavailable")

    def test_pending_status_forces_null_value(self) -> None:
        result = secondary_rate(None, 28, name="x", status="pending")
        self.assertEqual(result.status, "pending")
        self.assertIsNone(result.value)


class LimitCheckTests(unittest.TestCase):
    def test_less_or_equal_pass_fail(self) -> None:
        self.assertIs(check_secondary_limit(4, "<=", 10), True)
        self.assertIs(check_secondary_limit(12, "<=", 10), False)

    def test_greater_or_equal(self) -> None:
        self.assertIs(check_secondary_limit(92, ">=", 90), True)
        self.assertIs(check_secondary_limit(80, ">=", 90), False)

    def test_pending_returns_none(self) -> None:
        self.assertIsNone(check_secondary_limit(None, "<=", 10, status="pending"))
        self.assertIsNone(check_secondary_limit(4, "<=", 10, status="unavailable"))


class ConfirmedOutcomesTests(unittest.TestCase):
    def test_sums_confirmed_only(self) -> None:
        rows = [
            {
                "event": "first_fulfilled_attributed_app_order",
                "count": 12,
                "report_id": "outcome-report_02",
                "cutoff_status": "confirmed",
                "available_for_decision": True,
            },
            {
                "event": "first_fulfilled_attributed_app_order",
                "count": None,
                "report_id": "outcome-report_x",
                "cutoff_status": "pending",
                "available_for_decision": False,
            },
            {
                "event": "attributed_new_install",
                "count": 25,
                "report_id": "outcome-report_01",
                "cutoff_status": "confirmed",
                "available_for_decision": True,
            },
        ]
        result = confirmed_qualifying_outcomes(
            rows, success_event="first_fulfilled_attributed_app_order"
        )
        self.assertEqual(result.value, Decimal("12"))
        self.assertEqual(result.details["pending_report_ids"], ["outcome-report_x"])

    def test_does_not_infer_from_pending_only(self) -> None:
        rows = [
            {
                "event": "evt",
                "count": None,
                "report_id": "outcome-report_pending",
                "cutoff_status": "pending",
                "available_for_decision": False,
            }
        ]
        result = confirmed_qualifying_outcomes(rows, success_event="evt")
        self.assertEqual(result.status, "pending")
        self.assertIsNone(result.value)


class NetContributionTests(unittest.TestCase):
    def test_net_value(self) -> None:
        result = net_contribution(
            qualifying_outcomes=10,
            outcome_value_usd=26,
            spend_usd=100,
            incentive_cost_usd="0.55",
        )
        # 10*26 - 10*0.55 - 100 = 260 - 5.5 - 100 = 154.5
        self.assertEqual(result.value, Decimal("154.50"))

    def test_missing_economics(self) -> None:
        result = net_contribution(
            qualifying_outcomes=10,
            outcome_value_usd=None,
            spend_usd=100,
        )
        self.assertEqual(result.status, "unavailable")


if __name__ == "__main__":
    unittest.main()

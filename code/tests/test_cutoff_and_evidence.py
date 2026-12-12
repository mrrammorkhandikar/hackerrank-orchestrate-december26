"""Historical cutoff and evidence retrieval tests against the sample dataset."""

from __future__ import annotations

import unittest
from decimal import Decimal

from _support import PATHS

from marketing.cutoff import assess_dated_report, assess_delivery
from marketing.evidence import EvidenceStore
from marketing.metrics import (
    check_secondary_limit,
    confirmed_qualifying_outcomes,
    cost_per_qualifying_outcome,
    secondary_rate_from_report,
)
from marketing.requests_loader import load_sample_requests


class CutoffLogicTests(unittest.TestCase):
    def test_future_delivery_not_available(self) -> None:
        result = assess_delivery("2026-06-06", "2026-06-05")
        self.assertEqual(result.status, "future")
        self.assertFalse(result.available_for_decision)

    def test_pending_secondary_with_settles_on(self) -> None:
        # secondary-report_04 shape at case_01 as_of
        result = assess_dated_report(
            reported_on="2026-06-05",
            settles_on="2026-06-08",
            as_of="2026-06-05",
            value_present=False,
        )
        self.assertEqual(result.status, "pending")
        self.assertFalse(result.available_for_decision)

    def test_future_published_report(self) -> None:
        result = assess_dated_report(
            reported_on="2026-06-08",
            settles_on=None,
            as_of="2026-06-05",
            value_present=True,
        )
        self.assertEqual(result.status, "future")
        self.assertFalse(result.available_for_decision)

    def test_confirmed_report(self) -> None:
        result = assess_dated_report(
            reported_on="2026-06-03",
            settles_on=None,
            as_of="2026-06-05",
            value_present=True,
        )
        self.assertEqual(result.status, "confirmed")
        self.assertTrue(result.available_for_decision)


class Case01EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.store = EvidenceStore.open(PATHS)
        cls.as_of = "2026-06-05"
        cls.request = next(r for r in load_sample_requests(PATHS) if r.case_id == "case_01")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.store.close()

    def test_eight_sources_accessible(self) -> None:
        self.assertEqual(len(self.store.list_accessible_sources()), 8)

    def test_scopes_and_deliveries(self) -> None:
        scopes = self.store.get_scopes_for_case("case_01")
        self.assertEqual({s["scope_id"] for s in scopes}, {"scope_29", "scope_110"})
        deliveries = self.store.get_deliveries_for_scopes(
            [s["scope_id"] for s in scopes], as_of=self.as_of
        )
        self.assertEqual(len(deliveries), 4)
        self.assertTrue(all(d["available_for_decision"] for d in deliveries))

    def test_pending_secondary_kept_and_future_confirmed_excluded(self) -> None:
        reports = self.store.get_secondary_reports_by_delivery(
            "delivery_04", as_of=self.as_of, include_pending=True, include_future=False
        )
        ids = {r["report_id"] for r in reports}
        self.assertIn("secondary-report_04", ids)
        self.assertNotIn("secondary-report_05", ids)
        pending = next(r for r in reports if r["report_id"] == "secondary-report_04")
        self.assertEqual(pending["cutoff_status"], "pending")
        self.assertIsNone(pending["numerator"])
        self.assertFalse(pending["available_for_decision"])

    def test_confirmed_outcomes_for_boston_text(self) -> None:
        rows = self.store.get_outcome_reports_by_delivery(
            "delivery_02",
            as_of=self.as_of,
            event=self.request.success_event,
        )
        metric = confirmed_qualifying_outcomes(
            rows, success_event=self.request.success_event
        )
        self.assertEqual(metric.status, "confirmed")
        self.assertEqual(metric.value, Decimal("8"))
        self.assertIn("outcome-report_04", metric.details["report_ids"])

    def test_boston_cost_and_secondary_limit_failure_for_video(self) -> None:
        delivery = self.store.get_delivery("delivery_01")
        assert delivery is not None
        outcomes = self.store.get_outcome_reports_by_delivery(
            "delivery_01", as_of=self.as_of, event=self.request.success_event
        )
        confirmed = confirmed_qualifying_outcomes(
            outcomes, success_event=self.request.success_event
        )
        cpo = cost_per_qualifying_outcome(delivery["spend_usd"], confirmed.value)
        self.assertEqual(cpo.value, Decimal("6.00"))

        secondary = self.store.get_secondary_reports_by_delivery(
            "delivery_01",
            as_of=self.as_of,
            metric="seven_day_uninstall_rate",
        )[0]
        rate = secondary_rate_from_report(secondary, name=self.request.secondary_metric)
        self.assertEqual(rate.value, Decimal("12.00"))
        meets = check_secondary_limit(
            rate.value,
            self.request.secondary_operator,
            self.request.secondary_limit_pct,
            status=rate.status,
        )
        self.assertIs(meets, False)

    def test_ad_limit_effective_at_cutoff(self) -> None:
        limits = self.store.get_ad_limits(
            scope_id="scope_110", ad_id="ad_12", as_of=self.as_of
        )
        self.assertEqual(len(limits), 1)
        self.assertEqual(limits[0]["limit_id"], "ad-limit_01")
        self.assertEqual(limits[0]["max_spend_usd"], 55.0)

    def test_completed_ab_test_available(self) -> None:
        comparisons = self.store.get_completed_ab_comparisons_for_deliveries(
            ["delivery_01", "delivery_02"], as_of=self.as_of
        )
        self.assertEqual(len(comparisons), 1)
        self.assertEqual(comparisons[0]["comparison_id"], "ab-test_01")
        arm_ids = {arm["arm_id"] for arm in comparisons[0]["arms"]}
        self.assertEqual(arm_ids, {"arm_01", "arm_02"})

    def test_ab_not_known_before_reported_on(self) -> None:
        comparisons = self.store.get_completed_ab_comparisons_for_deliveries(
            ["delivery_01", "delivery_02"], as_of="2026-06-02"
        )
        self.assertEqual(comparisons, [])

    def test_video_segments_for_seattle_video(self) -> None:
        segs = self.store.get_video_segments_by_delivery("delivery_03", as_of=self.as_of)
        self.assertGreaterEqual(len(segs), 2)
        ids = {s["segment_report_id"] for s in segs}
        self.assertIn("video-segment_02", ids)

    def test_text_only_ad_media(self) -> None:
        ad = self.store.get_ad("ad_12")
        assert ad is not None
        self.assertTrue(ad["is_text_only"])
        self.assertEqual(ad["media_paths"], [])


class Case02EligibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.store = EvidenceStore.open(PATHS)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.store.close()

    def test_eligible_versus_ineligible_scopes(self) -> None:
        scopes = self.store.get_scopes_for_case("case_02")
        by_id = {s["scope_id"]: s for s in scopes}
        self.assertEqual(by_id["scope_35"]["eligible"], 0)
        self.assertEqual(by_id["scope_40"]["eligible"], 1)
        self.assertEqual(by_id["scope_54"]["eligible"], 1)
        eligible = self.store.get_scopes_for_case("case_02", eligible_only=True)
        self.assertEqual({s["scope_id"] for s in eligible}, {"scope_40", "scope_54"})

    def test_pending_secondary_at_as_of(self) -> None:
        # case_02 as_of = 2026-01-17; secondary-report_08 pending until 2026-01-18
        reports = self.store.get_secondary_reports_by_delivery(
            "delivery_07", as_of="2026-01-17", include_pending=True
        )
        pending = [r for r in reports if r["report_id"] == "secondary-report_08"]
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["cutoff_status"], "pending")
        confirmed_later = self.store.get_secondary_reports_by_delivery(
            "delivery_07", as_of="2026-01-17", include_future=False
        )
        self.assertNotIn("secondary-report_09", {r["report_id"] for r in confirmed_later})


class MultiDeliveryAbTests(unittest.TestCase):
    def test_multi_delivery_arm_retrieval(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            rows = store.get_ab_test_rows(comparison_id="ab-test_107", as_of="2026-12-31")
            self.assertGreaterEqual(len(rows), 3)
            arm2 = [r for r in rows if r["arm_id"] == "arm_02"]
            self.assertGreaterEqual(len(arm2), 2)
            grouped = store.get_completed_ab_comparisons_for_deliveries(
                [r["delivery_id"] for r in rows], as_of="2026-12-31"
            )
            match = next(c for c in grouped if c["comparison_id"] == "ab-test_107")
            arm2_group = next(a for a in match["arms"] if a["arm_id"] == "arm_02")
            self.assertGreaterEqual(len(arm2_group["delivery_ids"]), 2)


if __name__ == "__main__":
    unittest.main()

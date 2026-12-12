"""Regression: exclusive fixed booking packages and OpenCV/creative helpers."""

from __future__ import annotations

import unittest

from _support import PATHS

from marketing.constraints import interpret_request_constraints, parse_exclusive_booking_packages
from marketing.decision import decide_case
from marketing.optimize import resolve_exclusive_package_scopes
from marketing.requests_loader import get_request_by_case_id


class TestExclusiveBookingPackages(unittest.TestCase):
    def test_parser_extracts_three_packages(self) -> None:
        req = get_request_by_case_id("case_293", prefer_sample=False, paths=PATHS)
        packages = parse_exclusive_booking_packages(req.question)
        self.assertGreaterEqual(len(packages), 3)
        labels = {p["label"].lower() for p in packages}
        self.assertTrue(any("seattle" in x for x in labels))
        self.assertTrue(any("boston" in x for x in labels))
        self.assertTrue(any("bundle" in x for x in labels))

    def test_constraints_resolve_without_unresolved_fixed_booking(self) -> None:
        req = get_request_by_case_id("case_293", prefer_sample=False, paths=PATHS)
        cons = interpret_request_constraints(req)
        self.assertTrue(cons.exclusive_booking_packages)
        self.assertFalse(
            any("fixed booking" in (u.description or "").lower() for u in cons.unresolved)
        )

    def test_case_293_selects_bundle_not_failing_seattle(self) -> None:
        result = decide_case("case_293", paths=PATHS, prefer_sample=False)
        alloc = {(a.ad_id, a.scope_id, int(a.allocation_usd)) for a in result.allocations}
        # Bundle: $42 Seattle ad_13 + $58 Boston ad_12; Seattle-only fails secondary.
        self.assertIn(("ad_13", "scope_291", 42), alloc)
        self.assertIn(("ad_12", "scope_292", 58), alloc)
        self.assertEqual(int(result.unallocated_budget_usd), 20)
        self.assertEqual(result.optimization.method, "exclusive_booking_package")

    def test_scope_resolution_by_region(self) -> None:
        req = get_request_by_case_id("case_293", prefer_sample=False, paths=PATHS)
        cons = interpret_request_constraints(req)
        scopes = [
            {"scope_id": "scope_291", "region": "Seattle", "eligible": 1},
            {"scope_id": "scope_292", "region": "Boston", "eligible": 1},
        ]
        resolve_exclusive_package_scopes(cons, scopes)
        for package in cons.exclusive_booking_packages:
            for leg in package["legs"]:
                self.assertTrue(leg.get("scope_id"))


if __name__ == "__main__":
    unittest.main()

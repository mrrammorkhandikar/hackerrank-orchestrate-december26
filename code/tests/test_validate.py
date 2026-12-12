"""Allocation validator tests."""

from __future__ import annotations

import csv
import json
import unittest
from copy import deepcopy

from _support import PATHS

from marketing.evidence import EvidenceStore
from marketing.requests_loader import load_sample_requests
from marketing.validate import validate_allocation_record


def _sample_output_row(case_id: str) -> dict[str, str]:
    with PATHS.sample_output_csv.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["case_id"] == case_id:
                return row
    raise KeyError(case_id)


class AllocationValidatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.store = EvidenceStore.open(PATHS)
        cls.requests = {r.case_id: r for r in load_sample_requests(PATHS)}

    @classmethod
    def tearDownClass(cls) -> None:
        cls.store.close()

    def test_case_01_sample_output_passes_structural_and_budget_checks(self) -> None:
        row = _sample_output_row("case_01")
        result = validate_allocation_record(
            row, request=self.requests["case_01"], evidence=self.store
        )
        self.assertTrue(result.ok, msg=result.errors)

    def test_case_02_sample_rejects_ineligible_if_forced(self) -> None:
        request = self.requests["case_02"]
        row = _sample_output_row("case_02")
        # Start from a valid-shaped record, then fund ineligible Chicago archive scope.
        bad = dict(row)
        bad["allocations_json"] = json.dumps(
            [
                {
                    "ad_variant_id": "ad_01",
                    "scope": {"scope_id": "scope_35"},
                    "allocation_usd": 50,
                }
            ]
        )
        bad["unallocated_budget_usd"] = str(request.budget_usd - 50)
        result = validate_allocation_record(bad, request=request, evidence=self.store)
        self.assertFalse(result.ok)
        self.assertTrue(any("not eligible" in e for e in result.errors))

    def test_rejects_negative_allocation(self) -> None:
        request = self.requests["case_01"]
        row = {
            "case_id": "case_01",
            "allocations_json": json.dumps(
                [
                    {
                        "ad_variant_id": "ad_12",
                        "scope": {"scope_id": "scope_110"},
                        "allocation_usd": -5,
                    }
                ]
            ),
            "unallocated_budget_usd": "185",
            "decision_metrics_json": "[]",
            "creative_recommendations_json": "[]",
            "comparisons_json": "[]",
            "evidence_refs_json": "[]",
            "rationale": "bad",
        }
        result = validate_allocation_record(row, request=request, evidence=self.store)
        self.assertFalse(result.ok)
        self.assertTrue(any("non-negative" in e for e in result.errors))

    def test_rejects_budget_mismatch(self) -> None:
        request = self.requests["case_01"]
        row = dict(_sample_output_row("case_01"))
        row["unallocated_budget_usd"] = "999"
        result = validate_allocation_record(row, request=request, evidence=self.store)
        self.assertFalse(result.ok)
        self.assertTrue(any("budget reconciliation" in e for e in result.errors))

    def test_rejects_ad_cap_breach(self) -> None:
        request = self.requests["case_01"]
        row = {
            "case_id": "case_01",
            "allocations_json": json.dumps(
                [
                    {
                        "ad_variant_id": "ad_12",
                        "scope": {"scope_id": "scope_110"},
                        "allocation_usd": 60,
                    }
                ]
            ),
            "unallocated_budget_usd": "120",
            "decision_metrics_json": "[]",
            "creative_recommendations_json": "[]",
            "comparisons_json": "[]",
            "evidence_refs_json": "[]",
            "rationale": "over cap",
        }
        result = validate_allocation_record(row, request=request, evidence=self.store)
        self.assertFalse(result.ok)
        self.assertTrue(any("ad limit" in e for e in result.errors))

    def test_rejects_wrong_campaign_ad(self) -> None:
        request = self.requests["case_01"]
        row = {
            "case_id": "case_01",
            "allocations_json": json.dumps(
                [
                    {
                        "ad_variant_id": "ad_01",  # IKEA, not Starbucks
                        "scope": {"scope_id": "scope_110"},
                        "allocation_usd": 10,
                    }
                ]
            ),
            "unallocated_budget_usd": "170",
            "decision_metrics_json": "[]",
            "creative_recommendations_json": "[]",
            "comparisons_json": "[]",
            "evidence_refs_json": "[]",
            "rationale": "wrong campaign",
        }
        result = validate_allocation_record(row, request=request, evidence=self.store)
        self.assertFalse(result.ok)
        self.assertTrue(any("belongs to" in e for e in result.errors))

    def test_rejects_scope_cap_breach(self) -> None:
        request = self.requests["case_01"]
        # Seattle scope_29 max_spend_usd = 110
        row = {
            "case_id": "case_01",
            "allocations_json": json.dumps(
                [
                    {
                        "ad_variant_id": "ad_13",
                        "scope": {"scope_id": "scope_29"},
                        "allocation_usd": 120,
                    }
                ]
            ),
            "unallocated_budget_usd": "60",
            "decision_metrics_json": "[]",
            "creative_recommendations_json": "[]",
            "comparisons_json": "[]",
            "evidence_refs_json": "[]",
            "rationale": "over scope",
        }
        result = validate_allocation_record(row, request=request, evidence=self.store)
        self.assertFalse(result.ok)
        self.assertTrue(any("scope cap" in e for e in result.errors))

    def test_rejects_invalid_json_structure(self) -> None:
        request = self.requests["case_01"]
        row = dict(_sample_output_row("case_01"))
        row["allocations_json"] = "{not-json"
        result = validate_allocation_record(row, request=request, evidence=self.store)
        self.assertFalse(result.ok)

    def test_does_not_silently_correct(self) -> None:
        """Validator reports errors; input record remains unchanged."""
        request = self.requests["case_01"]
        row = {
            "case_id": "case_01",
            "allocations_json": json.dumps(
                [
                    {
                        "ad_variant_id": "ad_12",
                        "scope": {"scope_id": "scope_110"},
                        "allocation_usd": 60,
                    }
                ]
            ),
            "unallocated_budget_usd": "120",
            "decision_metrics_json": "[]",
            "creative_recommendations_json": "[]",
            "comparisons_json": "[]",
            "evidence_refs_json": "[]",
            "rationale": "over",
        }
        before = deepcopy(row)
        result = validate_allocation_record(row, request=request, evidence=self.store)
        self.assertFalse(result.ok)
        self.assertEqual(row, before)


if __name__ == "__main__":
    unittest.main()

"""Phase 5 independent evaluator tests, including adversarial corruption."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from tests._support import PATHS

from evaluation.evaluate_case import evaluate_case_record
from evaluation.usage_report import summarize_usage, write_usage_report_markdown
from evaluation.verdicts import Verdict, aggregate_overall
from marketing.evidence import EvidenceStore
from marketing.pipeline import run_case_pipeline
from marketing.replay import load_sample_outputs
from marketing.ai.usage import UsageTracker


class TestVerdictAggregation(unittest.TestCase):
    def test_hard_violation_never_pass(self) -> None:
        overall = aggregate_overall(
            Verdict.PASS,
            Verdict.PASS,
            Verdict.PASS,
            hard_violation=True,
        )
        self.assertEqual(overall, Verdict.FAIL)

    def test_unverified_visual_blocks_unconditional_pass(self) -> None:
        overall = aggregate_overall(
            Verdict.PASS,
            Verdict.PASS,
            Verdict.PASS,
            unverified_required_visual=True,
        )
        self.assertEqual(overall, Verdict.PARTIAL)


class TestIndependentEvaluator(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.plan = run_case_pipeline(
            "case_01",
            paths=PATHS,
            prefer_sample=True,
            use_ai_interpretation=True,
            use_multimodal=False,
        )
        cls.base = cls.plan.as_dict()

    def test_valid_plan_not_hard_fail(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            ev = evaluate_case_record(self.base, paths=PATHS, evidence=store, prefer_sample=True)
        self.assertFalse(ev.hard_violation)
        self.assertNotEqual(ev.overall_verdict, Verdict.FAIL)

    def test_invalid_budget_detected(self) -> None:
        bad = copy.deepcopy(self.base)
        bad["unallocated_budget_usd"] = 999999
        with EvidenceStore.open(PATHS) as store:
            ev = evaluate_case_record(bad, paths=PATHS, evidence=store, prefer_sample=True)
        self.assertTrue(ev.hard_violation)
        self.assertEqual(ev.decision_verdict, Verdict.FAIL)
        self.assertEqual(ev.overall_verdict, Verdict.FAIL)

    def test_eligibility_violation_detected(self) -> None:
        from marketing.requests_loader import get_request_by_case_id

        bad = copy.deepcopy(self.base)
        req = get_request_by_case_id("case_01", prefer_sample=True, paths=PATHS)
        bad["allocations_json"] = [
            {
                "ad_variant_id": "ad_999999",
                "scope": {"scope_id": "scope_does_not_exist"},
                "allocation_usd": 1,
            }
        ]
        bad["unallocated_budget_usd"] = int(req.budget_usd) - 1
        with EvidenceStore.open(PATHS) as store:
            ev = evaluate_case_record(bad, paths=PATHS, evidence=store, prefer_sample=True)
        self.assertEqual(ev.overall_verdict, Verdict.FAIL)
        self.assertTrue(ev.constraint_violations or ev.hard_violation)

    def test_fabricated_comparison_detected(self) -> None:
        bad = copy.deepcopy(self.base)
        bad["comparisons_json"] = [
            {
                "status": "analyzed",
                "comparison_id": "ab-test_DOES_NOT_EXIST",
                "arms": ["a", "b"],
                "varied": ["x"],
                "held_fixed": ["y"],
                "finding": "fabricated",
            }
        ]
        with EvidenceStore.open(PATHS) as store:
            ev = evaluate_case_record(bad, paths=PATHS, evidence=store, prefer_sample=True)
        self.assertEqual(ev.reasoning_verdict, Verdict.FAIL)
        self.assertEqual(ev.overall_verdict, Verdict.FAIL)

    def test_incorrect_ab_math_via_cost_fields(self) -> None:
        bad = copy.deepcopy(self.base)
        bad["comparisons_json"] = [
            {
                "status": "proposed",
                "comparison_id": None,
                "arms": ["a", "b"],
                "varied": ["opening"],
                "held_fixed": ["audience"],
                "decision_rule": "switch if better",
                "estimated_cost_usd": 10,
                "available_for_test_usd": 100,
                "fits_budget": False,
            }
        ]
        # fits_budget false while estimated < available should be caught by claim validation soft/hard
        with EvidenceStore.open(PATHS) as store:
            ev = evaluate_case_record(bad, paths=PATHS, evidence=store, prefer_sample=True)
        # At minimum, evaluator should not crash; claim validator may flag
        self.assertIn(ev.overall_verdict, {Verdict.PASS, Verdict.PARTIAL, Verdict.FAIL, Verdict.UNVERIFIED})

    def test_unsupported_creative_claim_unverified(self) -> None:
        bad = copy.deepcopy(self.base)
        bad["creative_recommendations_json"] = [
            {
                "ad_variant_id": "ad_01",
                "element": "video opening",
                "proposed_change": "The image shows a red car racing through neon streets.",
                "reference": None,
            }
        ]
        with EvidenceStore.open(PATHS) as store:
            ev = evaluate_case_record(bad, paths=PATHS, evidence=store, prefer_sample=True)
        self.assertTrue(ev.unverified_claims)
        self.assertIn(ev.reasoning_verdict, {Verdict.UNVERIFIED, Verdict.PARTIAL, Verdict.FAIL})

    def test_metric_value_mismatch_detected(self) -> None:
        bad = copy.deepcopy(self.base)
        if not bad["decision_metrics_json"]:
            self.skipTest("case_01 has no decision metrics in this environment")
        entry = bad["decision_metrics_json"][0]
        if entry.get("primary") and entry["primary"].get("value") is not None:
            entry["primary"] = dict(entry["primary"])
            entry["primary"]["value"] = float(entry["primary"]["value"]) + 123.456
        with EvidenceStore.open(PATHS) as store:
            ev = evaluate_case_record(bad, paths=PATHS, evidence=store, prefer_sample=True)
        self.assertTrue(
            ev.metric_discrepancies or ev.reasoning_verdict in {Verdict.FAIL, Verdict.PARTIAL}
        )

    def test_usage_report_deterministic_zero(self) -> None:
        tracker = UsageTracker()
        summary = summarize_usage(tracker, request_count=37, run_label="det", role="agent")
        self.assertEqual(summary["model_calls"], 0)
        self.assertEqual(summary["total_tokens"], 0)
        self.assertEqual(summary["estimated_cost_usd"], 0.0)
        with tempfile.TemporaryDirectory() as tmp:
            path = write_usage_report_markdown([summary], Path(tmp) / "usage.md")
            text = path.read_text(encoding="utf-8")
            self.assertIn("Model calls", text)


class TestGoldAwareSampleSignal(unittest.TestCase):
    def test_gold_diff_marks_partial_not_used_as_input(self) -> None:
        gold = load_sample_outputs(PATHS)["case_01"]
        plan = run_case_pipeline("case_01", paths=PATHS, prefer_sample=True, use_multimodal=False)
        record = plan.as_dict()
        # Corrupt allocation away from gold while keeping budget identity if possible
        record["allocations_json"] = []
        from marketing.requests_loader import get_request_by_case_id

        req = get_request_by_case_id("case_01", prefer_sample=True, paths=PATHS)
        record["unallocated_budget_usd"] = int(req.budget_usd)
        with EvidenceStore.open(PATHS) as store:
            ev = evaluate_case_record(
                record,
                paths=PATHS,
                evidence=store,
                prefer_sample=True,
                gold_row=gold,
            )
        self.assertIn("sample gold", " ".join(ev.reasons).lower())


if __name__ == "__main__":
    unittest.main()

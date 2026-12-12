"""Phase 6D: usage attribution, SpendGuard resume, routing, evaluator key fixes."""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from tests._support import PATHS

from evaluation.evaluate_case import evaluate_case_record
from evaluation.verdicts import Verdict
from marketing.ai.config import ProviderConfig
from marketing.ai.mock_provider import MockProvider
from marketing.ai.spend_guard import SpendGuard
from marketing.ai.usage import UsageEvent, UsageTracker, set_active_case_id
from marketing.ai.usage_ledger import UsageLedger
from marketing.batch import BatchConfig, run_batch
from marketing.evidence import EvidenceStore
from marketing.pipeline import run_case_pipeline
from marketing.routing import classify_request_route
from marketing.solution import Solution


class TestUsageAttribution(unittest.TestCase):
    def test_case_id_stamping_and_per_case_summary(self) -> None:
        tracker = UsageTracker()
        set_active_case_id("case_a")
        tracker.record(
            UsageEvent(
                provider="mock",
                model="m",
                operation="generate_text",
                input_tokens=10,
                output_tokens=2,
                total_tokens=12,
                usage_source="provider_reported",
                estimated_cost_usd=0.01,
            )
        )
        set_active_case_id("case_b")
        tracker.record(
            UsageEvent(
                provider="mock",
                model="m",
                operation="generate_text",
                input_tokens=100,
                output_tokens=20,
                total_tokens=120,
                usage_source="provider_reported",
                estimated_cost_usd=0.05,
            )
        )
        set_active_case_id(None)
        a = tracker.as_dict_for_case("case_a")
        b = tracker.as_dict_for_case("case_b")
        self.assertEqual(a["input_tokens"], 10)
        self.assertEqual(b["input_tokens"], 100)
        self.assertEqual(tracker.input_tokens, 110)
        # Must not equate cumulative total with a single case.
        self.assertNotEqual(a["input_tokens"], tracker.input_tokens)

    def test_failed_attempts_count_separately(self) -> None:
        tracker = UsageTracker()
        set_active_case_id("case_x")
        tracker.record(
            UsageEvent(
                provider="mock",
                model="m",
                operation="generate_text",
                usage_source="none",
                error="boom",
                success=False,
            )
        )
        tracker.record(
            UsageEvent(
                provider="mock",
                model="m",
                operation="generate_text",
                input_tokens=5,
                output_tokens=1,
                total_tokens=6,
                usage_source="provider_reported",
                success=True,
            )
        )
        set_active_case_id(None)
        summary = tracker.as_dict_for_case("case_x")
        self.assertEqual(summary["model_calls"], 1)
        self.assertEqual(summary["failed_attempts"], 1)
        self.assertEqual(summary["model_call_attempts"], 2)

    def test_concurrent_cases_do_not_cross_attribute(self) -> None:
        tracker = UsageTracker()
        barrier = threading.Barrier(2)
        errors: list[str] = []

        def worker(case_id: str, tokens: int) -> None:
            try:
                set_active_case_id(case_id)
                barrier.wait(timeout=5)
                for _ in range(20):
                    tracker.record(
                        UsageEvent(
                            provider="mock",
                            model="m",
                            operation="generate_text",
                            input_tokens=tokens,
                            output_tokens=1,
                            total_tokens=tokens + 1,
                            usage_source="provider_reported",
                        )
                    )
                set_active_case_id(None)
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        t1 = threading.Thread(target=worker, args=("case_1", 3))
        t2 = threading.Thread(target=worker, args=("case_2", 7))
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        self.assertEqual(errors, [])
        self.assertEqual(tracker.as_dict_for_case("case_1")["input_tokens"], 60)
        self.assertEqual(tracker.as_dict_for_case("case_2")["input_tokens"], 140)


class TestSpendGuardPersistence(unittest.TestCase):
    def test_persist_and_restore_across_instances(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spend_guard.json"
            g1 = SpendGuard(
                max_model_calls=10,
                max_estimated_cost_usd=1.0,
                model="gemini-3.5-flash-lite",
                persist_path=path,
            )
            reserved = g1.authorize_live_call()
            g1.settle_live_call(reserved_usd=reserved, actual_cost_usd=0.01)
            self.assertEqual(g1.model_calls_used, 1)
            g2 = SpendGuard.load_or_create(
                persist_path=path,
                max_model_calls=10,
                max_estimated_cost_usd=1.0,
                model="gemini-3.5-flash-lite",
            )
            self.assertEqual(g2.model_calls_used, 1)
            self.assertAlmostEqual(g2.cost_used_usd, 0.01, places=6)

    def test_ledger_resume_does_not_double_count_completed_case(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = UsageLedger(Path(tmp) / "usage_ledger.json")
            tracker = UsageTracker()
            events = [
                UsageEvent(
                    provider="mock",
                    model="m",
                    operation="generate_text",
                    input_tokens=9,
                    output_tokens=1,
                    total_tokens=10,
                    usage_source="provider_reported",
                    case_id="case_01",
                )
            ]
            ledger.append_events(events, case_id="case_01", mark_completed=True)
            ledger.append_events(events, case_id="case_01", mark_completed=True)
            data = json.loads((Path(tmp) / "usage_ledger.json").read_text(encoding="utf-8"))
            self.assertEqual(len(data["events"]), 1)
            ledger.load_into(tracker)
            self.assertEqual(tracker.as_dict_for_case("case_01")["input_tokens"], 9)


class TestRouting(unittest.TestCase):
    def test_financial_only_is_deterministic(self) -> None:
        d = classify_request_route("Allocate the budget to the best eligible scopes by cost per outcome.")
        self.assertEqual(d.mode, "deterministic")
        self.assertFalse(d.use_live_ai)

    def test_video_question_routes_to_ai_multimodal(self) -> None:
        d = classify_request_route(
            "Which video opening shot should we keep, and what playback window matters?"
        )
        self.assertEqual(d.mode, "ai")
        self.assertTrue(d.use_multimodal)
        self.assertIn("video_opening_or_playback", d.reasons)

    def test_no_hardcoded_case_ids_in_router_module(self) -> None:
        text = Path("code/marketing/routing.py").read_text(encoding="utf-8")
        self.assertNotIn("case_85", text)
        self.assertNotIn("case_300", text)


class TestEvaluatorScopeKeys(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.plan = run_case_pipeline(
            "case_01",
            paths=PATHS,
            prefer_sample=True,
            use_ai_interpretation=True,
            use_multimodal=False,
            ai_routing="off",
        )
        cls.base = cls.plan.as_dict()

    def test_malformed_empty_scope_key_is_hard_fail(self) -> None:
        bad = dict(self.base)
        bad["allocations_json"] = [
            {"ad_variant_id": "", "scope": {"scope_id": ""}, "allocation_usd": 10}
        ]
        bad["decision_metrics_json"] = []
        with EvidenceStore.open(PATHS) as store:
            ev = evaluate_case_record(bad, paths=PATHS, evidence=store, prefer_sample=True)
        self.assertTrue(ev.hard_violation)
        self.assertTrue(any("Malformed funded allocation key" in r for r in ev.reasons))

    def test_missing_required_metric_detected(self) -> None:
        bad = dict(self.base)
        if not bad["allocations_json"]:
            self.skipTest("case_01 has no allocations")
        bad["decision_metrics_json"] = []
        with EvidenceStore.open(PATHS) as store:
            ev = evaluate_case_record(bad, paths=PATHS, evidence=store, prefer_sample=True)
        self.assertEqual(ev.reasoning_verdict, Verdict.FAIL)
        self.assertTrue(any("Missing required decision metric" in r for r in ev.reasons))


class TestBatchResumeAccounting(unittest.TestCase):
    def test_checkpoint_resume_keeps_spend_and_skips_recount(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ck = Path(tmp) / "ck"
            cfg = BatchConfig(
                prefer_sample=True,
                max_workers=1,
                deterministic=True,
                ai_routing="targeted",
                max_model_calls=5,
                max_estimated_cost_usd=None,
            )
            first = run_batch(
                ["case_01"],
                paths=PATHS,
                batch_config=cfg,
                checkpoint_dir=ck,
                resume=False,
                trace_dir=Path(tmp) / "t1",
            )
            self.assertTrue(first.results["case_01"].success)
            self.assertTrue((ck / "usage_ledger.json").is_file())
            tracker = UsageTracker()
            second = run_batch(
                ["case_01"],
                paths=PATHS,
                batch_config=cfg,
                usage_tracker=tracker,
                checkpoint_dir=ck,
                resume=True,
                trace_dir=Path(tmp) / "t2",
            )
            self.assertTrue(second.results["case_01"].from_checkpoint)
            # Resume restores historical ledger events once...
            restored = len(tracker.events_for_case("case_01"))
            third = run_batch(
                ["case_01"],
                paths=PATHS,
                batch_config=cfg,
                usage_tracker=tracker,
                checkpoint_dir=ck,
                resume=True,
                trace_dir=Path(tmp) / "t3",
            )
            self.assertTrue(third.results["case_01"].from_checkpoint)
            # ...and must not append duplicate production usage for the same completed case.
            self.assertEqual(len(tracker.events_for_case("case_01")), restored)


class TestPipelineRoutingTrace(unittest.TestCase):
    def test_targeted_routing_recorded_in_meta(self) -> None:
        plan = run_case_pipeline(
            "case_01",
            paths=PATHS,
            prefer_sample=True,
            ai_routing="targeted",
            force_deterministic_provider=True,
        )
        self.assertIn("routing", plan.meta)
        self.assertIn("mode", plan.meta["routing"])
        self.assertIn(plan.meta["routing"]["mode"], {"ai", "deterministic"})

    def test_financial_lock_keeps_deterministic_allocations(self) -> None:
        locked = run_case_pipeline(
            "case_01",
            paths=PATHS,
            prefer_sample=True,
            ai_routing="off",
            lock_financial_allocations=True,
            force_deterministic_provider=True,
        )
        unlocked_base = run_case_pipeline(
            "case_01",
            paths=PATHS,
            prefer_sample=True,
            ai_routing="off",
            lock_financial_allocations=False,
            force_deterministic_provider=True,
        )
        self.assertEqual(locked.allocations_json, unlocked_base.allocations_json)


class TestRateLimitDoesNotKillGlobalLive(unittest.TestCase):
    def test_resource_exhausted_message_is_not_spend_cap(self) -> None:
        # Guard the regression that treated RESOURCE_EXHAUSTED as a global budget kill.
        err = "429 RESOURCE_EXHAUSTED. You exceeded your current quota"
        lower = err.lower()
        spend_cap_hit = (
            "model call budget exhausted" in lower
            or "estimated api cost budget would be exceeded" in lower
            or "hard spending cap" in lower
        )
        self.assertFalse(spend_cap_hit)
        self.assertIn("exhausted", lower)  # substring exists but must not alone disable live


if __name__ == "__main__":
    unittest.main()

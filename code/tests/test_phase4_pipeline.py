"""Phase 4 pipeline / schema / token tracking tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from _support import PATHS

from marketing.ai.mock_provider import MockProvider
from marketing.ai.config import ProviderConfig
from marketing.pipeline import run_case_pipeline
from marketing.validate_claims import validate_output_record
from marketing.evidence import EvidenceStore
from marketing.context import build_case_context


class PipelineTests(unittest.TestCase):
    def test_full_output_record_schema_case_01(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            provider = MockProvider(
                config=ProviderConfig(provider="mock", enable_cache=False),
                responses={
                    "json": {
                        "hold_all_funding": False,
                        "items": [],
                        "creative_observation_requirements": [
                            {"description": "opening shot", "excerpt": "opening-shot"}
                        ],
                        "ab_comparison_requirements": [
                            {"description": "completed Boston comparison", "excerpt": "completed Boston comparison"}
                        ],
                    }
                },
            )
            # Fix question excerpt containment for mock payload — case_01 question includes these phrases.
            record = run_case_pipeline(
                "case_01",
                paths=PATHS,
                provider=provider,
                prefer_sample=True,
                use_ai_interpretation=True,
                use_multimodal=False,
                trace_dir=Path(tmp),
            )
            row = record.as_dict()
            for key in (
                "case_id",
                "allocations_json",
                "unallocated_budget_usd",
                "decision_metrics_json",
                "creative_recommendations_json",
                "comparisons_json",
                "evidence_refs_json",
                "rationale",
            ):
                self.assertIn(key, row)
            self.assertEqual(row["case_id"], "case_01")
            self.assertIsInstance(row["allocations_json"], list)
            self.assertTrue(any(c.get("status") == "analyzed" for c in row["comparisons_json"]))
            self.assertTrue((Path(tmp) / "case_01.json").is_file())
            self.assertIn("usage", record.meta)

    def test_token_tracking_distinguishes_mock(self) -> None:
        provider = MockProvider(config=ProviderConfig(provider="mock", enable_cache=False))
        record = run_case_pipeline(
            "case_30",
            paths=PATHS,
            provider=provider,
            prefer_sample=True,
            use_multimodal=False,
        )
        usage = record.meta.get("usage") or {}
        # Mock counts as estimated model calls; never invent provider_reported.
        for event in usage.get("events") or []:
            self.assertIn(event.get("usage_source"), {"estimated", "none"})

    def test_deterministic_mode_zero_model_calls(self) -> None:
        from marketing.ai.fallback import DeterministicFallbackProvider

        provider = DeterministicFallbackProvider(ProviderConfig(provider="fallback", enable_cache=False))
        record = run_case_pipeline(
            "case_02",
            paths=PATHS,
            provider=provider,
            prefer_sample=True,
            use_multimodal=False,
        )
        usage = record.meta.get("usage") or {}
        self.assertEqual(usage.get("model_calls"), 0)
        self.assertEqual(usage.get("total_tokens"), 0)

    def test_allocation_identity_preserved(self) -> None:
        from marketing.decision import decide_case

        decision = decide_case("case_01", paths=PATHS, prefer_sample=True)
        record = run_case_pipeline(
            "case_01",
            paths=PATHS,
            provider=MockProvider(config=ProviderConfig(provider="mock", enable_cache=False)),
            prefer_sample=True,
        )
        self.assertEqual(record.allocations_json, decision.allocations_json())
        self.assertEqual(record.unallocated_budget_usd, int(decision.unallocated_budget_usd)
                         if decision.unallocated_budget_usd == decision.unallocated_budget_usd.to_integral_value()
                         else float(decision.unallocated_budget_usd))

    def test_validate_output_record_on_pipeline(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            record = run_case_pipeline(
                "case_01",
                paths=PATHS,
                evidence=store,
                provider=MockProvider(config=ProviderConfig(provider="mock", enable_cache=False)),
            )
            ctx = build_case_context("case_01", paths=PATHS, evidence=store, prefer_sample=True)
            result = validate_output_record(
                record.as_dict(),
                request=ctx.request,
                evidence=store,
                paths=PATHS,
            )
            # Budget identity must pass; source_id soft filtering may leave warnings/errors reduced.
            self.assertFalse(any("Budget identity" in e for e in result.errors))


if __name__ == "__main__":
    unittest.main()

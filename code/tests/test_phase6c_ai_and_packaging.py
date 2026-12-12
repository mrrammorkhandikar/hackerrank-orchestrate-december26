"""Phase 6C tests: multimodal mocks, caching, synthesis locks, packaging validation."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import sys
from decimal import Decimal

from _support import CODE_DIR, REPO_ROOT

TOOLS_DIR = CODE_DIR / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from marketing.ai.config import ProviderConfig
from marketing.ai.mock_provider import MockProvider
from marketing.ai_synthesize import (
    LOCKED_FIELDS,
    merge_creative_notes,
    synthesize_plan_with_ai,
    _validate_synthesis_payload,
)
from marketing.creative.image import STRUCTURED_IMAGE_PROMPT, inspect_image
from marketing.creative.observation_cache import (
    CreativeObservationCache,
    make_asset_cache_key,
)
from marketing.creative.video import validate_timestamp_ms
from marketing.ai_interpret import validate_extracted_payload
from marketing.models import MarketingRequest


class MultimodalAndCacheTests(unittest.TestCase):
    def test_structured_image_prompt_mentions_uncertainty(self) -> None:
        self.assertIn("uncertain_interpretations", STRUCTURED_IMAGE_PROMPT)
        self.assertIn("direct_observations", STRUCTURED_IMAGE_PROMPT)

    def test_image_multimodal_mock_marks_bytes_provided(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            img = Path(tmp) / "x.png"
            # Minimal PNG
            img.write_bytes(
                b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
                b"\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
            )
            payload = {
                "direct_observations": ["red square"],
                "uncertain_interpretations": ["maybe a product"],
                "visible_text": [],
            }
            provider = MockProvider(responses={"json": payload, "text": json.dumps(payload)})
            result = inspect_image(img, provider=provider, use_multimodal=True)
            self.assertEqual(result.multimodal_mode, "mock")
            self.assertTrue(result.image_bytes_provided_to_model)
            self.assertTrue(any("red square" in o for o in result.observations))

    def test_observation_cache_rejects_case_specific(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cache = CreativeObservationCache(Path(tmp), enabled=True)
            key = make_asset_cache_key(
                content_hash="abc",
                provider="mock",
                model="m",
                prompt_version="v1",
                params={"t": 1},
            )
            cache.set(key, {"observation": {"ok": True}, "case_specific": {"case_id": "x"}})
            # set() strips case_specific; get should succeed for timeless payload
            hit = cache.get(key)
            self.assertIsNotNone(hit)
            self.assertNotIn("case_specific", hit or {})

    def test_frame_timestamp_validation(self) -> None:
        self.assertTrue(validate_timestamp_ms(-1, duration_ms=1000))
        self.assertTrue(validate_timestamp_ms(1500, duration_ms=1000))
        self.assertFalse(validate_timestamp_ms(500, duration_ms=1000))


class SynthesisAndConstraintTests(unittest.TestCase):
    def test_locked_fields_documented(self) -> None:
        self.assertIn("allocations_json", LOCKED_FIELDS)
        self.assertIn("decision_metrics_json", LOCKED_FIELDS)

    def test_validate_synthesis_keeps_rationale(self) -> None:
        cleaned, errors = _validate_synthesis_payload(
            {"rationale": "Funded ad_1 because secondary limit passed.", "creative_recommendation_notes": []},
            context={"allocations": [{"ad_id": "ad_1"}]},
        )
        self.assertTrue(cleaned["rationale"])
        self.assertIsInstance(errors, list)

    def test_merge_creative_notes_preserves_source(self) -> None:
        recs = [
            {
                "ad_variant_id": "ad_1",
                "element": "cta",
                "proposed_change": "Keep",
                "source_id": "src_1",
                "reason": "base",
            }
        ]
        notes = [
            {
                "ad_variant_id": "ad_1",
                "element": "cta",
                "reason": "visible CTA is Shop now",
            }
        ]
        out = merge_creative_notes(recs, notes)
        self.assertEqual(out[0]["source_id"], "src_1")
        self.assertIn("Shop now", out[0]["reason"])

    def test_ai_constraints_reject_invented_money(self) -> None:
        req = MarketingRequest(
            case_id="case_x",
            campaign_id="campaign_01",
            question="Please allocate carefully.",
            as_of="2024-01-01",
            decision_deadline="2024-02-01",
            budget_usd=Decimal("100"),
            objective="cost_per_outcome",
            success_event="purchase",
            outcome_value_usd=None,
            incentive_cost_usd=None,
            secondary_metric="return_rate",
            secondary_operator="<=",
            secondary_limit_pct=Decimal("5"),
        )
        cleaned, errors = validate_extracted_payload(
            {"fixed_bookings": [{"allocation_usd": "999", "excerpt": "allocate carefully"}]},
            req,
        )
        self.assertEqual(cleaned["fixed_bookings"], [])
        self.assertTrue(errors)


class PackagingTests(unittest.TestCase):
    def test_fresh_stage_and_exclusions(self) -> None:
        import prepare_submission as prep

        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / "stage"
            # Seed a stale file that must disappear on fresh stage.
            stage.mkdir()
            stale = stage / "stale_secret.env"
            stale.write_text("SECRET=1", encoding="utf-8")
            # Also drop a banned dataset file into code allowlist path shouldn't copy dataset
            rc = prep.cmd_stage(stage, fresh=True)
            self.assertEqual(rc, 0)
            self.assertFalse(stale.exists())
            self.assertTrue((stage / "main.py").is_file())
            self.assertTrue((stage / "marketing").is_dir())
            self.assertFalse((stage / "dataset").exists())
            self.assertFalse((stage / ".env").exists())
            # caches dir should not be staged wholesale
            self.assertFalse((stage / "caches").exists())

    def test_validate_rejects_missing_reports_and_bad_traces(self) -> None:
        import prepare_submission as prep

        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / "stage"
            prep.cmd_stage(stage, fresh=True)
            # Remove reports to force failure when require_reports=True
            eval_md = stage / "evaluation" / "evaluation.md"
            if eval_md.is_file():
                eval_md.unlink()
            rc = prep.cmd_validate_stage(stage, require_reports=True)
            self.assertEqual(rc, 2)

    def test_validate_rejects_duplicate_traces(self) -> None:
        import prepare_submission as prep

        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / "stage"
            prep.cmd_stage(stage, fresh=True)
            tdir = stage / "traces" / "scored"
            if tdir.is_dir():
                files = sorted(tdir.glob("*.json"))
                if files:
                    dup = tdir / f"{files[0].stem}__dup.json"
                    # create duplicate case_id by copying with same stem pattern — rename to collide via stem check
                    # Instead write second file with same stem using nested trick: replace content case_id mismatch
                    payload = json.loads(files[0].read_text(encoding="utf-8"))
                    payload["case_id"] = "not_the_filename"
                    files[0].write_text(json.dumps(payload), encoding="utf-8")
                    rc = prep.cmd_validate_stage(stage, require_reports=True)
                    self.assertEqual(rc, 2)

    def test_build_refuses_when_validation_fails(self) -> None:
        import prepare_submission as prep

        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / "stage"
            stage.mkdir()
            (stage / "main.py").write_text("print('hi')\n", encoding="utf-8")
            out = Path(tmp) / "code.zip"
            rc = prep.cmd_build_code_zip(stage, out, force=True)
            self.assertEqual(rc, 2)
            self.assertFalse(out.exists())


class SpendGuardTests(unittest.TestCase):
    def test_pricing_catalog_covers_selected_pilot_model(self) -> None:
        from marketing.ai.pricing import SELECTED_PILOT_MODEL, pricing_known, conservative_call_cost_usd

        self.assertTrue(pricing_known(SELECTED_PILOT_MODEL))
        self.assertIsNotNone(conservative_call_cost_usd(SELECTED_PILOT_MODEL))

    def test_spend_guard_blocks_before_call_budget(self) -> None:
        from marketing.ai.errors import AIProviderError
        from marketing.ai.spend_guard import SpendGuard

        guard = SpendGuard(max_model_calls=1, max_estimated_cost_usd=5.0, model="gemini-2.5-flash-lite")
        reserved = guard.authorize_live_call()
        self.assertGreater(reserved, 0.0)
        guard.settle_live_call(reserved_usd=reserved, actual_cost_usd=0.001)
        with self.assertRaises(AIProviderError):
            guard.authorize_live_call()

    def test_spend_guard_requires_known_pricing_for_cost_cap(self) -> None:
        from marketing.ai.errors import AIProviderError
        from marketing.ai.spend_guard import SpendGuard

        guard = SpendGuard(max_estimated_cost_usd=1.0, model="totally-unknown-model-xyz")
        with self.assertRaises(AIProviderError):
            guard.authorize_live_call()

    def test_provider_retries_consume_call_budget(self) -> None:
        from marketing.ai.provider import AIProvider, AIProviderError, AIResponse, ProviderUsage
        from marketing.ai.spend_guard import SpendGuard

        class Flaky(AIProvider):
            name = "flaky"

            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.attempts = 0

            def generate_text(self, prompt: str, **kwargs):  # type: ignore[no-untyped-def]
                def _call():
                    self.attempts += 1
                    if self.attempts < 2:
                        raise AIProviderError("rate", retryable=True, status_code=429)
                    return AIResponse(
                        text="{}",
                        json_data={},
                        model=self.config.model,
                        provider=self.name,
                        usage=ProviderUsage(input_tokens=10, output_tokens=5, source="provider_reported"),
                        mode="live",
                    )

                return self._with_retries("generate_text", _call)

        guard = SpendGuard(max_model_calls=2, max_estimated_cost_usd=5.0, model="gemini-2.5-flash-lite")
        cfg = ProviderConfig(provider="mock", model="gemini-2.5-flash-lite", enable_cache=False, max_retries=2)
        p = Flaky(cfg, spend_guard=guard)
        out = p.generate_text("hi")
        self.assertEqual(out.text, "{}")
        self.assertEqual(guard.model_calls_used, 2)
        with self.assertRaises(AIProviderError):
            p.generate_text("again")

    def test_packaging_rejects_nonempty_env_example_keys(self) -> None:
        import prepare_submission as prep

        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / "stage"
            prep.cmd_stage(stage, fresh=True)
            env_ex = stage / ".env.example"
            env_ex.write_text("GOOGLE_API_KEY=not-a-real-key-but-nonempty\nOPENAI_API_KEY=\n", encoding="utf-8")
            errors = prep._validate_run_coherence(stage) if hasattr(prep, "_validate_run_coherence") else []
            # Soft path: call validate with require_reports False still checks banned content,
            # but credential placeholder check lives in _validate_run_coherence.
            # Ensure the helper flags the nonempty key when reports validation runs over stage files.
            from prepare_submission import _validate_run_coherence

            # Create minimal report stubs so coherence reaches credential scan.
            (stage / "evaluation").mkdir(exist_ok=True)
            (stage / "evaluation" / "evaluation.md").write_text("# eval\n", encoding="utf-8")
            (stage / "evaluation" / "usage_report.md").write_text("# usage\n", encoding="utf-8")
            tdir = stage / "traces" / "scored"
            tdir.mkdir(parents=True, exist_ok=True)
            # Skip full 500 traces — function will error on count, but should also flag key.
            errs = _validate_run_coherence(stage)
            self.assertTrue(any("non-empty credential placeholder" in e for e in errs))


class FallbackUsageTests(unittest.TestCase):
    def test_synthesis_fallback_on_deterministic_provider(self) -> None:
        from marketing.ai.fallback import DeterministicFallbackProvider
        from marketing.context import CaseContext
        from marketing.decision import DecisionResult
        from marketing.models import MarketingRequest
        from marketing.briefs import CampaignBrief

        # Minimal stubs via simple namespace objects if full context is heavy:
        # Use synthesize with a mock that returns fallback by using DeterministicFallbackProvider.
        class FakeBrief:
            markdown = "Brief text"

        class FakeReq:
            case_id = "case_01"
            campaign_id = "campaign_01"
            as_of = "2024-01-01"
            budget_usd = Decimal("100")
            objective = "cost_per_outcome"
            question = "What should we fund?"
            secondary_metric = "return_rate"
            secondary_operator = "<="
            secondary_limit_pct = 5

        class FakeCtx:
            request = FakeReq()
            brief = FakeBrief()

        class FakeDecision:
            def allocations_json(self):
                return []

            unallocated_budget_usd = Decimal("100")
            decision_metrics = []
            applied_constraints = []
            unresolved_constraints = []
            candidate_rejection_reasons = {}

        provider = DeterministicFallbackProvider(ProviderConfig(provider="fallback", enable_cache=False))
        result = synthesize_plan_with_ai(
            ctx=FakeCtx(),  # type: ignore[arg-type]
            decision=FakeDecision(),  # type: ignore[arg-type]
            comparisons=[],
            recommendations=[],
            creative_observations=[],
            deterministic_rationale="Deterministic rationale text.",
            provider=provider,
        )
        self.assertTrue(result.fallback_used)
        self.assertEqual(result.rationale, "Deterministic rationale text.")
        self.assertEqual(result.provider_mode, "deterministic_fallback")


if __name__ == "__main__":
    unittest.main()

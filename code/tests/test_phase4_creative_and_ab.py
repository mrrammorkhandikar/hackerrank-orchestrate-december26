"""Phase 4 creative inspection + A/B + proposed test tests."""

from __future__ import annotations

import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest import mock

from _support import PATHS

from marketing.ai.mock_provider import MockProvider
from marketing.comparisons import analyze_completed_comparison, collect_analyzed_comparisons_for_case
from marketing.creative.image import inspect_image
from marketing.creative.inspect import inspect_ad_creative
from marketing.creative.video import detect_ffmpeg, validate_timestamp_ms
from marketing.evidence import EvidenceStore
from marketing.media import media_paths_for_ad
from marketing.models import MarketingRequest
from marketing.propose import build_proposed_comparison, extract_test_pricing_from_question, ProposedTestSpec
from marketing.validate_claims import validate_comparison_objects, validate_test_cost_math


def _req(**overrides) -> MarketingRequest:
    base = {
        "case_id": "case_01",
        "campaign_id": "campaign_03",
        "question": "Divide the budget using the completed Boston comparison.",
        "as_of": "2026-06-15",
        "decision_deadline": "2026-06-20",
        "budget_usd": "180",
        "objective": "cost_per_outcome",
        "success_event": "fulfilled_first_app_order",
        "outcome_value_usd": "",
        "incentive_cost_usd": "",
        "secondary_metric": "seven_day_uninstall_rate",
        "secondary_operator": "<=",
        "secondary_limit_pct": "10",
    }
    base.update({k: str(v) if v is not None else "" for k, v in overrides.items()})
    return MarketingRequest.from_csv_row(base)


class CreativeTests(unittest.TestCase):
    def test_media_path_normalization_carousel_order(self) -> None:
        raw = "media/a.jpg\nmedia/b.jpg\nmedia/c.jpg"
        paths = media_paths_for_ad(raw)
        self.assertEqual(paths, ["media/a.jpg", "media/b.jpg", "media/c.jpg"])

    def test_image_inspection_does_not_infer_from_filename(self) -> None:
        # Find any existing image under dataset/media
        media_root = PATHS.dataset_dir / "media"
        image = None
        for p in media_root.rglob("*"):
            if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"} and p.is_file():
                image = p
                break
        if image is None:
            self.skipTest("No image asset in dataset/media")
        result = inspect_image(image, use_multimodal=False)
        self.assertTrue(result.exists)
        self.assertFalse(result.as_dict()["inferred_from_filename"])
        self.assertNotIn(image.stem.lower(), " ".join(result.observations).lower() if "cup" in image.stem.lower() else "ok")

    def test_image_mock_multimodal_labeled(self) -> None:
        media_root = PATHS.dataset_dir / "media"
        image = next(
            (p for p in media_root.rglob("*") if p.suffix.lower() in {".png", ".jpg", ".jpeg"} and p.is_file()),
            None,
        )
        if image is None:
            self.skipTest("No image asset")
        provider = MockProvider(responses={"text": "A cup on a table with text Offer"})
        result = inspect_image(image, provider=provider, use_multimodal=True)
        self.assertEqual(result.multimodal_mode, "mock")
        self.assertTrue(any("Mock multimodal" in o for o in result.observations))

    def test_video_timestamp_validation(self) -> None:
        errs = validate_timestamp_ms(5000, duration_ms=4000)
        self.assertTrue(errs)
        errs = validate_timestamp_ms(1000, duration_ms=4000, window_end_ms=500)
        self.assertTrue(any("before" in e for e in errs))
        self.assertEqual(validate_timestamp_ms(0, duration_ms=4000, window_end_ms=1000), [])

    def test_ffmpeg_detection(self) -> None:
        tools = detect_ffmpeg()
        # Availability is environmental; just ensure API works.
        self.assertTrue(hasattr(tools, "available"))

    def test_inspect_ad_preserves_carousel_order(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            # Find an ad with newline media_path if any; else text-only is fine.
            ads = store.get_ads_by_campaign("campaign_22")
            ad = next((a for a in ads if a.get("media_path") and "\n" in str(a.get("media_path"))), None)
            if ad is None:
                ad = next((a for a in ads if a.get("media_path")), None)
            if ad is None:
                self.skipTest("No media ad found")
            obs = inspect_ad_creative(ad, paths=PATHS, use_multimodal=False)
            orders = [a.get("order") for a in obs.assets]
            self.assertEqual(orders, list(range(len(orders))))


class ABTests(unittest.TestCase):
    def test_future_comparison_excluded(self) -> None:
        comparison = {
            "comparison_id": "ab-test_future",
            "changed_element": "copy",
            "held_fixed": "audience",
            "available_for_decision": False,
            "cutoff_status": "future",
            "arms": [
                {"arm_id": "arm_01", "delivery_ids": ["d1"]},
                {"arm_id": "arm_02", "delivery_ids": ["d2"]},
            ],
        }
        out = analyze_completed_comparison(comparison, request=_req(), evidence=mock.Mock())
        self.assertIsNone(out)

    def test_multi_factor_attribution_restricted(self) -> None:
        comparison = {
            "comparison_id": "ab-test_x",
            "changed_element": "flavor, composition",
            "held_fixed": "audience, placement",
            "available_for_decision": True,
            "cutoff_status": "confirmed",
            "arms": [
                {"arm_id": "arm_01", "delivery_ids": []},
                {"arm_id": "arm_02", "delivery_ids": []},
            ],
        }
        out = analyze_completed_comparison(comparison, request=_req(), evidence=mock.Mock())
        self.assertIsNotNone(out)
        assert out is not None
        self.assertFalse(out["_isolates_element"])
        self.assertIn("Multiple factors changed", out["finding"])

    def test_case_01_completed_comparison_reconstruction(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            req = _req()
            # Use deliveries for case scopes via completed comparisons helper.
            from marketing.context import build_case_context

            ctx = build_case_context("case_01", paths=PATHS, evidence=store, prefer_sample=True)
            deliveries = store.get_deliveries_for_scopes(ctx.scope_ids(), as_of=req.as_of)
            ids = [str(d["delivery_id"]) for d in deliveries]
            analyzed = collect_analyzed_comparisons_for_case(
                delivery_ids=ids, request=req, evidence=store
            )
            self.assertTrue(any(c.get("comparison_id") == "ab-test_01" for c in analyzed))
            hit = next(c for c in analyzed if c.get("comparison_id") == "ab-test_01")
            self.assertEqual(hit["status"], "analyzed")
            self.assertEqual(len(hit["arms"]), 2)
            self.assertIn("finding", hit)

    def test_proposed_test_cost_and_budget(self) -> None:
        req = _req(budget_usd="150", question="Reserve $25 of media for each arm.")
        pricing = extract_test_pricing_from_question(req.question)
        self.assertEqual(pricing.get("price_per_arm_usd"), "25")
        spec = ProposedTestSpec(
            arms=["A", "B"],
            varied=["copy"],
            held_fixed=["audience"],
            decision_rule="Switch if cheaper and secondary holds.",
            price_per_arm_usd=Decimal("25"),
        )
        obj = build_proposed_comparison(
            spec, request=req, unallocated_after_rollout_usd=Decimal("60")
        )
        self.assertEqual(obj["estimated_cost_usd"], 50)
        self.assertEqual(obj["available_for_test_usd"], 60)
        self.assertTrue(obj["fits_budget"])
        # Does not subtract from unallocated in caller — only reports availability.
        self.assertEqual(validate_test_cost_math(obj), [])

        obj2 = build_proposed_comparison(
            spec, request=req, unallocated_after_rollout_usd=Decimal("30")
        )
        self.assertFalse(obj2["fits_budget"])

    def test_proposed_deadline_feasibility(self) -> None:
        req = _req(as_of="2026-06-01", question="Need result by 2026-06-20 after 5 day delivery and 5 day reporting.")
        spec = ProposedTestSpec(
            arms=["A", "B"],
            varied=["opening"],
            held_fixed=["audience"],
            decision_rule="Switch if better.",
            delivery_days=5,
            reporting_days=5,
            result_deadline="2026-06-20",
        )
        obj = build_proposed_comparison(
            spec, request=req, unallocated_after_rollout_usd=Decimal("100")
        )
        self.assertIn("fits_deadline", obj)
        self.assertTrue(obj["fits_deadline"])

        spec.result_deadline = "2026-06-05"
        obj_bad = build_proposed_comparison(
            spec, request=req, unallocated_after_rollout_usd=Decimal("100")
        )
        self.assertFalse(obj_bad["fits_deadline"])

    def test_comparison_schema_validation(self) -> None:
        errors = validate_comparison_objects(
            [{"status": "proposed", "comparison_id": None, "arms": ["A", "B"], "varied": ["x"], "held_fixed": ["y"]}]
        )
        self.assertTrue(any("decision_rule" in e for e in errors))


class PeerAndClaimTests(unittest.TestCase):
    def test_peer_never_funded_note(self) -> None:
        from marketing.peers import PeerAssessment

        p = PeerAssessment(ad_id="ad_peer", comparable=False, use_as="inspiration")
        self.assertIn("never", p.as_dict()["note"].lower())

    def test_unsupported_creative_claim_rejected_via_missing_path(self) -> None:
        from marketing.validate_claims import validate_creative_paths

        errors = validate_creative_paths(["media/does_not_exist_xyz.png"], paths=PATHS)
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()

"""Phase 6D.1 semantic correction regression tests (generalizable; no production case-ID hardcoding)."""

from __future__ import annotations

import unittest

from _support import PATHS

from marketing.context import build_case_context
from marketing.creative.text import inspect_text_creative, _guess_language
from marketing.evidence import EvidenceStore
from marketing.models import MarketingRequest
from marketing.peers import analyze_peers_for_case
from marketing.pipeline import run_case_pipeline
from marketing.recommendations import (
    build_creative_recommendations,
    question_asks_visual_still_or_image,
    recommendations_from_peer_borrow,
    recommendations_from_still_or_image,
)


def _req(question: str, **overrides) -> MarketingRequest:
    base = {
        "case_id": "case_test",
        "campaign_id": "campaign_03",
        "question": question,
        "as_of": "2026-06-15",
        "decision_deadline": "2026-06-20",
        "budget_usd": "130",
        "objective": "cost_per_outcome",
        "success_event": "first_fulfilled_attributed_app_order",
        "outcome_value_usd": "",
        "incentive_cost_usd": "",
        "secondary_metric": "seven_day_uninstall_rate",
        "secondary_operator": "<=",
        "secondary_limit_pct": "10",
    }
    base.update({k: str(v) if v is not None else "" for k, v in overrides.items()})
    return MarketingRequest.from_csv_row(base)


class StillImageMatcherTests(unittest.TestCase):
    def test_spend_still_makes_sense_is_not_visual(self) -> None:
        q = (
            "Can we use New Balance to set an engagement target? "
            "Which client spend still makes sense for retained orders?"
        )
        self.assertFalse(question_asks_visual_still_or_image(q))
        recs = recommendations_from_still_or_image(
            ad_id="ad_92", observation=None, request=_req(q)
        )
        self.assertEqual(recs, [])

    def test_shoe_still_match_is_visual_without_cup_template(self) -> None:
        q = (
            "Matching the current handoff to the actual shoe still before choosing a budget plan. "
            "Identify the matching inventory-approved still."
        )
        self.assertTrue(question_asks_visual_still_or_image(q))
        recs = recommendations_from_still_or_image(
            ad_id="ad_219", observation=None, request=_req(q)
        )
        self.assertTrue(recs)
        text = recs[0]["proposed_change"].lower()
        self.assertNotIn("cup count", text)
        self.assertNotIn("flavor", text)
        self.assertIn("inventory-approved still", text)

    def test_explicit_cup_framing_keeps_cup_path(self) -> None:
        q = "Should we change the cup count framing on the product still?"
        recs = recommendations_from_still_or_image(
            ad_id="ad_x", observation=None, request=_req(q)
        )
        self.assertTrue(recs)
        self.assertIn("cup count", recs[0]["proposed_change"].lower())


class PeerInspirationTests(unittest.TestCase):
    def test_peer_recommendation_requires_citation_or_disclosure(self) -> None:
        from marketing.peers import PeerAssessment

        empty = recommendations_from_peer_borrow(
            request=_req("Suggest one idea from the peer creative and cite the detail."),
            peer_assessments=[PeerAssessment(ad_id="ad_peer", comparable=False)],
            client_ad_id="ad_client",
        )
        self.assertEqual(len(empty), 1)
        self.assertIn("no inspectable peer", empty[0]["proposed_change"].lower())

        grounded = recommendations_from_peer_borrow(
            request=_req("Suggest one idea from the peer creative and cite the detail."),
            peer_assessments=[
                PeerAssessment(
                    ad_id="ad_peer",
                    comparable=False,
                    observations=["CTA=Get Directions", "Offer/headline excerpt: Take up to 40% off"],
                )
            ],
            client_ad_id="ad_client",
        )
        self.assertEqual(len(grounded), 1)
        self.assertIsNotNone(grounded[0]["reference"])
        self.assertIn("peer:ad_peer", grounded[0]["reference"])
        self.assertIn("Get Directions", grounded[0]["proposed_change"])
        self.assertIn("Do not fund the peer", grounded[0]["proposed_change"])

    def test_catalog_peer_ads_yield_observations(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            ctx = build_case_context("case_68", paths=PATHS, evidence=store, prefer_sample=False)
            assessments = analyze_peers_for_case(
                peer_summaries=[],
                client_summaries=[],
                request=ctx.request,
                evidence=store,
                paths=PATHS,
                inspect_media=False,
                peer_ads=ctx.peer_ads,
                max_inspect=2,
            )
            self.assertTrue(assessments)
            self.assertTrue(assessments[0].observations)
            self.assertTrue(
                any("CTA=" in o or "excerpt" in o.lower() or "Copy" in o for o in assessments[0].observations)
            )


class LanguageSignalTests(unittest.TestCase):
    def test_latin_script_not_labeled_english_by_default(self) -> None:
        self.assertEqual(_guess_language("!!!@@@"), "unknown")
        # Spanish markers (brand English tokens may yield mixed — never "english" alone)
        self.assertIn(
            _guess_language("Prueba el flujo de Payment Link en modo de prueba."),
            {"spanish_latin_script", "mixed_latin_script"},
        )
        self.assertEqual(
            _guess_language("Prueba el flujo en modo de prueba y comparte tu enlace."),
            "spanish_latin_script",
        )
        # English markers without Spanish
        self.assertEqual(
            _guess_language("Try the Payment Link workflow in test mode before checkout."),
            "english_latin_script",
        )
        # Undetermined latin (no strong markers)
        self.assertEqual(_guess_language("XYZ QQQ"), "latin_script_undetermined")

    def test_language_alignment_compares_audience_setting(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            plan = run_case_pipeline(
                "case_642",
                paths=PATHS,
                evidence=store,
                prefer_sample=False,
                use_multimodal=False,
                use_ai_synthesis=False,
                force_deterministic_provider=True,
                ai_routing="off",
                lock_financial_allocations=True,
            )
            elements = [r.get("element") for r in plan.creative_recommendations_json]
            self.assertIn("language alignment", elements)
            lang = next(r for r in plan.creative_recommendations_json if r.get("element") == "language alignment")
            text = (lang.get("proposed_change") or "").lower()
            self.assertIn("audience language setting", text)
            self.assertIn("latin script alone is not proof", text)
            ref = str(lang.get("reference") or "")
            self.assertIn("audience=", ref)


class VideoFallbackTests(unittest.TestCase):
    def test_opening_uses_campaign_ad_with_segments_when_funded_lacks_media(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            plan = run_case_pipeline(
                "case_236",
                paths=PATHS,
                evidence=store,
                prefer_sample=False,
                use_multimodal=False,
                use_ai_synthesis=False,
                force_deterministic_provider=True,
                ai_routing="off",
                lock_financial_allocations=True,
            )
            self.assertTrue(plan.creative_recommendations_json)
            opening = [
                r
                for r in plan.creative_recommendations_json
                if r.get("element") == "video opening"
            ]
            self.assertTrue(opening)
            self.assertIsNotNone(opening[0].get("reference"))
            self.assertRegex(str(opening[0]["reference"]), r"\d{2}:\d{2}")
            # Funded allocation unchanged path still books ad_12; creative may cite ad_13 segments.
            alloc_ads = {a["ad_variant_id"] for a in plan.allocations_json}
            self.assertIn("ad_12", alloc_ads)
            change = (opening[0].get("proposed_change") or "").lower()
            self.assertIn("segment", change)
            self.assertNotIn("cup count", change)


class UnallocatedEvidenceTests(unittest.TestCase):
    def test_full_unallocated_states_change_condition(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            plan = run_case_pipeline(
                "case_282",
                paths=PATHS,
                evidence=store,
                prefer_sample=False,
                use_multimodal=False,
                use_ai_synthesis=False,
                force_deterministic_provider=True,
                ai_routing="off",
                lock_financial_allocations=True,
            )
            self.assertEqual(plan.allocations_json, [])
            rat = (plan.rationale or "").lower()
            self.assertIn("additional evidence that would change the plan", rat)
            self.assertTrue(
                "confirmed primary" in rat
                or "eligible" in rat
                or "net contribution" in rat
            )


class PeerCaseRegressionTests(unittest.TestCase):
    def test_peer_case_emits_grounded_reference(self) -> None:
        with EvidenceStore.open(PATHS) as store:
            plan = run_case_pipeline(
                "case_68",
                paths=PATHS,
                evidence=store,
                prefer_sample=False,
                use_multimodal=False,
                use_ai_synthesis=False,
                force_deterministic_provider=True,
                ai_routing="off",
                lock_financial_allocations=True,
            )
            peer_recs = [
                r
                for r in plan.creative_recommendations_json
                if "peer" in str(r.get("element") or "").lower()
                or "peer:" in str(r.get("reference") or "")
            ]
            self.assertTrue(peer_recs)
            self.assertIsNotNone(peer_recs[0].get("reference"))
            self.assertIn("peer:", str(peer_recs[0]["reference"]))
            # No cup-template false positive from "spend still makes sense"
            for r in plan.creative_recommendations_json:
                self.assertNotIn("cup count", (r.get("proposed_change") or "").lower())
                self.assertNotIn("flavor", (r.get("proposed_change") or "").lower())


if __name__ == "__main__":
    unittest.main()

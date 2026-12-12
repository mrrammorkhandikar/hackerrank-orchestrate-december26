"""Evidence-grounded creative recommendation builder."""

from __future__ import annotations

import re
from typing import Any

from .creative.inspect import CreativeObservation
from .evidence import EvidenceStore
from .models import MarketingRequest
from .peers import PeerAssessment, peer_inspired_recommendation


def _ms_to_timestamp(ms: int) -> str:
    total_sec = ms / 1000.0
    minutes = int(total_sec // 60)
    seconds = total_sec - minutes * 60
    if minutes:
        return f"{minutes:02d}:{seconds:04.1f}".rstrip("0").rstrip(".")
    return f"{seconds:04.1f}s" if seconds < 10 else f"00:{seconds:04.1f}"


def _format_window(start_ms: int, end_ms: int) -> str:
    def fmt(ms: int) -> str:
        s = ms / 1000.0
        whole = int(s)
        frac = int(round((s - whole) * 10))
        mm, ss = divmod(whole, 60)
        if frac:
            return f"{mm:02d}:{ss:02d}.{frac}"
        return f"{mm:02d}:{ss:02d}"

    return f"{fmt(start_ms)}–{fmt(end_ms)}"


# Visual still / image asks — exclude ordinary English "still" (e.g. "spend still makes sense").
_VISUAL_STILL_OR_IMAGE = re.compile(
    r"\b("
    r"the still|product still|shoe still|matched still|image still|still image|"
    r"inventory-approved still|actual \w+ still|matching \w+ still|still before|"
    r"photo|composition|thumbnail|product card|carousel|picture|"
    r"framing|cup(?:\s+count)?|flavor"
    r")\b|"
    r"\b(image|images)\b",
    re.I,
)
_NON_VISUAL_STILL = re.compile(
    r"\b(spend|budget|funding|money|allocation|client spend)\s+still\b|"
    r"\bstill\s+(makes sense|eligible|available|open|pending)\b",
    re.I,
)
_CUP_OR_FRAMING = re.compile(r"\b(cup(?:\s+count)?|framing|flavor)\b", re.I)
_LANGUAGE_ASK = re.compile(
    r"\b("
    r"language|translation|locale|bilingual|localized|localisation|localization|"
    r"english|spanish|french|german|portuguese|telugu|hindi|mandarin|chinese"
    r")\b",
    re.I,
)
_PEER_ASK = re.compile(r"\b(peer|borrow|competitor|inspire|inspired)\b", re.I)
_OPENING_ASK = re.compile(
    r"\b(opening|timestamp|video|shot|scene|playback|clip|segment)\b",
    re.I,
)


def question_asks_visual_still_or_image(question: str | None) -> bool:
    """True only for visual still/image/composition asks, not 'spend still makes sense'."""
    q = question or ""
    if _VISUAL_STILL_OR_IMAGE.search(q):
        return True
    # Bare "still" alone is not enough when non-visual spend phrasing dominates.
    if re.search(r"\bstill\b", q, re.I) and not _NON_VISUAL_STILL.search(q):
        # Require nearby visual nouns to avoid false positives.
        return bool(
            re.search(
                r"\b(still)\b.{0,40}\b(image|photo|frame|creative|asset|match|handoff|inventory)\b|"
                r"\b(image|photo|frame|creative|asset|match|handoff|inventory)\b.{0,40}\b(still)\b",
                q,
                re.I,
            )
        )
    return False


def recommendations_from_segments(
    *,
    ad_id: str,
    segments: list[dict[str, Any]],
    request: MarketingRequest,
    video_duration_ms: int | None = None,
) -> list[dict[str, Any]]:
    """Recommend moving a high-CTA segment to the opening when evidence supports it.

    Segment rows are performance statistics (CTA clicks / playbacks), not direct
    visual/audio observations of the clip. Timestamps stay within reported windows
    and optional media duration.
    """
    if not segments:
        return []
    # Rank by cta_clicks / playbacks when available.
    scored: list[tuple[float, dict[str, Any]]] = []
    for seg in segments:
        clicks = float(seg.get("cta_clicks") or 0)
        starts = float(seg.get("playbacks_at_start") or 0) or 1.0
        scored.append((clicks / starts, seg))
    scored.sort(key=lambda x: x[0], reverse=True)
    best_score, best = scored[0]
    start = int(best.get("segment_start_ms") or 0)
    end = int(best.get("segment_end_ms") or start)
    if video_duration_ms is not None and video_duration_ms > 0:
        start = max(0, min(start, video_duration_ms))
        end = max(start, min(end, video_duration_ms))
    window = _format_window(start, end)
    source_id = best.get("segment_report_id") or best.get("source_id")
    stats_note = (
        f"Segment performance (not a frame observation): "
        f"{best.get('cta_clicks')} CTA clicks from {best.get('playbacks_at_start')} starts "
        f"(score={best_score:.4f}) on {ad_id}."
    )
    if start <= 0:
        return [
            {
                "ad_variant_id": ad_id,
                "element": "video opening",
                "proposed_change": (
                    "Keep the current opening; strongest CTA engagement in the video segment "
                    "report is already near the start. "
                    + stats_note
                ),
                "reference": window,
                "source_id": source_id,
                "reason": "Segment engagement supports keeping the opening; stats are not visual claims.",
            }
        ]
    return [
        {
            "ad_variant_id": ad_id,
            "element": "video opening",
            "proposed_change": (
                "Move the later high-engagement product/CTA demonstration window into the opening "
                "of a later test and measure completed outcomes. "
                + stats_note
            ),
            "reference": window,
            "source_id": source_id,
            "reason": (
                "Video segment report supports testing this window as the opening; "
                "do not invent unobserved visual/audio details."
            ),
        }
    ]


def recommendations_from_text(
    *,
    observation: CreativeObservation,
    request: MarketingRequest,
) -> list[dict[str, Any]]:
    q = (request.question or "").lower()
    text = observation.text
    if not text or not text.ad_copy:
        return []
    out: list[dict[str, Any]] = []
    wants_copy = bool(re.search(r"copy|sentence|headline|cta|instruction|message", q))
    if not wants_copy and not request.question:
        return out

    # Keep existing when question does not ask for a change.
    if re.search(r"\bkeep\b", q) and not re.search(r"\b(edit|replace|change|test)\b", q):
        out.append(
            {
                "ad_variant_id": text.ad_id,
                "element": "primary copy",
                "proposed_change": "Keep the existing creative copy.",
                "reference": text.headline_or_offer or (text.ad_copy[:120] if text.ad_copy else None),
            }
        )
        return out

    if re.search(r"cta", q) and text.cta:
        out.append(
            {
                "ad_variant_id": text.ad_id,
                "element": "CTA",
                "proposed_change": f"Test a clearer CTA while keeping the offer. Current CTA: {text.cta}.",
                "reference": text.cta,
            }
        )
    if _LANGUAGE_ASK.search(q):
        creative_label = text.language_guess or "unknown"
        audience_label = text.audience_language or "unknown"
        excerpt = (text.headline_or_offer or (text.ad_copy or "")[:120] or "").strip()
        out.append(
            {
                "ad_variant_id": text.ad_id,
                "element": "language alignment",
                "proposed_change": (
                    "Compare creative language with the audience language setting before rollout. "
                    f"Catalog copy excerpt: “{excerpt}”. "
                    f"Detected creative signal={creative_label}; audience language setting={audience_label}. "
                    "Latin script alone is not proof the creative is English; "
                    "report uncertainty when language cannot be established from copy or verified observations."
                ),
                "reference": f"creative={creative_label}; audience={audience_label}; excerpt={excerpt[:80]}",
                "source_id": text.ad_id,
            }
        )
    if re.search(r"sentence|instruction|verification|starter", q) and text.ad_copy:
        # Propose editing a specific sentence using exact excerpt — not fabricating outcome claims.
        sentences = re.split(r"(?<=[.!?])\s+", text.ad_copy.strip())
        target = sentences[1] if len(sentences) > 1 else sentences[0]
        out.append(
            {
                "ad_variant_id": text.ad_id,
                "element": "second sentence of the copy" if len(sentences) > 1 else "primary copy",
                "proposed_change": (
                    "Replace the highlighted instruction with a more specific actionable check "
                    "grounded in the campaign brief; measure the primary and secondary metrics."
                ),
                "reference": target,
                "source_id": text.ad_id,
            }
        )
    return out


def recommendations_for_new_creative(
    *,
    request: MarketingRequest,
    observation: CreativeObservation | None,
    peer: PeerAssessment | None = None,
) -> list[dict[str, Any]]:
    q = (request.question or "").lower()
    if not re.search(r"\b(new creative|create a|make a new|draft a)\b", q):
        # Peer borrow/inspiration asks are handled by recommendations_from_peer_borrow.
        if peer and not _PEER_ASK.search(q):
            rec = peer_inspired_recommendation(peer)
            return [rec] if rec else []
        return []
    brief_bits = []
    if observation and observation.text:
        if observation.text.headline_or_offer:
            brief_bits.append(f"Headline/offer baseline: {observation.text.headline_or_offer}")
        if observation.text.cta:
            brief_bits.append(f"CTA baseline: {observation.text.cta}")
    proposed = (
        "Create a new advertisement. Practical brief: show the product/action early, "
        "state the offer in one line, and end with a clear CTA. "
        + (" ".join(brief_bits) if brief_bits else "")
    )
    return [
        {
            "ad_variant_id": None,
            "element": "new advertisement",
            "proposed_change": proposed.strip(),
            "reference": peer.ad_id if peer else None,
        }
    ]


def recommendations_from_still_or_image(
    *,
    ad_id: str,
    observation: CreativeObservation | None,
    request: MarketingRequest,
) -> list[dict[str, Any]]:
    q = (request.question or "").lower()
    if not question_asks_visual_still_or_image(request.question):
        return []

    ref = None
    dims = None
    if observation and observation.assets:
        for asset in observation.assets:
            if asset.get("kind") == "image" and asset.get("exists"):
                if asset.get("width") and asset.get("height"):
                    dims = f"{asset['width']}x{asset['height']}"
                ref = f"Inspected image asset order={asset.get('order')}" + (f" ({dims})" if dims else "")
                break
    headline = None
    if observation and observation.text and observation.text.headline_or_offer:
        headline = observation.text.headline_or_offer
        ref = (ref + "; " if ref else "") + headline
    elif observation and observation.text and observation.text.ad_copy:
        headline = observation.text.ad_copy.split(".")[0][:120]
        ref = (ref + "; " if ref else "") + headline

    # Answer the asked creative question with exact quoted copy when available.
    if re.search(r"matching image|product card|inventory-approved|identify the matching|actual .+ still|shoe still|matched still", q):
        proposed = (
            f"Use the inventory-approved still for {ad_id}"
            + (f' with on-image / catalog copy “{headline}”.' if headline else ".")
            + (f" Inspected asset {dims}." if dims else "")
            + " Preserve this framing for any later approved run if today's placement is blocked."
        )
        element = "product card image"
    elif _CUP_OR_FRAMING.search(q):
        proposed = (
            "Test one matched follow-up still that changes only the claimed framing/cup count "
            "while holding caption, flavor, and offer fixed. "
            + (f'Current offer line: “{headline}”. ' if headline else "")
            + "Do not attribute a finished multi-factor creative to a single element."
        )
        element = "cup count" if re.search(r"\bcup\b", q) else "image framing"
    else:
        # Evidence-grounded generic image/still guidance — no cup/flavor assumptions.
        proposed = (
            "Keep the current inspected still unless a single-element visual test is required. "
            + (f'Quoted creative line: “{headline}”. ' if headline else "")
            + (f"Observed asset {dims}. " if dims else "")
            + "Any follow-up test should change one visual factor only and must not invent unobserved product attributes."
        )
        element = "image composition"

    return [
        {
            "ad_variant_id": ad_id,
            "element": element,
            "proposed_change": proposed,
            "reference": ref,
        }
    ]


def recommendations_from_peer_borrow(
    *,
    request: MarketingRequest,
    peer_assessments: list[PeerAssessment] | None,
    client_ad_id: str | None,
) -> list[dict[str, Any]]:
    q = request.question or ""
    if not _PEER_ASK.search(q):
        return []

    peer = None
    if peer_assessments:
        peer = next((p for p in peer_assessments if p.observations), None) or (
            peer_assessments[0] if peer_assessments else None
        )

    if peer and peer.observations:
        detail = peer.observations[0]
        extra = "; ".join(peer.observations[1:3])
        inspiration = (
            f"Inspired by peer {peer.ad_id} detail “{detail}”"
            + (f" (also: {extra})" if extra else "")
            + ". Adapt that observed incentive/CTA/copy pattern into a client-owned line only if the "
            "client can actually offer the same promise; measure the client primary and secondary metrics. "
            "Do not fund the peer ad. Peer numerical benchmarks apply only when goal, audience, and "
            "measurement window are demonstrably comparable."
        )
        return [
            {
                "ad_variant_id": client_ad_id,
                "element": "delivery copy" if "delivery" in q.lower() else "peer-inspired copy",
                "proposed_change": inspiration,
                "reference": f"peer:{peer.ad_id} | {detail}",
                "source_id": peer.ad_id,
                "reason": f"Grounded in inspected peer creative evidence for {peer.ad_id}.",
            }
        ]

    # Fail closed with an honest disclosure — never a fabricated peer observation.
    peer_id = peer.ad_id if peer else None
    return [
        {
            "ad_variant_id": client_ad_id,
            "element": "peer-inspired copy",
            "proposed_change": (
                "Peer creative inspiration was requested, but no inspectable peer ad copy, CTA, or media "
                "observation was available at as_of to cite. Cannot invent a peer detail. "
                "Do not fund peer ads; do not set numerical engagement targets from incomparable peer data."
            ),
            "reference": f"peer:{peer_id}" if peer_id else None,
            "source_id": peer_id,
            "reason": "Evidence-unavailability disclosure; no fabricated peer observation.",
        }
    ]


def build_creative_recommendations(
    *,
    request: MarketingRequest,
    evidence: EvidenceStore,
    funded_ad_ids: list[str],
    observations: dict[str, CreativeObservation],
    peer_assessments: list[PeerAssessment] | None = None,
    candidate_ad_ids: list[str] | None = None,
    segment_ad_ids: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Assemble official creative_recommendations_json objects (plus optional reason/source_id)."""
    recs: list[dict[str, Any]] = []
    q = request.question or ""
    focus_ids = list(dict.fromkeys([*(funded_ad_ids or []), *((candidate_ad_ids or [])[:3])]))
    if not focus_ids:
        focus_ids = list(observations.keys())[:3]

    for ad_id in focus_ids:
        obs = observations.get(ad_id)
        if obs:
            recs.extend(recommendations_from_text(observation=obs, request=request))
            recs.extend(
                recommendations_from_still_or_image(ad_id=ad_id, observation=obs, request=request)
            )

    # Segment-based opening recommendations: prefer ads that actually have segment reports
    # (may differ from the funded placement when the funded ad has empty media_path).
    if _OPENING_ASK.search(q):
        seg_focus = list(
            dict.fromkeys([*(segment_ad_ids or []), *focus_ids, *list(observations.keys())])
        )
        emitted_opening = False
        for ad_id in seg_focus:
            deliveries = evidence.get_deliveries_by_ad(ad_id, as_of=request.as_of)
            delivery_ids = [str(d["delivery_id"]) for d in deliveries]
            segments = evidence.get_video_segments_for_deliveries(delivery_ids, as_of=request.as_of)
            if not segments:
                continue
            duration_ms = None
            obs = observations.get(ad_id)
            if obs and obs.assets:
                for asset in obs.assets:
                    if asset.get("kind") == "video" and asset.get("duration_ms"):
                        try:
                            duration_ms = int(asset["duration_ms"])
                        except (TypeError, ValueError):
                            duration_ms = None
                        break
            recs.extend(
                recommendations_from_segments(
                    ad_id=ad_id,
                    segments=segments,
                    request=request,
                    video_duration_ms=duration_ms,
                )
            )
            emitted_opening = True
            break
        if not emitted_opening and focus_ids:
            # Explicit empty path: no inventing; caller may note inspection gap in rationale.
            pass

    # Peer-borrow / delivery-copy cases
    recs.extend(
        recommendations_from_peer_borrow(
            request=request,
            peer_assessments=peer_assessments,
            client_ad_id=(funded_ad_ids[0] if funded_ad_ids else (focus_ids[0] if focus_ids else None)),
        )
    )

    # New creative / peer inspiration
    peer = None
    if peer_assessments:
        peer = next((p for p in peer_assessments if p.use_as == "inspiration" and p.observations), None)
    primary_obs = observations.get(focus_ids[0]) if focus_ids else None
    recs.extend(
        recommendations_for_new_creative(request=request, observation=primary_obs, peer=peer)
    )

    # Deduplicate by (ad, element, proposed_change)
    seen: set[tuple[Any, Any, Any]] = set()
    uniq: list[dict[str, Any]] = []
    for r in recs:
        key = (r.get("ad_variant_id"), r.get("element"), r.get("proposed_change"))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(r)
    return uniq


def public_recommendation(rec: dict[str, Any]) -> dict[str, Any]:
    """Return the official required fields (samples may include extras)."""
    out = {
        "ad_variant_id": rec.get("ad_variant_id"),
        "element": rec.get("element"),
        "proposed_change": rec.get("proposed_change"),
        "reference": rec.get("reference"),
    }
    if rec.get("reason"):
        out["reason"] = rec["reason"]
    if rec.get("source_id"):
        out["source_id"] = rec["source_id"]
    return out

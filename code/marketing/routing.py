"""Targeted hybrid AI routing from generalizable request/evidence characteristics.

Routing never hardcodes scored case IDs. Financial allocation remains deterministic;
AI is selected only when semantic inspection or synthesis is likely to add value.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence


ROUTING_VERSION = "phase6d-targeted-v1"


@dataclass
class RouteDecision:
    mode: str  # ai | deterministic
    reasons: list[str] = field(default_factory=list)
    use_multimodal: bool = False
    use_ai_interpretation: bool = True
    use_ai_synthesis: bool = False
    inspect_peer_media: bool = False

    @property
    def use_live_ai(self) -> bool:
        return self.mode == "ai"

    def as_dict(self) -> dict[str, Any]:
        return {
            "routing_version": ROUTING_VERSION,
            "mode": self.mode,
            "reasons": list(self.reasons),
            "use_multimodal": self.use_multimodal,
            "use_ai_interpretation": self.use_ai_interpretation,
            "use_ai_synthesis": self.use_ai_synthesis,
            "inspect_peer_media": self.inspect_peer_media,
            "use_live_ai": self.use_live_ai,
        }


_IMAGE = re.compile(
    r"\b(image|photo|still|picture|carousel|thumbnail|creative asset|visual)\b|"
    r"\bwhat (does|do) .{0,40}(show|depict|look)\b",
    re.I,
)
_VIDEO = re.compile(
    r"\b(video|opening shot|opening scene|playback|timestamp|first \d+\s*s|"
    r"frame at|cut to|watch window|opening frame|seconds? into)\b",
    re.I,
)
_REDESIGN = re.compile(
    r"\b(redesign|new creative|creative brief|rewrite (the )?(headline|copy|cta)|"
    r"propose (a )?(headline|cta|opening)|what (should|would) (we|you) (change|test) (in|about) the creative)\b",
    re.I,
)
_LANGUAGE = re.compile(
    r"\b(language|spanish|french|german|portuguese|localized|localisation|"
    r"localization|translation|bilingual)\b",
    re.I,
)
_PEER = re.compile(
    r"\b(peer|competitor|rival brand|similar (company|advertiser|brand))\b",
    re.I,
)
_EXPERIMENT = re.compile(
    r"\b(a/?b|ab test|test next|propose (an? )?(test|experiment)|hold fixed|"
    r"what would you (test|compare)|arms? (to )?compare)\b",
    re.I,
)
_CONSTRAINT = re.compile(
    r"\b(must|cannot|only if|unless|provided that|as long as|do not|avoid|"
    r"cap|ceiling|floor|increment|booking|shared (cap|budget))\b",
    re.I,
)
_SYNTHESIS = re.compile(
    r"\b(why|explain|justify|what (in|about) the (creative|image|video|copy))\b",
    re.I,
)
_CREATIVE_TOKEN = re.compile(r"\b(image|video|creative|copy|headline|cta|scene)\b", re.I)


def classify_request_route(
    question: str | None,
    *,
    campaign_ads: Sequence[Mapping[str, Any]] | None = None,
    has_peer_ads: bool = False,
) -> RouteDecision:
    """Classify whether a request should use live Gemini assistance."""
    q = question or ""
    reasons: list[str] = []

    if _IMAGE.search(q):
        reasons.append("image_specific")
    if _VIDEO.search(q):
        reasons.append("video_opening_or_playback")
    if _REDESIGN.search(q):
        reasons.append("creative_redesign")
    if _LANGUAGE.search(q):
        reasons.append("language_creative")
    if _PEER.search(q) or (has_peer_ads and _CREATIVE_TOKEN.search(q) and "peer" in q.lower()):
        reasons.append("peer_creative")
    if _EXPERIMENT.search(q):
        reasons.append("experiment_design")

    constraint_hits = len(_CONSTRAINT.findall(q))
    if constraint_hits >= 3 and len(q) > 220:
        reasons.append("complex_nl_constraints")
    if _SYNTHESIS.search(q) and _CREATIVE_TOKEN.search(q):
        reasons.append("evidence_grounded_synthesis")

    # Media presence reinforces visual routes but does not alone force AI.
    media_paths: list[str] = []
    for ad in campaign_ads or []:
        raw = ad.get("media_path")
        if raw:
            media_paths.extend(str(p).strip() for p in str(raw).splitlines() if str(p).strip())
    has_video = any(p.lower().endswith((".mp4", ".mov", ".webm", ".mkv")) for p in media_paths)
    has_image = any(p.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif")) for p in media_paths)
    if "video_opening_or_playback" in reasons and has_video:
        reasons.append("video_asset_available")
    if "image_specific" in reasons and has_image:
        reasons.append("image_asset_available")

    if not reasons:
        return RouteDecision(
            mode="deterministic",
            reasons=["straightforward_financial_allocation"],
            use_multimodal=False,
            use_ai_interpretation=True,
            use_ai_synthesis=False,
            inspect_peer_media=False,
        )

    needs_vision = any(
        r in reasons
        for r in (
            "image_specific",
            "video_opening_or_playback",
            "creative_redesign",
            "language_creative",
            "peer_creative",
            "evidence_grounded_synthesis",
        )
    )
    return RouteDecision(
        mode="ai",
        reasons=reasons,
        use_multimodal=needs_vision,
        use_ai_interpretation=True,
        use_ai_synthesis=True,
        inspect_peer_media="peer_creative" in reasons,
    )


def classify_case_route(ctx: Any) -> RouteDecision:
    """Route from a CaseContext-like object."""
    request = getattr(ctx, "request", None)
    question = getattr(request, "question", None) if request is not None else None
    ads = getattr(ctx, "campaign_ads", None) or []
    peers = getattr(ctx, "peer_ads", None) or []
    return classify_request_route(question, campaign_ads=ads, has_peer_ads=bool(peers))

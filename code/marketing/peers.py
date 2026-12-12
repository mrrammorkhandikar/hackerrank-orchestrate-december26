"""Peer creative intelligence — inspiration vs defensible numerical benchmarks."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from .aggregate import AdScopeEvidence
from .creative.inspect import CreativeObservation, inspect_ad_creative
from .evidence import EvidenceStore
from .models import MarketingRequest
from .paths import DatasetPaths


@dataclass
class PeerAssessment:
    ad_id: str
    comparable: bool
    reasons: list[str] = field(default_factory=list)
    use_as: str = "inspiration"  # inspiration | benchmark
    primary_value: Decimal | None = None
    secondary_value: Decimal | None = None
    media_inspected: bool = False
    observations: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "ad_id": self.ad_id,
            "comparable": self.comparable,
            "reasons": list(self.reasons),
            "use_as": self.use_as,
            "primary_value": float(self.primary_value) if self.primary_value is not None else None,
            "secondary_value": float(self.secondary_value) if self.secondary_value is not None else None,
            "media_inspected": self.media_inspected,
            "observations": list(self.observations),
            "note": "Peer ads must never receive client rollout allocations.",
        }


def assess_peer_comparability(
    peer: AdScopeEvidence,
    *,
    request: MarketingRequest,
    client_examples: list[AdScopeEvidence],
) -> PeerAssessment:
    reasons: list[str] = []
    score = 0
    if peer.campaign_id == request.campaign_id:
        reasons.append("Same campaign_id peer set.")
        score += 1
    if peer.outcome_status == "confirmed" and peer.qualifying_outcomes is not None:
        reasons.append("Confirmed qualifying outcomes available.")
        score += 1
    else:
        reasons.append("Peer qualifying outcomes not confirmed at cutoff.")

    # Placement / audience overlap vs client scopes when available from raw deliveries.
    client_scopes = {c.scope_id for c in client_examples}
    if peer.scope_id in client_scopes:
        reasons.append("Shares a scope_id with client deliveries (rare).")
        score += 1

    if peer.secondary_meets_limit is not None:
        score += 1
        reasons.append("Secondary metric reconstructed for peer.")

    comparable = score >= 3 and peer.primary is not None and peer.primary.status == "confirmed"
    return PeerAssessment(
        ad_id=peer.ad_id,
        comparable=comparable,
        reasons=reasons,
        use_as="benchmark" if comparable else "inspiration",
        primary_value=peer.primary.value if peer.primary else None,
        secondary_value=peer.secondary.value if peer.secondary else None,
    )


def analyze_peers_for_case(
    *,
    peer_summaries: list[AdScopeEvidence],
    client_summaries: list[AdScopeEvidence],
    request: MarketingRequest,
    evidence: EvidenceStore,
    paths: DatasetPaths,
    inspect_media: bool = False,
    max_inspect: int = 2,
) -> list[PeerAssessment]:
    assessments: list[PeerAssessment] = []
    inspected = 0
    for peer in peer_summaries:
        if peer.ad_source != "peer":
            continue
        assessment = assess_peer_comparability(
            peer, request=request, client_examples=client_summaries
        )
        if inspect_media and inspected < max_inspect:
            ad = evidence.get_ad(peer.ad_id)
            if ad:
                obs: CreativeObservation = inspect_ad_creative(
                    ad,
                    paths=paths,
                    use_multimodal=False,
                    case_id=request.case_id,
                    as_of=request.as_of,
                )
                assessment.media_inspected = True
                if obs.text and obs.text.cta:
                    assessment.observations.append(f"CTA={obs.text.cta}")
                if obs.text and obs.text.headline_or_offer:
                    assessment.observations.append(f"Offer/headline excerpt: {obs.text.headline_or_offer}")
                for asset in obs.assets[:2]:
                    assessment.observations.append(
                        f"{asset.get('kind')} asset order={asset.get('order')} exists={asset.get('exists')}"
                    )
                inspected += 1
        assessments.append(assessment)
    return assessments


def peer_inspired_recommendation(assessment: PeerAssessment) -> dict[str, Any] | None:
    if assessment.use_as != "inspiration":
        return None
    if not assessment.observations:
        return None
    return {
        "ad_variant_id": None,
        "element": "new creative inspired by peer",
        "proposed_change": (
            f"Create a new client creative inspired by peer {assessment.ad_id} "
            f"(inspiration only; do not fund the peer). "
            + "; ".join(assessment.observations[:2])
        ),
        "reference": f"peer:{assessment.ad_id}",
    }

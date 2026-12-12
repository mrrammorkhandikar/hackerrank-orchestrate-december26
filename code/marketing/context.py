"""Case context builder: request + brief + scopes for a single case_id."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .briefs import load_campaign_brief_by_id
from .db import RowDict
from .evidence import EvidenceStore
from .models import CampaignBrief, MarketingRequest
from .paths import DatasetPaths
from .requests_loader import get_request_by_case_id


@dataclass
class CaseContext:
    request: MarketingRequest
    brief: CampaignBrief
    scopes: list[RowDict]
    eligible_scopes: list[RowDict]
    ineligible_scopes: list[RowDict]
    campaign_ads: list[RowDict] = field(default_factory=list)
    peer_ads: list[RowDict] = field(default_factory=list)

    @property
    def case_id(self) -> str:
        return self.request.case_id

    @property
    def campaign_id(self) -> str:
        return self.request.campaign_id

    @property
    def as_of(self) -> str:
        return self.request.as_of

    def scope_ids(self, *, eligible_only: bool | None = None) -> list[str]:
        if eligible_only is True:
            return [s["scope_id"] for s in self.eligible_scopes]
        if eligible_only is False:
            return [s["scope_id"] for s in self.ineligible_scopes]
        return [s["scope_id"] for s in self.scopes]

    def as_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "campaign_id": self.campaign_id,
            "as_of": self.as_of,
            "request": {
                "budget_usd": str(self.request.budget_usd),
                "objective": self.request.objective,
                "success_event": self.request.success_event,
                "secondary_metric": self.request.secondary_metric,
                "secondary_operator": self.request.secondary_operator,
                "secondary_limit_pct": str(self.request.secondary_limit_pct),
                "decision_deadline": self.request.decision_deadline,
            },
            "brief": {
                "filename": self.brief.filename,
                "title": self.brief.title,
                "path": self.brief.path,
            },
            "scope_count": len(self.scopes),
            "eligible_scope_ids": self.scope_ids(eligible_only=True),
            "ineligible_scope_ids": self.scope_ids(eligible_only=False),
            "campaign_ad_ids": [a["ad_id"] for a in self.campaign_ads],
            "peer_ad_ids": [a["ad_id"] for a in self.peer_ads],
        }


def build_case_context(
    case_id: str,
    *,
    paths: DatasetPaths | None = None,
    evidence: EvidenceStore | None = None,
    prefer_sample: bool = True,
    include_ads: bool = True,
) -> CaseContext:
    dataset = paths or DatasetPaths.from_repo_root()
    owns_evidence = evidence is None
    store = evidence or EvidenceStore.open(dataset)
    try:
        request = get_request_by_case_id(
            case_id, prefer_sample=prefer_sample, paths=dataset
        )
        brief = load_campaign_brief_by_id(request.campaign_id, paths=dataset)
        scopes = store.get_scopes_for_case(case_id)
        eligible = [s for s in scopes if s.get("eligible") in (1, "1", True)]
        ineligible = [s for s in scopes if s.get("eligible") in (0, "0", False)]
        campaign_ads: list[RowDict] = []
        peer_ads: list[RowDict] = []
        if include_ads:
            campaign_ads = store.get_ads_by_campaign(
                request.campaign_id, ad_source="campaign"
            )
            peer_ads = store.get_peer_ads(request.campaign_id)
        return CaseContext(
            request=request,
            brief=brief,
            scopes=scopes,
            eligible_scopes=eligible,
            ineligible_scopes=ineligible,
            campaign_ads=campaign_ads,
            peer_ads=peer_ads,
        )
    finally:
        if owns_evidence:
            store.close()

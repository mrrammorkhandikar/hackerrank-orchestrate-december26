"""Typed request / brief records used by loaders and case context."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any


def _optional_decimal(value: str | None) -> Decimal | None:
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None
    return Decimal(text)


def _required_decimal(value: str | float | int | Decimal) -> Decimal:
    return Decimal(str(value).strip())


@dataclass(frozen=True)
class MarketingRequest:
    case_id: str
    campaign_id: str
    question: str
    as_of: str
    decision_deadline: str
    budget_usd: Decimal
    objective: str
    success_event: str
    outcome_value_usd: Decimal | None
    incentive_cost_usd: Decimal | None
    secondary_metric: str
    secondary_operator: str
    secondary_limit_pct: Decimal
    raw: dict[str, str] = field(default_factory=dict, repr=False)

    @classmethod
    def from_csv_row(cls, row: dict[str, str]) -> MarketingRequest:
        return cls(
            case_id=row["case_id"].strip(),
            campaign_id=row["campaign_id"].strip(),
            question=row["question"],
            as_of=row["as_of"].strip(),
            decision_deadline=row["decision_deadline"].strip(),
            budget_usd=_required_decimal(row["budget_usd"]),
            objective=row["objective"].strip(),
            success_event=row["success_event"].strip(),
            outcome_value_usd=_optional_decimal(row.get("outcome_value_usd")),
            incentive_cost_usd=_optional_decimal(row.get("incentive_cost_usd")),
            secondary_metric=row["secondary_metric"].strip(),
            secondary_operator=row["secondary_operator"].strip(),
            secondary_limit_pct=_required_decimal(row["secondary_limit_pct"]),
            raw=dict(row),
        )


@dataclass(frozen=True)
class CampaignBrief:
    campaign_id: str
    filename: str
    path: str
    markdown: str
    title: str | None = None
    sections: dict[str, str] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "campaign_id": self.campaign_id,
            "filename": self.filename,
            "path": self.path,
            "title": self.title,
            "sections": dict(self.sections),
            "markdown": self.markdown,
        }


# Verified mapping from Phase 1 briefs analysis.
CAMPAIGN_BRIEF_FILES: dict[str, str] = {
    "campaign_01": "ikea.md",
    "campaign_02": "target.md",
    "campaign_03": "starbucks.md",
    "campaign_04": "cadbury.md",
    "campaign_05": "postman.md",
    "campaign_06": "att.md",
    "campaign_07": "dailyobjects.md",
    "campaign_08": "apple.md",
    "campaign_09": "samsung.md",
    "campaign_10": "nvidia.md",
    "campaign_11": "barnes-and-noble.md",
    "campaign_12": "ramp.md",
    "campaign_13": "fanout.md",
    "campaign_14": "draftkings.md",
    "campaign_15": "red-bull.md",
    "campaign_16": "amul.md",
    "campaign_17": "renault.md",
    "campaign_18": "amazon.md",
    "campaign_19": "flipkart.md",
    "campaign_20": "nike.md",
    "campaign_21": "puma.md",
    "campaign_22": "chagee.md",
    "campaign_23": "stripe.md",
    "campaign_24": "lovable.md",
    "campaign_25": "jbl.md",
    "campaign_26": "bose.md",
    "campaign_27": "hersheys.md",
    "campaign_28": "linkedin.md",
    "campaign_29": "cursor.md",
    "campaign_30": "github.md",
}

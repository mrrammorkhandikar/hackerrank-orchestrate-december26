"""CSV loaders for scored and sample marketing requests."""

from __future__ import annotations

import csv
from pathlib import Path

from .models import MarketingRequest
from .paths import DatasetPaths

REQUIRED_COLUMNS = (
    "case_id",
    "campaign_id",
    "question",
    "as_of",
    "decision_deadline",
    "budget_usd",
    "objective",
    "success_event",
    "outcome_value_usd",
    "incentive_cost_usd",
    "secondary_metric",
    "secondary_operator",
    "secondary_limit_pct",
)


def load_requests(csv_path: Path | str) -> list[MarketingRequest]:
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"CSV has no header: {path}")
        missing = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing:
            raise ValueError(f"CSV missing columns {missing}: {path}")
        return [MarketingRequest.from_csv_row(row) for row in reader]


def load_scored_requests(paths: DatasetPaths | None = None) -> list[MarketingRequest]:
    dataset = paths or DatasetPaths.from_repo_root()
    return load_requests(dataset.scored_requests_csv)


def load_sample_requests(paths: DatasetPaths | None = None) -> list[MarketingRequest]:
    dataset = paths or DatasetPaths.from_repo_root()
    return load_requests(dataset.sample_requests_csv)


def index_requests_by_case_id(
    requests: list[MarketingRequest],
) -> dict[str, MarketingRequest]:
    index: dict[str, MarketingRequest] = {}
    for req in requests:
        if req.case_id in index:
            raise ValueError(f"Duplicate case_id in request set: {req.case_id}")
        index[req.case_id] = req
    return index


def get_request_by_case_id(
    case_id: str,
    *,
    prefer_sample: bool = True,
    paths: DatasetPaths | None = None,
) -> MarketingRequest:
    """Look up a case in sample first (when prefer_sample), then scored set."""
    dataset = paths or DatasetPaths.from_repo_root()
    sources = (
        [load_sample_requests(dataset), load_scored_requests(dataset)]
        if prefer_sample
        else [load_scored_requests(dataset), load_sample_requests(dataset)]
    )
    for batch in sources:
        for req in batch:
            if req.case_id == case_id:
                return req
    raise KeyError(f"Unknown case_id: {case_id}")

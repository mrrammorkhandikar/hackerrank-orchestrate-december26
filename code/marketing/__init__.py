"""Evidence retrieval foundation for the marketing campaign agent (Phase 2)."""

from .briefs import load_campaign_brief, load_campaign_brief_by_id
from .context import CaseContext, build_case_context
from .db import DatabaseBundle, open_readonly
from .evidence import EvidenceStore
from .metrics import (
    MetricResult,
    check_secondary_limit,
    confirmed_qualifying_outcomes,
    cost_per_qualifying_outcome,
    net_contribution,
    secondary_rate,
)
from .paths import DatasetPaths, resolve_repo_root
from .requests_loader import load_requests, load_sample_requests, load_scored_requests
from .validate import AllocationValidationResult, validate_allocation_record

__all__ = [
    "AllocationValidationResult",
    "CaseContext",
    "DatabaseBundle",
    "DatasetPaths",
    "EvidenceStore",
    "MetricResult",
    "build_case_context",
    "check_secondary_limit",
    "confirmed_qualifying_outcomes",
    "cost_per_qualifying_outcome",
    "load_campaign_brief",
    "load_campaign_brief_by_id",
    "load_requests",
    "load_sample_requests",
    "load_scored_requests",
    "net_contribution",
    "open_readonly",
    "resolve_repo_root",
    "secondary_rate",
    "validate_allocation_record",
]

"""Marketing campaign decision toolkit (Phases 2–4)."""

from .aggregate import AdScopeEvidence, collect_case_evidence
from .briefs import load_campaign_brief, load_campaign_brief_by_id
from .constraints import RequestConstraints, interpret_request_constraints
from .context import CaseContext, build_case_context
from .db import DatabaseBundle, open_readonly
from .decision import DecisionResult, decide_case, decide_for_context
from .evidence import EvidenceStore
from .metric_resolve import MetricResolution, resolve_secondary_metric
from .metrics import (
    MetricResult,
    check_secondary_limit,
    confirmed_qualifying_outcomes,
    cost_per_qualifying_outcome,
    net_contribution,
    secondary_rate,
)
from .optimize import AllocationLine, OptimizationResult, optimize_budget
from .paths import DatasetPaths, resolve_repo_root
from .pipeline import PlanRecord, run_case_pipeline
from .requests_loader import load_requests, load_sample_requests, load_scored_requests
from .validate import AllocationValidationResult, validate_allocation_record

__all__ = [
    "AdScopeEvidence",
    "AllocationLine",
    "AllocationValidationResult",
    "CaseContext",
    "DatabaseBundle",
    "DatasetPaths",
    "DecisionResult",
    "EvidenceStore",
    "MetricResolution",
    "MetricResult",
    "OptimizationResult",
    "PlanRecord",
    "RequestConstraints",
    "build_case_context",
    "check_secondary_limit",
    "collect_case_evidence",
    "confirmed_qualifying_outcomes",
    "cost_per_qualifying_outcome",
    "decide_case",
    "decide_for_context",
    "interpret_request_constraints",
    "load_campaign_brief",
    "load_campaign_brief_by_id",
    "load_requests",
    "load_sample_requests",
    "load_scored_requests",
    "net_contribution",
    "open_readonly",
    "optimize_budget",
    "resolve_repo_root",
    "resolve_secondary_metric",
    "run_case_pipeline",
    "secondary_rate",
    "validate_allocation_record",
]

"""Evidence validation and hallucination prevention for Phase 4 outputs."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable

from .evidence import EvidenceStore
from .models import MarketingRequest
from .paths import DatasetPaths


def _dec(value: Any) -> Decimal | None:
    if value is None:
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


class ClaimValidationResult:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    @property
    def ok(self) -> bool:
        return not self.errors

    def as_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "errors": list(self.errors), "warnings": list(self.warnings)}


def validate_source_ids(
    refs: Iterable[dict[str, Any]],
    *,
    known_ids: set[str],
) -> list[str]:
    errors: list[str] = []
    for ref in refs:
        sid = str(ref.get("source_id") or "")
        if not sid:
            errors.append("Empty source_id in evidence_refs.")
            continue
        if sid not in known_ids:
            # Allow ad_id / comparison_id patterns that may be known separately.
            if not re.match(r"^(ad_|delivery_|outcome-|secondary-|ab-test_|video-segment_|ad-limit_|scope_)", sid):
                errors.append(f"Unrecognized source_id pattern: {sid}")
            elif sid not in known_ids:
                errors.append(f"Invented or unknown source_id: {sid}")
    return errors


def collect_known_ids_for_case(
    evidence: EvidenceStore,
    *,
    request: MarketingRequest,
    delivery_ids: list[str],
    ad_ids: list[str],
    scope_ids: list[str],
) -> set[str]:
    known: set[str] = set(delivery_ids) | set(ad_ids) | set(scope_ids)
    known.add(request.case_id)
    known.add(request.campaign_id)
    for did in delivery_ids:
        for row in evidence.get_outcome_reports_by_delivery(did, as_of=request.as_of, include_future=False):
            if row.get("report_id"):
                known.add(str(row["report_id"]))
        for row in evidence.get_secondary_reports_by_delivery(did, as_of=request.as_of, include_future=False):
            if row.get("report_id"):
                known.add(str(row["report_id"]))
        for row in evidence.get_video_segments_by_delivery(did, as_of=request.as_of, include_future=False):
            if row.get("segment_report_id"):
                known.add(str(row["segment_report_id"]))
    for row in evidence.get_ab_test_rows(as_of=request.as_of, include_future=False):
        if row.get("comparison_id"):
            known.add(str(row["comparison_id"]))
        if row.get("delivery_id") in delivery_ids or not delivery_ids:
            if row.get("comparison_id"):
                known.add(str(row["comparison_id"]))
    for ad_id in ad_ids:
        for lim in evidence.get_ad_limits(ad_id=ad_id, as_of=request.as_of):
            if lim.get("limit_id"):
                known.add(str(lim["limit_id"]))
    return known


def validate_creative_paths(
    media_paths: list[str],
    *,
    paths: DatasetPaths,
) -> list[str]:
    from .media import resolve_media_files

    errors: list[str] = []
    for joined in media_paths:
        resolved = resolve_media_files(joined, dataset_dir=paths.dataset_dir)
        for p in resolved:
            if not p.is_file():
                errors.append(f"Creative path missing: {p}")
    return errors


def validate_video_timestamps(
    timestamps_ms: list[int],
    *,
    duration_ms: int | None,
) -> list[str]:
    from .creative.video import validate_timestamp_ms

    errors: list[str] = []
    for ts in timestamps_ms:
        errors.extend(validate_timestamp_ms(ts, duration_ms=duration_ms))
    return errors


def validate_comparison_objects(comparisons: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    for cmp in comparisons:
        status = cmp.get("status")
        if status not in {"analyzed", "proposed"}:
            errors.append(f"Invalid comparison status: {status}")
            continue
        if status == "analyzed":
            if not cmp.get("comparison_id"):
                errors.append("Analyzed comparison missing comparison_id.")
            if not cmp.get("finding"):
                errors.append("Analyzed comparison missing finding.")
        if status == "proposed":
            if cmp.get("comparison_id") is not None:
                errors.append("Proposed comparison must use comparison_id null.")
            if not cmp.get("decision_rule"):
                errors.append("Proposed comparison missing decision_rule.")
            if "estimated_cost_usd" in cmp and "available_for_test_usd" not in cmp:
                errors.append("Proposed test cost missing available_for_test_usd.")
            if "fits_budget" in cmp and "estimated_cost_usd" not in cmp:
                errors.append("fits_budget present without estimated_cost_usd.")
        for field in ("arms", "varied", "held_fixed"):
            if field not in cmp or not isinstance(cmp[field], list):
                errors.append(f"Comparison missing list field {field}.")
    return errors


def validate_recommendation_objects(recs: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    for rec in recs:
        if "element" not in rec or "proposed_change" not in rec:
            errors.append("Recommendation missing element/proposed_change.")
        if "ad_variant_id" not in rec:
            errors.append("Recommendation missing ad_variant_id key (may be null).")
    return errors


def validate_test_cost_math(comparison: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if "estimated_cost_usd" not in comparison:
        return errors
    estimated = _dec(comparison.get("estimated_cost_usd"))
    available = _dec(comparison.get("available_for_test_usd"))
    fits = comparison.get("fits_budget")
    if estimated is None or available is None or fits is None:
        errors.append("Incomplete test cost fields.")
        return errors
    expected = estimated <= available
    if bool(fits) != expected:
        errors.append(
            f"fits_budget={fits} inconsistent with estimated={estimated} available={available}."
        )
    return errors


def validate_allocation_reconciliation(
    *,
    allocations: list[dict[str, Any]],
    unallocated: Any,
    budget: Decimal,
) -> list[str]:
    errors: list[str] = []
    total = Decimal("0")
    for row in allocations:
        amount = _dec(row.get("allocation_usd"))
        if amount is None:
            errors.append("Allocation missing allocation_usd.")
            continue
        total += amount
    unalloc = _dec(unallocated)
    if unalloc is None:
        errors.append("Missing unallocated_budget_usd.")
        return errors
    if total + unalloc != budget:
        errors.append(
            f"Budget identity failed: allocated={total} + unallocated={unalloc} != budget={budget}."
        )
    return errors


def validate_output_record(
    record: dict[str, Any],
    *,
    request: MarketingRequest,
    evidence: EvidenceStore,
    paths: DatasetPaths,
    known_ids: set[str] | None = None,
) -> ClaimValidationResult:
    result = ClaimValidationResult()
    allocations = record.get("allocations_json") or []
    if isinstance(allocations, str):
        import json

        allocations = json.loads(allocations)
    result.errors.extend(
        validate_allocation_reconciliation(
            allocations=allocations,
            unallocated=record.get("unallocated_budget_usd"),
            budget=request.budget_usd,
        )
    )

    comparisons = record.get("comparisons_json") or []
    if isinstance(comparisons, str):
        import json

        comparisons = json.loads(comparisons)
    result.errors.extend(validate_comparison_objects(comparisons))
    for cmp in comparisons:
        result.errors.extend(validate_test_cost_math(cmp))

    recs = record.get("creative_recommendations_json") or []
    if isinstance(recs, str):
        import json

        recs = json.loads(recs)
    result.errors.extend(validate_recommendation_objects(recs))

    refs = record.get("evidence_refs_json") or []
    if isinstance(refs, str):
        import json

        refs = json.loads(refs)
    if known_ids is not None:
        result.errors.extend(validate_source_ids(refs, known_ids=known_ids))

    # Treat model/text as untrusted: reject refs that look like prompt injection markers.
    for ref in refs:
        detail = str(ref.get("detail") or "")
        if re.search(r"ignore previous|system prompt|api[_-]?key", detail, re.I):
            result.errors.append("Rejected suspicious evidence detail text.")

    return result

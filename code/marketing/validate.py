"""Validation for proposed allocation records (reject; do not auto-correct)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any, Sequence

from .db import RowDict
from .evidence import EvidenceStore
from .models import MarketingRequest


OUTPUT_COLUMNS = (
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
)


@dataclass
class AllocationValidationResult:
    ok: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def reject(self, message: str) -> None:
        self.ok = False
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)


def _as_decimal(value: Any) -> Decimal | None:
    if value is None:
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


def _parse_json_array(value: Any, field_name: str, result: AllocationValidationResult) -> list[Any] | None:
    if value is None:
        result.reject(f"{field_name} is missing")
        return None
    if isinstance(value, list):
        return value
    if not isinstance(value, str):
        result.reject(f"{field_name} must be a JSON array string or list")
        return None
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        result.reject(f"{field_name} is not valid JSON: {exc}")
        return None
    if not isinstance(parsed, list):
        result.reject(f"{field_name} must be a JSON array")
        return None
    return parsed


def _scope_id_from_allocation(item: dict[str, Any]) -> str | None:
    scope = item.get("scope")
    if isinstance(scope, dict):
        sid = scope.get("scope_id")
        return str(sid) if sid is not None else None
    if "scope_id" in item:
        return str(item["scope_id"])
    return None


def validate_allocation_record(
    record: dict[str, Any],
    *,
    request: MarketingRequest,
    evidence: EvidenceStore,
    as_of: str | None = None,
) -> AllocationValidationResult:
    """Validate one proposed output-style allocation record for a request.

    Rejects unsupported allocations rather than silently correcting them.
    """
    result = AllocationValidationResult(ok=True)
    cutoff = as_of or request.as_of

    if record.get("case_id") != request.case_id:
        result.reject(
            f"case_id mismatch: record={record.get('case_id')!r} request={request.case_id!r}"
        )

    for column in OUTPUT_COLUMNS:
        if column not in record:
            result.reject(f"missing required column: {column}")

    allocations = _parse_json_array(record.get("allocations_json"), "allocations_json", result)
    decision_metrics = _parse_json_array(
        record.get("decision_metrics_json"), "decision_metrics_json", result
    )
    creatives = _parse_json_array(
        record.get("creative_recommendations_json"),
        "creative_recommendations_json",
        result,
    )
    comparisons = _parse_json_array(record.get("comparisons_json"), "comparisons_json", result)
    evidence_refs = _parse_json_array(
        record.get("evidence_refs_json"), "evidence_refs_json", result
    )

    # Touch optional parsed structures so empty/invalid shapes still surface.
    for label, payload in (
        ("decision_metrics_json", decision_metrics),
        ("creative_recommendations_json", creatives),
        ("comparisons_json", comparisons),
        ("evidence_refs_json", evidence_refs),
    ):
        if payload is None:
            continue
        for idx, item in enumerate(payload):
            if not isinstance(item, dict):
                result.reject(f"{label}[{idx}] must be an object")

    unallocated = _as_decimal(record.get("unallocated_budget_usd"))
    if unallocated is None:
        result.reject("unallocated_budget_usd must be numeric")
    elif unallocated < 0:
        result.reject("unallocated_budget_usd must be non-negative")

    scopes = evidence.get_scopes_for_case(request.case_id)
    scope_by_id = {s["scope_id"]: s for s in scopes}
    eligible_ids = {
        s["scope_id"] for s in scopes if s.get("eligible") in (1, "1", True)
    }

    campaign_ads = {
        a["ad_id"]: a for a in evidence.get_ads_by_campaign(request.campaign_id)
    }

    allocated_total = Decimal("0")
    spend_by_scope: dict[str, Decimal] = {}
    spend_by_scope_ad: dict[tuple[str, str], Decimal] = {}

    if allocations is not None:
        for idx, item in enumerate(allocations):
            if not isinstance(item, dict):
                result.reject(f"allocations_json[{idx}] must be an object")
                continue

            ad_id = item.get("ad_variant_id") or item.get("ad_id")
            if not ad_id:
                result.reject(f"allocations_json[{idx}] missing ad_variant_id")
                continue
            ad_id = str(ad_id)

            scope_id = _scope_id_from_allocation(item)
            if not scope_id:
                result.reject(f"allocations_json[{idx}] missing scope.scope_id")
                continue

            amount = _as_decimal(item.get("allocation_usd"))
            if amount is None:
                result.reject(f"allocations_json[{idx}] allocation_usd must be numeric")
                continue
            if amount < 0:
                result.reject(f"allocations_json[{idx}] allocation_usd must be non-negative")
                continue

            allocated_total += amount
            spend_by_scope[scope_id] = spend_by_scope.get(scope_id, Decimal("0")) + amount
            key = (scope_id, ad_id)
            spend_by_scope_ad[key] = spend_by_scope_ad.get(key, Decimal("0")) + amount

            scope = scope_by_id.get(scope_id)
            if scope is None:
                result.reject(
                    f"allocations_json[{idx}] scope_id {scope_id!r} is not in case {request.case_id}"
                )
                continue
            if scope_id not in eligible_ids:
                result.reject(
                    f"allocations_json[{idx}] scope_id {scope_id!r} is not eligible for booking"
                )

            ad = campaign_ads.get(ad_id)
            if ad is None:
                # Could be a peer or wrong-campaign ad — either is unsupported for funding.
                looked_up = evidence.get_ad(ad_id)
                if looked_up is None:
                    result.reject(f"allocations_json[{idx}] unknown ad_id {ad_id!r}")
                elif looked_up.get("campaign_id") != request.campaign_id:
                    result.reject(
                        f"allocations_json[{idx}] ad_id {ad_id!r} belongs to "
                        f"{looked_up.get('campaign_id')!r}, not {request.campaign_id!r}"
                    )
                elif looked_up.get("ad_source") == "peer":
                    result.reject(
                        f"allocations_json[{idx}] peer ad_id {ad_id!r} cannot be funded"
                    )
                else:
                    result.reject(f"allocations_json[{idx}] ad_id {ad_id!r} not usable")

            # Scope spending cap
            max_spend = scope.get("max_spend_usd")
            if max_spend is not None and spend_by_scope[scope_id] > Decimal(str(max_spend)):
                result.reject(
                    f"allocations exceed scope cap for {scope_id}: "
                    f"{spend_by_scope[scope_id]} > {max_spend}"
                )

            # Applicable ad limits at cutoff
            limits = evidence.get_ad_limits(scope_id=scope_id, ad_id=ad_id, as_of=cutoff)
            for lim in limits:
                lim_cap = lim.get("max_spend_usd")
                if lim_cap is None:
                    continue
                if spend_by_scope_ad[key] > Decimal(str(lim_cap)):
                    result.reject(
                        f"allocations exceed ad limit {lim.get('limit_id')} for "
                        f"{scope_id}/{ad_id}: {spend_by_scope_ad[key]} > {lim_cap}"
                    )
                remaining = lim.get("remaining_capacity")
                if remaining is not None and Decimal(str(remaining)) <= 0 and amount > 0:
                    result.reject(
                        f"ad limit {lim.get('limit_id')} has no remaining_capacity for "
                        f"{scope_id}/{ad_id}"
                    )

    if unallocated is not None and allocations is not None:
        reconciled = allocated_total + unallocated
        if reconciled != request.budget_usd:
            result.reject(
                f"budget reconciliation failed: "
                f"sum(allocations)={allocated_total} + unallocated={unallocated} "
                f"!= budget_usd={request.budget_usd}"
            )

    if not isinstance(record.get("rationale"), str):
        result.reject("rationale must be a string")

    return result


def validate_sample_output_row(
    row: dict[str, str],
    *,
    request: MarketingRequest,
    evidence: EvidenceStore,
) -> AllocationValidationResult:
    return validate_allocation_record(row, request=request, evidence=evidence)

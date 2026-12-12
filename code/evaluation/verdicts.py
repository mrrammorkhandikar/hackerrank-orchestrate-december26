"""Verdict enums and aggregation rules for independent evaluation."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Verdict(str, Enum):
    PASS = "PASS"
    PARTIAL = "PARTIAL"
    FAIL = "FAIL"
    UNVERIFIED = "UNVERIFIED"


SEVERITY_ORDER = {
    "none": 0,
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4,
}


def max_severity(a: str, b: str) -> str:
    return a if SEVERITY_ORDER.get(a, 0) >= SEVERITY_ORDER.get(b, 0) else b


def aggregate_overall(
    evidence: Verdict,
    reasoning: Verdict,
    decision: Verdict,
    *,
    hard_violation: bool = False,
    unverified_required_visual: bool = False,
) -> Verdict:
    """Aggregate dimension verdicts.

    Rules:
    - Hard budget/eligibility/historical-evidence violations ⇒ overall FAIL (never PASS).
    - Required but unverified visual claims ⇒ reasoning cannot be unconditional PASS;
      overall is at best PARTIAL / UNVERIFIED, never unconditional PASS.
    - Any FAIL dimension ⇒ FAIL overall.
    - Else any UNVERIFIED ⇒ UNVERIFIED (or PARTIAL if mixed with PASS).
    - Else any PARTIAL ⇒ PARTIAL.
    - Else PASS.
    """
    if hard_violation:
        return Verdict.FAIL
    dims = [evidence, reasoning, decision]
    if Verdict.FAIL in dims:
        return Verdict.FAIL
    if unverified_required_visual and reasoning == Verdict.PASS:
        reasoning = Verdict.UNVERIFIED
        dims = [evidence, reasoning, decision]
    if all(v == Verdict.PASS for v in dims):
        if unverified_required_visual:
            return Verdict.PARTIAL
        return Verdict.PASS
    if Verdict.UNVERIFIED in dims and Verdict.PARTIAL not in dims and Verdict.FAIL not in dims:
        # Mix of PASS + UNVERIFIED → PARTIAL (not unconditional PASS)
        if any(v == Verdict.PASS for v in dims):
            return Verdict.PARTIAL
        return Verdict.UNVERIFIED
    if Verdict.PARTIAL in dims or Verdict.UNVERIFIED in dims:
        return Verdict.PARTIAL
    return Verdict.PASS


@dataclass
class CaseEvaluation:
    case_id: str
    evidence_verdict: Verdict
    reasoning_verdict: Verdict
    decision_verdict: Verdict
    overall_verdict: Verdict
    severity: str = "none"
    reasons: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list)
    trace_steps: list[str] = field(default_factory=list)
    metric_discrepancies: list[dict[str, Any]] = field(default_factory=list)
    constraint_violations: list[str] = field(default_factory=list)
    unverified_claims: list[str] = field(default_factory=list)
    suggested_improvements: list[str] = field(default_factory=list)
    hard_violation: bool = False
    meta: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "evidence_verdict": self.evidence_verdict.value,
            "reasoning_verdict": self.reasoning_verdict.value,
            "decision_verdict": self.decision_verdict.value,
            "overall_verdict": self.overall_verdict.value,
            "severity": self.severity,
            "reasons": list(self.reasons),
            "source_ids": list(self.source_ids),
            "trace_steps": list(self.trace_steps),
            "metric_discrepancies": list(self.metric_discrepancies),
            "constraint_violations": list(self.constraint_violations),
            "unverified_claims": list(self.unverified_claims),
            "suggested_improvements": list(self.suggested_improvements),
            "hard_violation": self.hard_violation,
            "meta": self.meta,
        }

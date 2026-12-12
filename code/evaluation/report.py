"""Markdown evaluation report writers."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Sequence

from .verdicts import CaseEvaluation, Verdict


def write_evaluation_markdown(
    evaluations: Sequence[CaseEvaluation],
    path: Path | str,
    *,
    title: str,
    run_label: str,
    limitations: Sequence[str] | None = None,
    extra_summary: dict | None = None,
) -> Path:
    """Write evaluation.md-style report with one verdict block per case."""
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    overall = Counter(e.overall_verdict.value for e in evaluations)
    evidence_c = Counter(e.evidence_verdict.value for e in evaluations)
    reasoning_c = Counter(e.reasoning_verdict.value for e in evaluations)
    decision_c = Counter(e.decision_verdict.value for e in evaluations)
    hard = sum(1 for e in evaluations if e.hard_violation)
    failure_cats: Counter[str] = Counter()
    for e in evaluations:
        if e.overall_verdict == Verdict.PASS:
            continue
        for v in e.constraint_violations[:3]:
            failure_cats[v.split(":")[0][:80]] += 1
        for r in e.reasons[:2]:
            failure_cats[r[:80]] += 1

    lines: list[str] = []
    lines.append(f"# {title}")
    lines.append("")
    lines.append(f"**Run label:** {run_label}")
    lines.append(f"**Generated (UTC):** {datetime.now(timezone.utc).isoformat()}")
    lines.append(f"**Cases evaluated:** {len(evaluations)}")
    lines.append("")
    lines.append("## Verdict distribution")
    lines.append("")
    lines.append("| Dimension | PASS | PARTIAL | FAIL | UNVERIFIED |")
    lines.append("|-----------|------|---------|------|------------|")
    lines.append(
        f"| Overall | {overall.get('PASS', 0)} | {overall.get('PARTIAL', 0)} | "
        f"{overall.get('FAIL', 0)} | {overall.get('UNVERIFIED', 0)} |"
    )
    lines.append(
        f"| Evidence | {evidence_c.get('PASS', 0)} | {evidence_c.get('PARTIAL', 0)} | "
        f"{evidence_c.get('FAIL', 0)} | {evidence_c.get('UNVERIFIED', 0)} |"
    )
    lines.append(
        f"| Reasoning | {reasoning_c.get('PASS', 0)} | {reasoning_c.get('PARTIAL', 0)} | "
        f"{reasoning_c.get('FAIL', 0)} | {reasoning_c.get('UNVERIFIED', 0)} |"
    )
    lines.append(
        f"| Decision | {decision_c.get('PASS', 0)} | {decision_c.get('PARTIAL', 0)} | "
        f"{decision_c.get('FAIL', 0)} | {decision_c.get('UNVERIFIED', 0)} |"
    )
    lines.append("")
    lines.append(f"**Hard violations:** {hard}")
    lines.append("")
    if extra_summary:
        lines.append("## Run summary")
        lines.append("")
        for key, value in extra_summary.items():
            lines.append(f"- **{key}:** {value}")
        lines.append("")
    if failure_cats:
        lines.append("## Failure categories (top)")
        lines.append("")
        for name, count in failure_cats.most_common(25):
            lines.append(f"- `{count}` × {name}")
        lines.append("")
    lines.append("## Aggregation rules")
    lines.append("")
    lines.append("- Hard budget, eligibility, or historical evidence violations ⇒ overall **FAIL** (never PASS).")
    lines.append("- Required but unverified visual claims ⇒ no unconditional reasoning PASS; overall at best PARTIAL.")
    lines.append("- Any FAIL dimension ⇒ overall FAIL.")
    lines.append("- Mixed PASS + UNVERIFIED ⇒ PARTIAL.")
    lines.append("")
    if limitations:
        lines.append("## Limitations")
        lines.append("")
        for item in limitations:
            lines.append(f"- {item}")
        lines.append("")
    lines.append("## Per-case verdicts")
    lines.append("")
    for e in evaluations:
        lines.append(f"### {e.case_id}")
        lines.append("")
        lines.append(
            f"- **Overall:** {e.overall_verdict.value} | **Evidence:** {e.evidence_verdict.value} | "
            f"**Reasoning:** {e.reasoning_verdict.value} | **Decision:** {e.decision_verdict.value}"
        )
        lines.append(f"- **Severity:** {e.severity}")
        if e.hard_violation:
            lines.append("- **Hard violation:** yes")
        if e.reasons:
            lines.append("- **Reasons:**")
            for r in e.reasons[:12]:
                lines.append(f"  - {r}")
        if e.source_ids:
            lines.append(f"- **Source IDs:** {', '.join(e.source_ids[:20])}")
        if e.trace_steps:
            lines.append(f"- **Trace steps:** {', '.join(e.trace_steps[:15])}")
        if e.metric_discrepancies:
            lines.append(f"- **Metric discrepancies:** {len(e.metric_discrepancies)}")
        if e.constraint_violations:
            lines.append("- **Constraint violations:**")
            for v in e.constraint_violations[:8]:
                lines.append(f"  - {v}")
        if e.unverified_claims:
            lines.append("- **Unverified claims:**")
            for u in e.unverified_claims[:8]:
                lines.append(f"  - {u}")
        if e.suggested_improvements:
            lines.append("- **Suggested improvements:**")
            for s in e.suggested_improvements[:8]:
                lines.append(f"  - {s}")
        lines.append("")

    dest.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return dest


def write_evaluations_json(evaluations: Iterable[CaseEvaluation], path: Path | str) -> Path:
    import json

    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    payload = [e.as_dict() for e in evaluations]
    dest.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8", newline="\n")
    return dest

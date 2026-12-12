"""Token usage and cost report generator for evaluation/usage_report.md."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

from marketing.ai.usage import UsageEvent, UsageTracker


# Documented list prices (USD per 1M tokens). Update date and source when changing.
# Used only when provider does not report cost and estimation is requested.
PRICING_CATALOG: dict[str, dict[str, Any]] = {
    # Placeholders intentionally empty of invented live prices for unknown models.
    # Add entries only with dated public pricing sources.
}


PRICING_SOURCE_NOTE = (
    "Cost estimation uses PRICING_CATALOG entries with an explicit source and date. "
    "If a model has no catalog entry and the provider did not report cost, cost is marked unknown."
)


def estimate_cost_usd(model: str | None, input_tokens: int, output_tokens: int) -> float | None:
    if not model or model not in PRICING_CATALOG:
        return None
    entry = PRICING_CATALOG[model]
    in_rate = entry.get("input_per_mtok")
    out_rate = entry.get("output_per_mtok")
    if in_rate is None or out_rate is None:
        return None
    return (input_tokens / 1_000_000.0) * float(in_rate) + (output_tokens / 1_000_000.0) * float(out_rate)


def summarize_usage(
    tracker: UsageTracker | Mapping[str, Any] | None,
    *,
    request_count: int,
    run_label: str,
    role: str = "agent",
) -> dict[str, Any]:
    if tracker is None:
        events: list[dict[str, Any]] = []
        model_calls = 0
        input_tokens = 0
        output_tokens = 0
        total_tokens = 0
        estimated = None
        cache_hits = 0
        failed = 0
    elif isinstance(tracker, UsageTracker):
        events = tracker.as_dict()["events"]
        model_calls = tracker.model_call_count
        input_tokens = tracker.input_tokens
        output_tokens = tracker.output_tokens
        total_tokens = tracker.total_tokens
        estimated = tracker.estimated_cost_usd()
        cache_hits = sum(1 for e in tracker.events if e.cache_hit)
        failed = sum(1 for e in tracker.events if e.error)
    else:
        events = list(tracker.get("events") or [])
        model_calls = int(tracker.get("model_calls") or 0)
        input_tokens = int(tracker.get("input_tokens") or 0)
        output_tokens = int(tracker.get("output_tokens") or 0)
        total_tokens = int(tracker.get("total_tokens") or 0)
        estimated = tracker.get("estimated_cost_usd")
        cache_hits = sum(1 for e in events if e.get("cache_hit"))
        failed = sum(1 for e in events if e.get("error"))

    per_model: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "model_calls": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "cache_hits": 0,
            "failed_or_retried": 0,
            "estimated_cost_usd": None,
            "usage_sources": set(),
        }
    )
    cost_known = True
    cost_total = 0.0
    any_cost = False
    for e in events:
        key = f"{e.get('provider')}:{e.get('model') or 'unknown'}"
        bucket = per_model[key]
        if e.get("cache_hit"):
            bucket["cache_hits"] += 1
        elif e.get("usage_source") not in {"none", None} and not e.get("error"):
            bucket["model_calls"] += 1
        if e.get("error"):
            bucket["failed_or_retried"] += 1
        bucket["input_tokens"] += int(e.get("input_tokens") or 0)
        bucket["output_tokens"] += int(e.get("output_tokens") or 0)
        bucket["total_tokens"] += int(
            e.get("total_tokens") or (int(e.get("input_tokens") or 0) + int(e.get("output_tokens") or 0))
        )
        bucket["usage_sources"].add(e.get("usage_source") or "none")
        event_cost = e.get("estimated_cost_usd")
        if event_cost is None and not e.get("cache_hit"):
            event_cost = estimate_cost_usd(
                e.get("model"), int(e.get("input_tokens") or 0), int(e.get("output_tokens") or 0)
            )
        if event_cost is None and not e.get("cache_hit") and e.get("usage_source") not in {"none", None}:
            # Live/estimated call without pricing → unknown
            if e.get("usage_source") in {"provider_reported", "estimated"}:
                cost_known = False
        elif event_cost is not None:
            any_cost = True
            cost_total += float(event_cost)
            if bucket["estimated_cost_usd"] is None:
                bucket["estimated_cost_usd"] = 0.0
            bucket["estimated_cost_usd"] += float(event_cost)

    if estimated is not None:
        any_cost = True
        cost_total = float(estimated)
    elif not any_cost and model_calls == 0:
        cost_known = True
        cost_total = 0.0
    elif not any_cost and model_calls > 0:
        cost_known = False

    per_model_out = {}
    for key, bucket in per_model.items():
        per_model_out[key] = {
            **{k: v for k, v in bucket.items() if k != "usage_sources"},
            "usage_sources": sorted(bucket["usage_sources"]),
        }

    req_n = max(1, int(request_count))
    return {
        "run_label": run_label,
        "role": role,
        "request_count": request_count,
        "model_calls": model_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "cache_hits": cache_hits,
        "failed_or_retried_events": failed,
        "estimated_cost_usd": cost_total if cost_known else None,
        "cost_status": "known" if cost_known else "unknown",
        "avg_tokens_per_request": total_tokens / req_n,
        "estimated_cost_per_request": (cost_total / req_n) if cost_known else None,
        "per_model": per_model_out,
        "pricing_note": PRICING_SOURCE_NOTE,
    }


def write_usage_report_markdown(
    summaries: Sequence[Mapping[str, Any]],
    path: Path | str,
    *,
    title: str = "Token Usage and Cost Analysis",
    correspond_to: str | None = None,
) -> Path:
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    lines.append(f"# {title}")
    lines.append("")
    lines.append(f"**Generated (UTC):** {datetime.now(timezone.utc).isoformat()}")
    if correspond_to:
        lines.append(f"**Corresponds to:** {correspond_to}")
    lines.append("")
    lines.append(PRICING_SOURCE_NOTE)
    lines.append("")
    for summary in summaries:
        lines.append(f"## {summary.get('role', 'run').title()} — {summary.get('run_label')}")
        lines.append("")
        lines.append(f"- **Request count:** {summary.get('request_count')}")
        lines.append(f"- **Model calls (fresh, non-cache):** {summary.get('model_calls')}")
        lines.append(f"- **Input tokens:** {summary.get('input_tokens')}")
        lines.append(f"- **Output tokens:** {summary.get('output_tokens')}")
        lines.append(f"- **Total tokens:** {summary.get('total_tokens')}")
        lines.append(f"- **Cached responses:** {summary.get('cache_hits')}")
        lines.append(f"- **Failed/retried events:** {summary.get('failed_or_retried_events')}")
        lines.append(f"- **Average tokens per request:** {summary.get('avg_tokens_per_request')}")
        if summary.get("cost_status") == "unknown":
            lines.append("- **Estimated total cost:** unknown (pricing unavailable)")
            lines.append("- **Estimated cost per request:** unknown")
        else:
            lines.append(f"- **Estimated total cost (USD):** {summary.get('estimated_cost_usd')}")
            lines.append(f"- **Estimated cost per request (USD):** {summary.get('estimated_cost_per_request')}")
        lines.append("")
        per_model = summary.get("per_model") or {}
        if per_model:
            lines.append("### Per-model breakdown")
            lines.append("")
            lines.append("| Provider:Model | Calls | In | Out | Total | Cache hits | Cost USD | Sources |")
            lines.append("|----------------|-------|----|-----|-------|------------|----------|---------|")
            for key, bucket in sorted(per_model.items()):
                cost = bucket.get("estimated_cost_usd")
                cost_s = "unknown" if cost is None and bucket.get("model_calls") else str(cost)
                lines.append(
                    f"| {key} | {bucket.get('model_calls')} | {bucket.get('input_tokens')} | "
                    f"{bucket.get('output_tokens')} | {bucket.get('total_tokens')} | "
                    f"{bucket.get('cache_hits')} | {cost_s} | "
                    f"{', '.join(bucket.get('usage_sources') or [])} |"
                )
            lines.append("")
        else:
            lines.append("_No model events recorded (deterministic-only runs report zero model calls)._")
            lines.append("")

    # Overall totals across summaries
    if len(summaries) > 1:
        lines.append("## Overall totals")
        lines.append("")
        total_calls = sum(int(s.get("model_calls") or 0) for s in summaries)
        total_tok = sum(int(s.get("total_tokens") or 0) for s in summaries)
        lines.append(f"- **Combined model calls:** {total_calls}")
        lines.append(f"- **Combined total tokens:** {total_tok}")
        if any(s.get("cost_status") == "unknown" for s in summaries):
            lines.append("- **Combined estimated cost:** unknown")
        else:
            combined = sum(float(s.get("estimated_cost_usd") or 0) for s in summaries)
            lines.append(f"- **Combined estimated cost (USD):** {combined}")
        lines.append("")

    dest.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return dest

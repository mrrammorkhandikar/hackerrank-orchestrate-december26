"""Per-case runtime tracing compatible with agent_trace_instructions.md spirit."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .ai.usage import UsageTracker


@dataclass
class ToolCallTrace:
    name: str
    arguments: dict[str, Any] = field(default_factory=dict)
    result_summary: Any = None
    error: str | None = None


@dataclass
class CaseTrace:
    case_id: str
    started_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    provider: str | None = None
    model: str | None = None
    mode: str | None = None
    input_request: dict[str, Any] = field(default_factory=dict)
    brief_ref: dict[str, Any] = field(default_factory=dict)
    evidence_ids: list[str] = field(default_factory=list)
    constraint_interpretation: dict[str, Any] = field(default_factory=dict)
    candidate_classifications: dict[str, Any] = field(default_factory=dict)
    optimization: dict[str, Any] = field(default_factory=dict)
    creative_inspection: list[dict[str, Any]] = field(default_factory=list)
    comparison_calculations: list[dict[str, Any]] = field(default_factory=list)
    tool_calls: list[ToolCallTrace] = field(default_factory=list)
    model_calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cache_hits: int = 0
    estimated_cost_usd: float | None = None
    usage_source: str = "none"
    routing: dict[str, Any] = field(default_factory=dict)
    validation: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    retries: int = 0
    fallback_decisions: list[str] = field(default_factory=list)
    final_result: dict[str, Any] | None = None

    def record_tool(self, name: str, arguments: dict[str, Any], result_summary: Any = None, error: str | None = None) -> None:
        # Never record credentials.
        safe_args = {k: v for k, v in arguments.items() if "key" not in k.lower() and "token" not in k.lower()}
        self.tool_calls.append(
            ToolCallTrace(name=name, arguments=safe_args, result_summary=result_summary, error=error)
        )

    def apply_usage(self, usage: UsageTracker | dict[str, Any], *, case_id: str | None = None) -> None:
        """Apply per-case usage only. Never pass a shared cumulative tracker without case_id."""
        if isinstance(usage, dict):
            summary = usage
        elif case_id:
            summary = usage.as_dict_for_case(case_id)
        else:
            summary = usage.as_dict()
        self.model_calls = int(summary.get("model_calls") or 0)
        self.input_tokens = int(summary.get("input_tokens") or 0)
        self.output_tokens = int(summary.get("output_tokens") or 0)
        self.cache_hits = int(summary.get("cache_hits") or 0)
        self.estimated_cost_usd = summary.get("estimated_cost_usd")
        sources = {
            str(e.get("usage_source"))
            for e in (summary.get("events") or [])
            if isinstance(e, dict) and e.get("usage_source")
        }
        if not sources or sources == {"none"}:
            self.usage_source = "none"
        elif "provider_reported" in sources:
            self.usage_source = "provider_reported"
        elif "estimated" in sources:
            self.usage_source = "estimated"
        else:
            self.usage_source = "mixed"

    def as_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "started_at": self.started_at,
            "provider": self.provider,
            "model": self.model,
            "mode": self.mode,
            "input_request": self.input_request,
            "brief_ref": self.brief_ref,
            "evidence_ids": list(self.evidence_ids),
            "constraint_interpretation": self.constraint_interpretation,
            "candidate_classifications": self.candidate_classifications,
            "optimization": self.optimization,
            "creative_inspection": list(self.creative_inspection),
            "comparison_calculations": list(self.comparison_calculations),
            "tool_calls": [
                {
                    "name": t.name,
                    "arguments": t.arguments,
                    "result_summary": t.result_summary,
                    "error": t.error,
                }
                for t in self.tool_calls
            ],
            "model_calls": self.model_calls,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cache_hits": self.cache_hits,
            "estimated_cost_usd": self.estimated_cost_usd,
            "usage_source": self.usage_source,
            "routing": self.routing,
            "validation": self.validation,
            "errors": list(self.errors),
            "retries": self.retries,
            "fallback_decisions": list(self.fallback_decisions),
            "final_result": self.final_result,
        }

    def write_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.as_dict(), ensure_ascii=False, indent=2, default=str), encoding="utf-8")

"""Token and cost usage tracking (actual vs estimated)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class UsageEvent:
    provider: str
    model: str | None
    operation: str
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float | None = None
    usage_source: str = "none"  # provider_reported | estimated | none | cache_hit
    cache_hit: bool = False
    error: str | None = None
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class UsageTracker:
    events: list[UsageEvent] = field(default_factory=list)

    def record(self, event: UsageEvent) -> None:
        self.events.append(event)

    @property
    def model_call_count(self) -> int:
        return sum(1 for e in self.events if not e.cache_hit and e.usage_source != "none" and e.error is None)

    @property
    def input_tokens(self) -> int:
        return sum(e.input_tokens for e in self.events)

    @property
    def output_tokens(self) -> int:
        return sum(e.output_tokens for e in self.events)

    @property
    def total_tokens(self) -> int:
        return sum(e.total_tokens or (e.input_tokens + e.output_tokens) for e in self.events)

    def estimated_cost_usd(self) -> float | None:
        costs = [e.estimated_cost_usd for e in self.events if e.estimated_cost_usd is not None]
        if not costs:
            return None
        return float(sum(costs))

    def as_dict(self) -> dict[str, Any]:
        return {
            "model_calls": self.model_call_count,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "estimated_cost_usd": self.estimated_cost_usd(),
            "events": [
                {
                    "provider": e.provider,
                    "model": e.model,
                    "operation": e.operation,
                    "input_tokens": e.input_tokens,
                    "output_tokens": e.output_tokens,
                    "total_tokens": e.total_tokens,
                    "estimated_cost_usd": e.estimated_cost_usd,
                    "usage_source": e.usage_source,
                    "cache_hit": e.cache_hit,
                    "error": e.error,
                }
                for e in self.events
            ],
        }

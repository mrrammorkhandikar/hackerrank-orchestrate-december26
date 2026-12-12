"""Token and cost usage tracking with per-case attribution.

Events are stamped with ``case_id`` from a thread-local context so concurrent
cases cannot steal each other's tokens. Summaries must use per-case filters or
the shared tracker — never sum cumulative per-case trace totals.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence


_case_context = threading.local()


def set_active_case_id(case_id: str | None) -> None:
    _case_context.case_id = case_id


def get_active_case_id() -> str | None:
    return getattr(_case_context, "case_id", None)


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
    case_id: str | None = None
    attempt: int | None = None
    success: bool | None = None
    meta: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "model": self.model,
            "operation": self.operation,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "estimated_cost_usd": self.estimated_cost_usd,
            "usage_source": self.usage_source,
            "cache_hit": self.cache_hit,
            "error": self.error,
            "case_id": self.case_id,
            "attempt": self.attempt,
            "success": self.success,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> UsageEvent:
        return cls(
            provider=str(data.get("provider") or "unknown"),
            model=data.get("model"),
            operation=str(data.get("operation") or "unknown"),
            input_tokens=int(data.get("input_tokens") or 0),
            output_tokens=int(data.get("output_tokens") or 0),
            total_tokens=int(data.get("total_tokens") or 0),
            estimated_cost_usd=data.get("estimated_cost_usd"),
            usage_source=str(data.get("usage_source") or "none"),
            cache_hit=bool(data.get("cache_hit")),
            error=data.get("error"),
            case_id=data.get("case_id"),
            attempt=data.get("attempt"),
            success=data.get("success"),
            meta=dict(data.get("meta") or {}),
        )


def _is_billable_attempt(event: UsageEvent) -> bool:
    """Live attempt that consumed a provider slot (success or failure), excluding pure cache hits."""
    if event.cache_hit and event.error is None and event.usage_source in {"none", "cache_hit"}:
        return False
    if event.usage_source == "none" and event.error is None and not event.cache_hit:
        # Deterministic fallback / no-op provider events.
        return False
    if event.error is not None:
        return True
    return event.usage_source in {"provider_reported", "estimated"}


def _is_successful_model_call(event: UsageEvent) -> bool:
    return (
        not event.cache_hit
        and event.error is None
        and event.usage_source in {"provider_reported", "estimated"}
    )


def summarize_events(events: Sequence[UsageEvent]) -> dict[str, Any]:
    successful = [e for e in events if _is_successful_model_call(e)]
    attempts = [e for e in events if _is_billable_attempt(e)]
    failed = [e for e in events if e.error is not None]
    provider_reported = [e for e in events if e.usage_source == "provider_reported" and e.error is None]
    estimated_only = [e for e in events if e.usage_source == "estimated" and e.error is None]
    costs = [e.estimated_cost_usd for e in events if e.estimated_cost_usd is not None]
    return {
        "model_calls": len(successful),
        "model_call_attempts": len(attempts),
        "failed_attempts": len(failed),
        "input_tokens": sum(e.input_tokens for e in events),
        "output_tokens": sum(e.output_tokens for e in events),
        "total_tokens": sum(e.total_tokens or (e.input_tokens + e.output_tokens) for e in events),
        "estimated_cost_usd": float(sum(costs)) if costs else None,
        "provider_reported_input_tokens": sum(e.input_tokens for e in provider_reported),
        "provider_reported_output_tokens": sum(e.output_tokens for e in provider_reported),
        "estimated_input_tokens": sum(e.input_tokens for e in estimated_only),
        "estimated_output_tokens": sum(e.output_tokens for e in estimated_only),
        "cache_hits": sum(1 for e in events if e.cache_hit),
        "events": [e.to_dict() for e in events],
        "attribution": "event_list",
    }


@dataclass
class UsageTracker:
    events: list[UsageEvent] = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def record(self, event: UsageEvent) -> None:
        if not event.case_id:
            event.case_id = get_active_case_id()
        with self._lock:
            self.events.append(event)

    def extend(self, events: Iterable[UsageEvent]) -> None:
        with self._lock:
            for event in events:
                if not event.case_id:
                    event.case_id = get_active_case_id()
                self.events.append(event)

    def events_for_case(self, case_id: str) -> list[UsageEvent]:
        with self._lock:
            return [e for e in self.events if e.case_id == case_id]

    def snapshot_events(self) -> list[UsageEvent]:
        with self._lock:
            return list(self.events)

    @property
    def model_call_count(self) -> int:
        with self._lock:
            return sum(1 for e in self.events if _is_successful_model_call(e))

    @property
    def model_call_attempts(self) -> int:
        with self._lock:
            return sum(1 for e in self.events if _is_billable_attempt(e))

    @property
    def input_tokens(self) -> int:
        with self._lock:
            return sum(e.input_tokens for e in self.events)

    @property
    def output_tokens(self) -> int:
        with self._lock:
            return sum(e.output_tokens for e in self.events)

    @property
    def total_tokens(self) -> int:
        with self._lock:
            return sum(e.total_tokens or (e.input_tokens + e.output_tokens) for e in self.events)

    def estimated_cost_usd(self) -> float | None:
        with self._lock:
            costs = [e.estimated_cost_usd for e in self.events if e.estimated_cost_usd is not None]
        if not costs:
            return None
        return float(sum(costs))

    def as_dict(self) -> dict[str, Any]:
        with self._lock:
            return summarize_events(list(self.events))

    def as_dict_for_case(self, case_id: str) -> dict[str, Any]:
        return summarize_events(self.events_for_case(case_id))

    def load_events(self, payloads: Sequence[dict[str, Any]]) -> None:
        """Restore historical events (e.g. from a resume ledger) without double-stamping."""
        restored = [UsageEvent.from_dict(p) for p in payloads]
        with self._lock:
            self.events.extend(restored)

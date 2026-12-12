"""Pre-request spend / call-count enforcement for live provider calls."""

from __future__ import annotations

import json
import os
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .errors import AIProviderError
from .pricing import conservative_call_cost_usd, pricing_known


@dataclass
class SpendGuard:
    """Thread-safe budget used before each live (non-cache) provider request.

    When ``max_estimated_cost_usd`` is set, the configured model MUST have a
    catalog price. Otherwise the guard refuses calls rather than pretending a
    dollar cap is enforceable.

    Optional ``persist_path`` keeps counters durable across process interruption
    and resume so call/cost limits cannot reset silently.
    """

    max_model_calls: int | None = None
    max_estimated_cost_usd: float | None = None
    model: str | None = None
    model_calls_used: int = 0
    cost_used_usd: float = 0.0
    persist_path: Path | None = None
    min_interval_seconds: float = 0.0
    _last_authorize_mono: float = 0.0
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def require_enforceable_cost_cap(self) -> None:
        if self.max_estimated_cost_usd is None:
            return
        if not pricing_known(self.model):
            raise AIProviderError(
                "Hard spending cap requested but model pricing is unknown/unavailable "
                f"for model={self.model!r}; refusing paid calls.",
                retryable=False,
            )

    def authorize_live_call(self) -> float:
        """Reserve one live call using a conservative cost estimate.

        Returns the reserved conservative USD amount (0.0 when no cost cap).
        Raises AIProviderError when limits would be exceeded.
        """
        import time as _time

        # Pace outside the reservation math, but serialize interval under the lock.
        with self._lock:
            if self.min_interval_seconds > 0:
                now = _time.monotonic()
                wait = self.min_interval_seconds - (now - self._last_authorize_mono)
            else:
                wait = 0.0
        if wait > 0:
            _time.sleep(wait)

        with self._lock:
            self.require_enforceable_cost_cap()
            if self.max_model_calls is not None and self.model_calls_used >= self.max_model_calls:
                raise AIProviderError(
                    f"Model call budget exhausted ({self.model_calls_used}/{self.max_model_calls}).",
                    retryable=False,
                )
            reserved = 0.0
            if self.max_estimated_cost_usd is not None:
                est = conservative_call_cost_usd(self.model)
                if est is None:
                    raise AIProviderError(
                        f"Cannot estimate cost for model={self.model!r}; refusing paid call.",
                        retryable=False,
                    )
                if self.cost_used_usd + est > self.max_estimated_cost_usd + 1e-12:
                    raise AIProviderError(
                        "Estimated API cost budget would be exceeded "
                        f"(used={self.cost_used_usd:.6f} reserved={est:.6f} "
                        f"cap={self.max_estimated_cost_usd}).",
                        retryable=False,
                    )
                reserved = float(est)
                # Reserve conservatively so concurrent/retry paths cannot overshoot.
                self.cost_used_usd += reserved
            self.model_calls_used += 1
            self._last_authorize_mono = _time.monotonic()
            self._persist_unlocked()
            return reserved

    def settle_live_call(self, *, reserved_usd: float, actual_cost_usd: float | None) -> None:
        """Replace reserved conservative cost with actual estimated cost when known."""
        with self._lock:
            if reserved_usd:
                self.cost_used_usd = max(0.0, self.cost_used_usd - float(reserved_usd))
            if actual_cost_usd is not None:
                self.cost_used_usd += float(actual_cost_usd)
            self._persist_unlocked()

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "model_calls_used": self.model_calls_used,
                "cost_used_usd": self.cost_used_usd,
                "max_model_calls": self.max_model_calls,
                "max_estimated_cost_usd": self.max_estimated_cost_usd,
                "model": self.model,
            }

    def restore(self, payload: dict[str, Any]) -> None:
        """Restore counters from a persisted ledger (resume after interruption)."""
        with self._lock:
            self.model_calls_used = int(payload.get("model_calls_used") or 0)
            self.cost_used_usd = float(payload.get("cost_used_usd") or 0.0)
            if payload.get("model"):
                self.model = str(payload["model"])
            self._persist_unlocked()

    def _persist_unlocked(self) -> None:
        if self.persist_path is None:
            return
        path = Path(self.persist_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "model_calls_used": self.model_calls_used,
            "cost_used_usd": self.cost_used_usd,
            "max_model_calls": self.max_model_calls,
            "max_estimated_cost_usd": self.max_estimated_cost_usd,
            "model": self.model,
        }
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)

    @classmethod
    def load_or_create(
        cls,
        *,
        persist_path: Path | None,
        max_model_calls: int | None,
        max_estimated_cost_usd: float | None,
        model: str | None,
    ) -> SpendGuard:
        guard = cls(
            max_model_calls=max_model_calls,
            max_estimated_cost_usd=max_estimated_cost_usd,
            model=model,
            persist_path=persist_path,
        )
        if persist_path is not None and Path(persist_path).is_file():
            data = json.loads(Path(persist_path).read_text(encoding="utf-8"))
            guard.model_calls_used = int(data.get("model_calls_used") or 0)
            guard.cost_used_usd = float(data.get("cost_used_usd") or 0.0)
            # Caps come from the current authorized run; do not shrink silently from disk.
            if data.get("model") and not guard.model:
                guard.model = str(data["model"])
        return guard

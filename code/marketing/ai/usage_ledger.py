"""Persistent usage ledger for checkpoint resume and SpendGuard continuity."""

from __future__ import annotations

import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from .usage import UsageEvent, UsageTracker


class UsageLedger:
    """Append-only JSON ledger of usage events + spend snapshot metadata."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        if not self.path.is_file():
            self._atomic_write(
                {
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "events": [],
                    "failed_attempts": [],
                    "case_ids_completed": [],
                }
            )

    def _read(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _atomic_write(self, payload: dict[str, Any]) -> None:
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        os.replace(tmp, self.path)

    def load_into(self, tracker: UsageTracker) -> dict[str, Any]:
        with self._lock:
            data = self._read()
            tracker.load_events(list(data.get("events") or []))
            return data

    def append_events(
        self,
        events: Sequence[UsageEvent | dict[str, Any]],
        *,
        case_id: str | None = None,
        mark_completed: bool = False,
    ) -> None:
        payloads = [
            e.to_dict() if isinstance(e, UsageEvent) else dict(e)
            for e in events
        ]
        with self._lock:
            data = self._read()
            existing = list(data.get("events") or [])
            # Avoid duplicating events already restored for a completed case.
            if case_id and case_id in set(data.get("case_ids_completed") or []):
                return
            existing.extend(payloads)
            data["events"] = existing
            data["updated_at"] = datetime.now(timezone.utc).isoformat()
            if mark_completed and case_id:
                completed = list(data.get("case_ids_completed") or [])
                if case_id not in completed:
                    completed.append(case_id)
                data["case_ids_completed"] = completed
            self._atomic_write(data)

    def record_failed_attempt(
        self,
        *,
        case_id: str,
        error: str,
        attempt: int,
        retries: int,
        redacted: bool = True,
    ) -> None:
        safe_error = _redact_error(error) if redacted else error
        with self._lock:
            data = self._read()
            fails = list(data.get("failed_attempts") or [])
            fails.append(
                {
                    "case_id": case_id,
                    "error": safe_error,
                    "attempt": attempt,
                    "retries": retries,
                    "recorded_at": datetime.now(timezone.utc).isoformat(),
                }
            )
            data["failed_attempts"] = fails
            data["updated_at"] = datetime.now(timezone.utc).isoformat()
            self._atomic_write(data)

    def completed_case_ids(self) -> set[str]:
        with self._lock:
            data = self._read()
            return set(data.get("case_ids_completed") or [])


def _redact_error(message: str) -> str:
    import re

    text = str(message or "")
    text = re.sub(r"(?i)(api[_-]?key|token|bearer|authorization)\s*[:=]\s*\S+", r"\1=***", text)
    text = re.sub(r"AIza[0-9A-Za-z\-_]{10,}", "AIza***", text)
    text = re.sub(r"sk-[A-Za-z0-9]{10,}", "sk-***", text)
    return text[:2000]

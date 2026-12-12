"""Bounded-concurrency batch runner with atomic checkpoints and resume."""

from __future__ import annotations

import hashlib
import json
import os
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Sequence

from .ai.config import ProviderConfig, load_provider_config
from .ai.pricing import pricing_known
from .ai.provider import AIProvider, AIProviderError, create_provider
from .ai.spend_guard import SpendGuard
from .ai.usage import UsageTracker
from .csv_serialize import CsvSerializationError, validate_output_csv, write_output_csv_atomic
from .evidence import EvidenceStore
from .paths import DatasetPaths
from .pipeline import PlanRecord, run_case_pipeline
from .requests_loader import load_sample_requests, load_scored_requests
from .version import CHECKPOINT_SCHEMA_VERSION, PROMPT_VERSION, SOLUTION_VERSION


def dataset_content_hash(paths: DatasetPaths) -> str:
    """Stable hash over request CSV sizes/mtimes and sqlite filenames (not full bytes)."""
    h = hashlib.sha256()
    for path in (
        paths.sample_requests_csv,
        paths.scored_requests_csv,
        *paths.all_sqlite_paths().values(),
    ):
        st = path.stat()
        h.update(path.name.encode("utf-8"))
        h.update(str(st.st_size).encode("utf-8"))
        h.update(str(int(st.st_mtime)).encode("utf-8"))
    return h.hexdigest()[:32]


@dataclass
class BatchConfig:
    prefer_sample: bool = True
    use_ai_interpretation: bool = True
    use_multimodal: bool = False
    deterministic: bool = True
    provider_name: str | None = None
    model: str | None = None
    max_workers: int = 2
    max_retries: int = 2
    retry_backoff_seconds: float = 1.0
    dry_run: bool = False
    max_model_calls: int | None = None
    max_estimated_cost_usd: float | None = None
    allow_paid: bool = False
    solution_version: str = SOLUTION_VERSION
    prompt_version: str = PROMPT_VERSION


@dataclass
class CaseRunResult:
    case_id: str
    success: bool
    record: PlanRecord | None = None
    error: str | None = None
    retries: int = 0
    from_checkpoint: bool = False
    usage: dict[str, Any] = field(default_factory=dict)
    fallback_reason: str | None = None
    elapsed_seconds: float = 0.0


@dataclass
class BatchResult:
    case_ids: list[str]
    results: dict[str, CaseRunResult]
    ordered_records: list[PlanRecord]
    failures: list[str]
    dataset_hash: str
    config_fingerprint: dict[str, Any]
    usage_aggregate: dict[str, Any]
    elapsed_seconds: float
    output_path: Path | None = None
    incomplete: bool = False


def config_fingerprint(cfg: BatchConfig, provider_cfg: ProviderConfig) -> dict[str, Any]:
    return {
        "schema_version": CHECKPOINT_SCHEMA_VERSION,
        "solution_version": cfg.solution_version,
        "prompt_version": cfg.prompt_version,
        "prefer_sample": cfg.prefer_sample,
        "use_ai_interpretation": cfg.use_ai_interpretation,
        "use_multimodal": cfg.use_multimodal,
        "deterministic": cfg.deterministic,
        "provider": cfg.provider_name or provider_cfg.resolved_provider_name(),
        "model": cfg.model or provider_cfg.model,
        "allow_paid": cfg.allow_paid or provider_cfg.allow_paid_calls,
    }


class CheckpointStore:
    """Per-case atomic JSON checkpoints associated with dataset/config versions."""

    def __init__(self, directory: Path, *, dataset_hash: str, fingerprint: dict[str, Any]) -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.dataset_hash = dataset_hash
        self.fingerprint = fingerprint
        meta_path = self.directory / "_batch_meta.json"
        if meta_path.is_file():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            if meta.get("dataset_hash") != dataset_hash or meta.get("fingerprint") != fingerprint:
                raise ValueError(
                    "Checkpoint directory is stale or incompatible with current dataset/config. "
                    "Use a fresh --checkpoint-dir or delete incompatible checkpoints."
                )
        else:
            self._atomic_write(
                meta_path,
                {
                    "dataset_hash": dataset_hash,
                    "fingerprint": fingerprint,
                    "created_at": datetime.now(timezone.utc).isoformat(),
                },
            )

    def path_for(self, case_id: str) -> Path:
        safe = case_id.replace("/", "_")
        return self.directory / f"{safe}.json"

    def _atomic_write(self, path: Path, payload: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        os.replace(tmp, path)

    def load(self, case_id: str) -> dict[str, Any] | None:
        path = self.path_for(case_id)
        if not path.is_file():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("dataset_hash") != self.dataset_hash:
            raise ValueError(f"Stale checkpoint dataset_hash for {case_id}")
        if data.get("fingerprint") != self.fingerprint:
            raise ValueError(f"Incompatible checkpoint fingerprint for {case_id}")
        if data.get("schema_version") != CHECKPOINT_SCHEMA_VERSION:
            raise ValueError(f"Incompatible checkpoint schema for {case_id}")
        if not data.get("success"):
            return None
        return data

    def save_success(self, case_id: str, record: PlanRecord, usage: dict[str, Any]) -> None:
        payload = {
            "schema_version": CHECKPOINT_SCHEMA_VERSION,
            "dataset_hash": self.dataset_hash,
            "fingerprint": self.fingerprint,
            "case_id": case_id,
            "success": True,
            "saved_at": datetime.now(timezone.utc).isoformat(),
            "record": {
                "case_id": record.case_id,
                "allocations_json": record.allocations_json,
                "unallocated_budget_usd": record.unallocated_budget_usd,
                "decision_metrics_json": record.decision_metrics_json,
                "creative_recommendations_json": record.creative_recommendations_json,
                "comparisons_json": record.comparisons_json,
                "evidence_refs_json": record.evidence_refs_json,
                "rationale": record.rationale,
                "meta": record.meta,
            },
            "usage": usage,
            "usage_counted": True,
        }
        self._atomic_write(self.path_for(case_id), payload)

    def save_failure(self, case_id: str, error: str, retries: int) -> None:
        payload = {
            "schema_version": CHECKPOINT_SCHEMA_VERSION,
            "dataset_hash": self.dataset_hash,
            "fingerprint": self.fingerprint,
            "case_id": case_id,
            "success": False,
            "saved_at": datetime.now(timezone.utc).isoformat(),
            "error": error,
            "retries": retries,
            "usage_counted": False,
        }
        self._atomic_write(self.path_for(case_id), payload)


def _plan_from_checkpoint(data: dict[str, Any]) -> PlanRecord:
    rec = data["record"]
    return PlanRecord(
        case_id=rec["case_id"],
        allocations_json=rec["allocations_json"],
        unallocated_budget_usd=rec["unallocated_budget_usd"],
        decision_metrics_json=rec["decision_metrics_json"],
        creative_recommendations_json=rec["creative_recommendations_json"],
        comparisons_json=rec["comparisons_json"],
        evidence_refs_json=rec["evidence_refs_json"],
        rationale=rec["rationale"],
        meta=dict(rec.get("meta") or {}),
    )


def _thread_local_store_factory(paths: DatasetPaths) -> Callable[[], EvidenceStore]:
    local = threading.local()

    def get_store() -> EvidenceStore:
        store = getattr(local, "store", None)
        if store is None:
            store = EvidenceStore.open(paths)
            local.store = store
        return store

    return get_store


def resolve_case_ids(
    *,
    prefer_sample: bool,
    case_id: str | None = None,
    all_cases: bool = False,
    limit: int | None = None,
    paths: DatasetPaths | None = None,
) -> list[str]:
    dataset = paths or DatasetPaths.from_repo_root()
    requests = load_sample_requests(dataset) if prefer_sample else load_scored_requests(dataset)
    ordered = [r.case_id for r in requests]
    if case_id:
        if case_id not in ordered:
            raise KeyError(f"case_id {case_id!r} not in {'sample' if prefer_sample else 'scored'} requests")
        return [case_id]
    if not all_cases and limit is None:
        raise ValueError("Specify --all, --case, or --limit")
    if limit is not None:
        ordered = ordered[: max(0, int(limit))]
    return ordered


def run_batch(
    case_ids: Sequence[str],
    *,
    paths: DatasetPaths | None = None,
    batch_config: BatchConfig | None = None,
    provider: AIProvider | None = None,
    usage_tracker: UsageTracker | None = None,
    checkpoint_dir: Path | None = None,
    resume: bool = False,
    trace_dir: Path | None = None,
    output_path: Path | None = None,
    require_complete_for_output: bool = True,
) -> BatchResult:
    """Run independent cases with optional concurrency, checkpoints, and CSV output."""
    started = time.perf_counter()
    dataset = paths or DatasetPaths.from_repo_root()
    cfg = batch_config or BatchConfig()
    provider_cfg = load_provider_config(repo_root=dataset.repo_root)
    if cfg.model:
        provider_cfg.model = cfg.model
    if cfg.provider_name:
        provider_cfg.provider = cfg.provider_name
    if cfg.deterministic and provider is None and not cfg.allow_paid:
        provider_cfg.provider = "fallback"
        provider_cfg.allow_paid_calls = False
    if cfg.allow_paid:
        provider_cfg.allow_paid_calls = True

    shared_usage = usage_tracker or UsageTracker()
    # Prefer an already-attached SpendGuard (e.g. shared smoke+pilot budget).
    existing_guard = getattr(provider, "spend_guard", None) if provider is not None else None
    spend_guard: SpendGuard | None = existing_guard
    if spend_guard is None and (
        cfg.max_model_calls is not None or cfg.max_estimated_cost_usd is not None
    ):
        model_for_guard = cfg.model or provider_cfg.model
        if cfg.max_estimated_cost_usd is not None and not pricing_known(model_for_guard):
            raise RuntimeError(
                "max_estimated_cost_usd was set but pricing is unknown for "
                f"model={model_for_guard!r}. Refusing to start paid/live batch "
                "rather than claiming an unenforceable dollar cap."
            )
        spend_guard = SpendGuard(
            max_model_calls=cfg.max_model_calls,
            max_estimated_cost_usd=cfg.max_estimated_cost_usd,
            model=model_for_guard,
        )
    elif spend_guard is not None:
        # Keep shared counters; tighten caps if batch requests stricter limits.
        if cfg.max_model_calls is not None:
            spend_guard.max_model_calls = cfg.max_model_calls
        if cfg.max_estimated_cost_usd is not None:
            if not pricing_known(spend_guard.model or cfg.model or provider_cfg.model):
                raise RuntimeError(
                    "max_estimated_cost_usd was set but pricing is unknown for "
                    f"model={spend_guard.model!r}."
                )
            spend_guard.max_estimated_cost_usd = cfg.max_estimated_cost_usd

    if provider is None:
        provider = create_provider(provider_cfg, usage=shared_usage, spend_guard=spend_guard)
    else:
        # Ensure injected providers share the batch usage tracker and spend guard.
        provider.usage = shared_usage
        if spend_guard is not None:
            provider.spend_guard = spend_guard

    # Honest reporting when live was requested but fallback is used.
    mode_change: str | None = None
    requested = (cfg.provider_name or "deterministic/fallback").lower()
    actual = getattr(provider, "name", "unknown")
    if cfg.deterministic is False and actual in {"fallback", "deterministic_fallback", "none"}:
        mode_change = f"Requested live/non-deterministic provider but resolved to {actual}"

    d_hash = dataset_content_hash(dataset)
    fingerprint = config_fingerprint(cfg, provider_cfg)
    if mode_change:
        fingerprint["mode_change"] = mode_change
    if spend_guard is not None:
        fingerprint["spend_guard"] = {
            "max_model_calls": cfg.max_model_calls,
            "max_estimated_cost_usd": cfg.max_estimated_cost_usd,
            "model": spend_guard.model,
        }

    checkpoints: CheckpointStore | None = None
    if checkpoint_dir is not None:
        checkpoints = CheckpointStore(Path(checkpoint_dir), dataset_hash=d_hash, fingerprint=fingerprint)

    get_store = _thread_local_store_factory(dataset)
    results: dict[str, CaseRunResult] = {}
    lock = threading.Lock()

    def _budget_ok() -> bool:
        if spend_guard is None:
            return True
        snap = spend_guard.snapshot()
        if cfg.max_model_calls is not None and int(snap["model_calls_used"] or 0) >= cfg.max_model_calls:
            return False
        if cfg.max_estimated_cost_usd is not None:
            # Compare against actual settled spend; pre-request reserve happens in SpendGuard.
            if float(snap["cost_used_usd"] or 0.0) >= float(cfg.max_estimated_cost_usd):
                return False
        return True

    def run_one(case_id: str) -> CaseRunResult:
        t0 = time.perf_counter()
        if resume and checkpoints is not None:
            cached = checkpoints.load(case_id)
            if cached is not None:
                plan = _plan_from_checkpoint(cached)
                # Do not re-count checkpoint usage toward paid totals.
                return CaseRunResult(
                    case_id=case_id,
                    success=True,
                    record=plan,
                    from_checkpoint=True,
                    usage=dict(cached.get("usage") or {}),
                    elapsed_seconds=time.perf_counter() - t0,
                )

        if cfg.dry_run:
            return CaseRunResult(
                case_id=case_id,
                success=True,
                record=PlanRecord(
                    case_id=case_id,
                    allocations_json=[],
                    unallocated_budget_usd=0,
                    decision_metrics_json=[],
                    creative_recommendations_json=[],
                    comparisons_json=[],
                    evidence_refs_json=[],
                    rationale="dry_run",
                    meta={"dry_run": True},
                ),
                elapsed_seconds=time.perf_counter() - t0,
                fallback_reason="dry_run",
            )

        last_error: str | None = None
        retries = 0
        while retries <= cfg.max_retries:
            if not _budget_ok():
                last_error = "Model call / cost budget exhausted"
                break
            try:
                store = get_store()
                plan = run_case_pipeline(
                    case_id,
                    paths=dataset,
                    evidence=store,
                    provider=provider,
                    prefer_sample=cfg.prefer_sample,
                    use_ai_interpretation=cfg.use_ai_interpretation,
                    use_multimodal=cfg.use_multimodal,
                    trace_dir=trace_dir,
                )
                usage = dict(plan.meta.get("usage") or {})
                # Call/cost budgets are enforced pre-request via provider.spend_guard.
                if mode_change:
                    plan.meta["provider_mode_change"] = mode_change
                if checkpoints is not None:
                    checkpoints.save_success(case_id, plan, usage)
                return CaseRunResult(
                    case_id=case_id,
                    success=True,
                    record=plan,
                    retries=retries,
                    usage=usage,
                    elapsed_seconds=time.perf_counter() - t0,
                    fallback_reason=mode_change,
                )
            except AIProviderError as exc:
                last_error = str(exc)
                retries += 1
                if not getattr(exc, "retryable", False) or retries > cfg.max_retries:
                    break
                time.sleep(cfg.retry_backoff_seconds * retries)
            except Exception as exc:  # noqa: BLE001 — capture per-case failure without aborting batch
                last_error = f"{type(exc).__name__}: {exc}"
                retries += 1
                # Non-provider errors: limited retry only for likely transient IO.
                if "locked" not in last_error.lower() and "timeout" not in last_error.lower():
                    break
                time.sleep(cfg.retry_backoff_seconds * retries)

        if checkpoints is not None:
            checkpoints.save_failure(case_id, last_error or "unknown", retries)
        return CaseRunResult(
            case_id=case_id,
            success=False,
            error=last_error or "unknown error",
            retries=retries,
            elapsed_seconds=time.perf_counter() - t0,
        )

    workers = max(1, min(int(cfg.max_workers), len(case_ids) or 1))
    if workers == 1:
        for cid in case_ids:
            results[cid] = run_one(cid)
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(run_one, cid): cid for cid in case_ids}
            for fut in as_completed(futures):
                cid = futures[fut]
                try:
                    results[cid] = fut.result()
                except Exception as exc:  # noqa: BLE001
                    results[cid] = CaseRunResult(
                        case_id=cid,
                        success=False,
                        error=f"worker_crash: {exc}\n{traceback.format_exc()}",
                    )

    ordered_records: list[PlanRecord] = []
    failures: list[str] = []
    for cid in case_ids:
        result = results.get(cid) or CaseRunResult(case_id=cid, success=False, error="missing result")
        if result.success and result.record is not None:
            ordered_records.append(result.record)
        else:
            failures.append(cid)

    out_path: Path | None = None
    incomplete = bool(failures)
    if output_path is not None:
        if require_complete_for_output and incomplete:
            # Do not write a final submission-shaped file with fabricated successes.
            raise RuntimeError(
                "Refusing to write output CSV: failed cases remain: "
                + ", ".join(failures[:20])
                + ("..." if len(failures) > 20 else "")
            )
        if not incomplete or not require_complete_for_output:
            out_path = write_output_csv_atomic(output_path, [r.as_dict() for r in ordered_records])
            if not incomplete:
                validate_output_csv(out_path, expected_case_ids=list(case_ids))

    # Aggregate usage excluding resumed checkpoints (already counted historically).
    fresh_usage_events = []
    for cid in case_ids:
        r = results[cid]
        if r.from_checkpoint:
            continue
        fresh_usage_events.append(r.usage)

    elapsed = time.perf_counter() - started
    return BatchResult(
        case_ids=list(case_ids),
        results=results,
        ordered_records=ordered_records,
        failures=failures,
        dataset_hash=d_hash,
        config_fingerprint=fingerprint,
        usage_aggregate={
            "shared_tracker": shared_usage.as_dict(),
            "fresh_case_usage": fresh_usage_events,
            "resumed_cases": [cid for cid, r in results.items() if r.from_checkpoint],
            "mode_change": mode_change,
        },
        elapsed_seconds=elapsed,
        output_path=out_path,
        incomplete=incomplete,
    )

"""Reusable solution API for single-case and batch campaign planning."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

from .ai.config import load_provider_config
from .ai.provider import AIProvider, create_provider
from .ai.usage import UsageTracker
from .batch import BatchConfig, BatchResult, resolve_case_ids, run_batch
from .csv_serialize import validate_output_csv, write_output_csv_atomic
from .paths import DatasetPaths
from .pipeline import PlanRecord, run_case_pipeline
from .version import SOLUTION_VERSION


@dataclass
class Solution:
    """High-level API wrapping the Phase 4/5 pipeline for CLI and scripts."""

    paths: DatasetPaths
    usage: UsageTracker
    provider: AIProvider
    provider_mode_note: str | None = None

    @classmethod
    def create(
        cls,
        *,
        repo_root: Path | None = None,
        deterministic: bool = True,
        provider_name: str | None = None,
        model: str | None = None,
        allow_paid: bool = False,
        provider: AIProvider | None = None,
        usage: UsageTracker | None = None,
    ) -> Solution:
        paths = DatasetPaths.from_repo_root(repo_root) if repo_root else DatasetPaths.from_repo_root()
        cfg = load_provider_config(repo_root=paths.repo_root)
        note = None
        if model:
            cfg.model = model
        if provider_name:
            cfg.provider = provider_name
        if allow_paid:
            cfg.allow_paid_calls = True
        if deterministic and provider is None and not allow_paid:
            # Safe default: no paid calls.
            if provider_name and provider_name.lower() not in {"fallback", "none", "mock", "auto", ""}:
                if not cfg.allow_paid_calls or not cfg.credentials_present:
                    note = (
                        f"Requested provider={provider_name!r} but paid/live execution is not authorized "
                        f"(allow_paid={allow_paid}, credentials_present={cfg.credentials_present}); "
                        "using deterministic fallback."
                    )
                    cfg.provider = "fallback"
            else:
                cfg.provider = "fallback"
            cfg.allow_paid_calls = False
        tracker = usage or UsageTracker()
        prov = provider or create_provider(cfg, usage=tracker)
        if provider is not None:
            prov.usage = tracker
        return cls(paths=paths, usage=tracker, provider=prov, provider_mode_note=note)

    def run_case(
        self,
        case_id: str,
        *,
        prefer_sample: bool = True,
        use_ai_interpretation: bool = True,
        use_multimodal: bool = False,
        trace_dir: Path | None = None,
    ) -> PlanRecord:
        record = run_case_pipeline(
            case_id,
            paths=self.paths,
            provider=self.provider,
            prefer_sample=prefer_sample,
            use_ai_interpretation=use_ai_interpretation,
            use_multimodal=use_multimodal,
            trace_dir=trace_dir,
        )
        if self.provider_mode_note:
            record.meta["provider_mode_change"] = self.provider_mode_note
        return record

    def run_cases(
        self,
        case_ids: Sequence[str],
        *,
        prefer_sample: bool = True,
        use_ai_interpretation: bool = True,
        use_multimodal: bool = False,
        deterministic: bool = True,
        ai_routing: str = "off",
        max_workers: int = 2,
        max_retries: int = 2,
        dry_run: bool = False,
        max_model_calls: int | None = None,
        max_estimated_cost_usd: float | None = None,
        allow_paid: bool = False,
        checkpoint_dir: Path | None = None,
        resume: bool = False,
        trace_dir: Path | None = None,
        output_path: Path | None = None,
        require_complete_for_output: bool = True,
    ) -> BatchResult:
        cfg = BatchConfig(
            prefer_sample=prefer_sample,
            use_ai_interpretation=use_ai_interpretation,
            use_multimodal=use_multimodal,
            deterministic=deterministic,
            ai_routing=ai_routing,
            max_workers=max_workers,
            max_retries=max_retries,
            dry_run=dry_run,
            max_model_calls=max_model_calls,
            max_estimated_cost_usd=max_estimated_cost_usd,
            allow_paid=allow_paid,
        )
        result = run_batch(
            case_ids,
            paths=self.paths,
            batch_config=cfg,
            provider=self.provider,
            usage_tracker=self.usage,
            checkpoint_dir=checkpoint_dir,
            resume=resume,
            trace_dir=trace_dir,
            output_path=output_path,
            require_complete_for_output=require_complete_for_output,
        )
        if self.provider_mode_note:
            result.config_fingerprint["provider_mode_change"] = self.provider_mode_note
        return result

    def write_csv(self, records: Sequence[PlanRecord | dict[str, Any]], path: Path | str) -> Path:
        payload = [r.as_dict() if isinstance(r, PlanRecord) else r for r in records]
        out = write_output_csv_atomic(path, payload)
        validate_output_csv(out, expected_case_ids=[p["case_id"] for p in payload])
        return out


def default_case_ids(
    *,
    sample: bool,
    case_id: str | None = None,
    all_cases: bool = False,
    limit: int | None = None,
    paths: DatasetPaths | None = None,
) -> list[str]:
    return resolve_case_ids(
        prefer_sample=sample,
        case_id=case_id,
        all_cases=all_cases,
        limit=limit,
        paths=paths,
    )


__all__ = [
    "Solution",
    "SOLUTION_VERSION",
    "default_case_ids",
]

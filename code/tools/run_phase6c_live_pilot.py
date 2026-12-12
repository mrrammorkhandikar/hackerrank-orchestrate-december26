#!/usr/bin/env python3
"""Authorized Phase 6C live Gemini smoke + 12-case pilot under one SpendGuard.

Requires explicit CLI --i-authorize-live-pilot. Does not overwrite root output.csv
or the preserved deterministic baseline.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CODE_DIR.parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))
if str(CODE_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(CODE_DIR / "tools"))

AUTHORIZED_MODEL = "gemini-3.5-flash-lite"
MAX_CALLS = 80
MAX_COST_USD = 5.0


def _load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#") or "=" not in raw:
            continue
        key, value = raw.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def _redact(obj):
    """Recursively redact credential-like strings for safe JSON dumps.

    Does NOT redact usage counters such as input_tokens / output_tokens.
    """
    credential_keys = {
        "api_key",
        "google_api_key",
        "gemini_api_key",
        "openai_api_key",
        "access_token",
        "refresh_token",
        "password",
        "secret",
        "authorization",
        "bearer",
    }
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            kl = str(k).lower()
            if kl in credential_keys or kl.endswith("_api_key") or kl.endswith("_secret"):
                out[k] = "***REDACTED***"
            else:
                out[k] = _redact(v)
        return out
    if isinstance(obj, list):
        return [_redact(x) for x in obj]
    if isinstance(obj, str):
        # Never echo long opaque secrets.
        if re.search(r"(AIza[0-9A-Za-z_\-]{20,}|sk-[A-Za-z0-9_\-]{20,})", obj):
            return "***REDACTED***"
        return obj
    return obj


def _find_smoke_image():
    from marketing.db import open_readonly
    from marketing.media import resolve_media_files
    from marketing.paths import DatasetPaths

    paths = DatasetPaths.from_repo_root()
    db = open_readonly(paths.sqlite_path("ads.sqlite"))
    try:
        rows = db.execute(
            "SELECT ad_id, media_path FROM ads WHERE media_path IS NOT NULL LIMIT 200"
        ).fetchall()
        for row in rows:
            for f in resolve_media_files(row["media_path"], dataset_dir=paths.dataset_dir):
                if f.is_file() and f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                    return {
                        "ad_id": row["ad_id"],
                        "path": str(f.resolve()),
                        "bytes": f.stat().st_size,
                        "suffix": f.suffix.lower(),
                    }
    finally:
        db.close()
    raise RuntimeError("No image file found for multimodal smoke test")


def _verify_model_available(api_key: str, model: str) -> dict:
    """List/get model via SDK; stop if unavailable. Does not print secrets."""
    from google import genai

    client = genai.Client(api_key=api_key)
    # Prefer get; fall back to paging names.
    try:
        info = client.models.get(model=model)
        name = getattr(info, "name", None) or str(info)
        return {"available": True, "method": "models.get", "name": name}
    except Exception as exc:  # noqa: BLE001
        msg = str(exc)
        # Avoid echoing key material if SDK includes it.
        safe = re.sub(r"(AIza[0-9A-Za-z_\-]{10,}|sk-[A-Za-z0-9_\-]{10,})", "***", msg)
        lower = safe.lower()
        if any(x in lower for x in ("not found", "404", "invalid", "does not exist", "unsupported")):
            return {"available": False, "method": "models.get", "error": safe[:500]}
        # Some accounts restrict get; try generate readiness via list.
        try:
            names = []
            for m in client.models.list():
                n = getattr(m, "name", "") or ""
                names.append(n)
                if model in n or n.endswith(model) or n.endswith(f"models/{model}"):
                    return {"available": True, "method": "models.list", "name": n}
            return {
                "available": False,
                "method": "models.list",
                "error": f"model {model} not in list ({len(names)} models seen); get_error={safe[:300]}",
            }
        except Exception as exc2:  # noqa: BLE001
            safe2 = re.sub(r"(AIza[0-9A-Za-z_\-]{10,}|sk-[A-Za-z0-9_\-]{10,})", "***", str(exc2))
            return {"available": False, "method": "models.get+list", "error": f"{safe[:200]} | {safe2[:200]}"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--i-authorize-live-pilot",
        action="store_true",
        required=True,
        help="Required explicit authorization flag for paid live calls",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=CODE_DIR / "dev_outputs" / "phase6c_pilot" / "live_run",
    )
    parser.add_argument("--skip-pilot", action="store_true", help="Smoke only (debug)")
    args = parser.parse_args()

    _load_dotenv(REPO_ROOT / ".env")

    # Force authorized settings for this process (do not persist ALLOW_PAID=1 to disk).
    os.environ["MARKETING_AI_PROVIDER"] = "gemini"
    os.environ["MARKETING_AI_MODEL"] = AUTHORIZED_MODEL
    os.environ["MARKETING_AI_ALLOW_PAID"] = "1"
    os.environ["MARKETING_AI_MAX_RETRIES"] = "2"

    api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print(json.dumps({"error": "credentials_missing"}))
        return 2

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "traces").mkdir(parents=True, exist_ok=True)

    from marketing.ai.config import load_provider_config
    from marketing.ai.gemini_provider import GeminiProvider
    from marketing.ai.pricing import estimate_cost_usd, pricing_known
    from marketing.ai.provider import AIProviderError, MessageContent
    from marketing.ai.spend_guard import SpendGuard
    from marketing.ai.usage import UsageTracker
    from marketing.creative.image import STRUCTURED_IMAGE_PROMPT
    from marketing.solution import Solution
    from select_pilot_cases import select_pilot_case_ids

    if not pricing_known(AUTHORIZED_MODEL):
        print(json.dumps({"error": "pricing_unknown", "model": AUTHORIZED_MODEL}))
        return 3

    report: dict = {
        "authorized_model": AUTHORIZED_MODEL,
        "max_model_calls": MAX_CALLS,
        "max_estimated_cost_usd": MAX_COST_USD,
        "concurrency": 1,
        "max_retries": 2,
    }

    # --- Model availability (counts as no generate call if get/list only) ---
    avail = _verify_model_available(api_key, AUTHORIZED_MODEL)
    report["model_availability"] = avail
    (out_dir / "model_availability.json").write_text(
        json.dumps(_redact(avail), indent=2), encoding="utf-8"
    )
    if not avail.get("available"):
        print(json.dumps(_redact(report), indent=2))
        print("STOP: model unavailable")
        return 4

    cfg = load_provider_config(repo_root=REPO_ROOT)
    cfg.provider = "gemini"
    cfg.model = AUTHORIZED_MODEL
    cfg.allow_paid_calls = True
    cfg.max_retries = 2
    # Disable response cache for smoke so we force a genuine live call.
    cfg.enable_cache = False

    usage = UsageTracker()
    guard = SpendGuard(
        max_model_calls=MAX_CALLS,
        max_estimated_cost_usd=MAX_COST_USD,
        model=AUTHORIZED_MODEL,
    )
    provider = GeminiProvider(cfg, usage=usage, spend_guard=guard)

    # --- Multimodal smoke ---
    smoke_img = _find_smoke_image()
    report["smoke_image"] = {
        "ad_id": smoke_img["ad_id"],
        "bytes": smoke_img["bytes"],
        "suffix": smoke_img["suffix"],
        "path_basename": Path(smoke_img["path"]).name,
    }
    image_bytes = Path(smoke_img["path"]).read_bytes()
    if len(image_bytes) < 32:
        print(json.dumps({"error": "smoke_image_too_small"}))
        return 5

    smoke_prompt = (
        STRUCTURED_IMAGE_PROMPT
        + "\nThis is a Phase 6C live smoke test. Respond with JSON only."
    )
    t0 = time.perf_counter()
    try:
        smoke_resp = provider.generate_text(
            smoke_prompt,
            system="You inspect advertising creative images. Return JSON only.",
            contents=[
                MessageContent(type="image_path", path=smoke_img["path"], mime_type=_mime(smoke_img["suffix"])),
                MessageContent(type="text", text=smoke_prompt),
            ],
            prompt_version="phase6c-smoke-v1",
        )
    except AIProviderError as exc:
        report["smoke"] = {
            "success": False,
            "error": str(exc)[:500],
            "spend_guard": guard.snapshot(),
        }
        (out_dir / "smoke_report.json").write_text(json.dumps(_redact(report), indent=2), encoding="utf-8")
        print(json.dumps(_redact(report), indent=2))
        print("STOP: smoke failed")
        return 6

    smoke_elapsed = time.perf_counter() - t0
    # Confirm provider path supplied bytes (GeminiProvider reads path into Part.from_bytes).
    structured = smoke_resp.json_data if isinstance(smoke_resp.json_data, dict) else None
    smoke = {
        "success": True,
        "mode": smoke_resp.mode,
        "provider": smoke_resp.provider,
        "model": smoke_resp.model,
        "cached": smoke_resp.cached,
        "image_bytes_read_locally": len(image_bytes),
        "image_bytes_provided_to_model": True,  # GeminiProvider uses Part.from_bytes
        "structured_json_ok": structured is not None,
        "structured_keys": sorted(structured.keys()) if structured else [],
        "usage": {
            "input_tokens": smoke_resp.usage.input_tokens,
            "output_tokens": smoke_resp.usage.output_tokens,
            "total_tokens": smoke_resp.usage.total_tokens,
            "estimated_cost_usd": smoke_resp.usage.estimated_cost_usd,
            "source": smoke_resp.usage.source,
        },
        "elapsed_seconds": smoke_elapsed,
        "spend_guard_after_smoke": guard.snapshot(),
        "text_preview_len": len(smoke_resp.text or ""),
    }
    if smoke_resp.mode != "live" or smoke_resp.provider != "gemini":
        report["smoke"] = {**smoke, "success": False, "error": "not_live_gemini"}
        (out_dir / "smoke_report.json").write_text(json.dumps(_redact(report), indent=2), encoding="utf-8")
        print(json.dumps(_redact(report), indent=2))
        print("STOP: smoke was not live Gemini")
        return 7
    if structured is None:
        report["smoke"] = {**smoke, "success": False, "error": "structured_json_missing"}
        (out_dir / "smoke_report.json").write_text(json.dumps(_redact(report), indent=2), encoding="utf-8")
        print(json.dumps(_redact(report), indent=2))
        print("STOP: structured JSON missing")
        return 8
    if not smoke_resp.usage.input_tokens:
        report["smoke"] = {**smoke, "success": False, "error": "token_usage_missing"}
        (out_dir / "smoke_report.json").write_text(json.dumps(_redact(report), indent=2), encoding="utf-8")
        print(json.dumps(_redact(report), indent=2))
        print("STOP: provider token usage missing")
        return 9
    if smoke_resp.usage.estimated_cost_usd is None:
        # Attempt catalog estimate
        est = estimate_cost_usd(
            AUTHORIZED_MODEL, smoke_resp.usage.input_tokens, smoke_resp.usage.output_tokens
        )
        if est is None:
            report["smoke"] = {**smoke, "success": False, "error": "cost_tracking_failed"}
            (out_dir / "smoke_report.json").write_text(json.dumps(_redact(report), indent=2), encoding="utf-8")
            print(json.dumps(_redact(report), indent=2))
            print("STOP: cost tracking failed")
            return 10
        smoke["usage"]["estimated_cost_usd"] = est

    report["smoke"] = smoke
    (out_dir / "smoke_report.json").write_text(
        json.dumps(_redact({"smoke": smoke, "image": report["smoke_image"]}), indent=2),
        encoding="utf-8",
    )
    # Persist structured observations (no secrets)
    (out_dir / "smoke_structured.json").write_text(
        json.dumps(structured, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    if args.skip_pilot:
        report["pilot"] = {"skipped": True}
        (out_dir / "live_pilot_orchestration.json").write_text(
            json.dumps(_redact(report), indent=2), encoding="utf-8"
        )
        print(json.dumps(_redact(report), indent=2))
        return 0

    # --- 12-case pilot sharing same SpendGuard ---
    case_ids = select_pilot_case_ids(target=12)
    # Re-enable cache for pilot asset reuse across cases (still under same guard).
    cfg.enable_cache = True
    provider.cache.enabled = True

    solution = Solution.create(
        repo_root=REPO_ROOT,
        deterministic=False,
        provider_name="gemini",
        model=AUTHORIZED_MODEL,
        allow_paid=True,
        provider=provider,
        usage=usage,
    )
    # Ensure guard still attached after Solution.create
    solution.provider.spend_guard = guard

    remaining = guard.snapshot()
    report["budget_before_pilot"] = remaining

    t1 = time.perf_counter()
    try:
        batch = solution.run_cases(
            case_ids,
            prefer_sample=False,
            use_ai_interpretation=True,
            use_multimodal=True,
            deterministic=False,
            max_workers=1,
            max_retries=2,
            max_model_calls=MAX_CALLS,  # absolute cap; guard already has smoke usage
            max_estimated_cost_usd=MAX_COST_USD,
            allow_paid=True,
            trace_dir=out_dir / "traces",
            output_path=out_dir / "output_pilot.csv",
            require_complete_for_output=False,  # keep partial on stop; do not invent rows
        )
    except Exception as exc:  # noqa: BLE001
        report["pilot"] = {
            "success": False,
            "error": str(exc)[:800],
            "spend_guard": guard.snapshot(),
        }
        (out_dir / "live_pilot_orchestration.json").write_text(
            json.dumps(_redact(report), indent=2), encoding="utf-8"
        )
        print(json.dumps(_redact(report), indent=2))
        print("STOP: pilot raised")
        return 11

    pilot_elapsed = time.perf_counter() - t1
    # Trace redaction check
    redaction_issues = []
    for tr in sorted((out_dir / "traces").glob("*.json")):
        text = tr.read_text(encoding="utf-8", errors="replace")
        if re.search(r"AIza[0-9A-Za-z_\-]{20,}", text) or re.search(r"sk-[A-Za-z0-9_\-]{20,}", text):
            redaction_issues.append(tr.name)
        if "GOOGLE_API_KEY=" in text and re.search(r"GOOGLE_API_KEY=\S+", text):
            redaction_issues.append(tr.name)

    failure_details = []
    for cid, res in (batch.results or {}).items():
        if res is None or res.success:
            continue
        err = str(res.error or "unknown")
        err = re.sub(r"(AIza[0-9A-Za-z_\-]{10,}|sk-[A-Za-z0-9_\-]{10,})", "***", err)[:800]
        failure_details.append(
            {
                "case_id": cid,
                "error": err,
                "retries": res.retries,
                "elapsed_seconds": res.elapsed_seconds,
            }
        )
    (out_dir / "pilot_failures.json").write_text(
        json.dumps(failure_details, indent=2), encoding="utf-8"
    )

    usage_summary = usage.as_dict()
    report["pilot"] = {
        "success": len(batch.failures) == 0,
        "case_ids": case_ids,
        "success_count": len(batch.ordered_records),
        "failures": batch.failures,
        "failure_details": failure_details,
        "elapsed_seconds": pilot_elapsed,
        "output_path": str(batch.output_path) if batch.output_path else None,
        "spend_guard_final": guard.snapshot(),
        "usage_tracker": {
            "model_calls": usage.model_call_count,
            "input_tokens": usage.input_tokens,
            "output_tokens": usage.output_tokens,
            "estimated_cost_usd": usage.estimated_cost_usd(),
            "event_count": len(usage.events),
        },
        "trace_redaction_issues": redaction_issues,
        "provider_mode_note": solution.provider_mode_note,
        "config_fingerprint": batch.config_fingerprint,
    }
    report["shared_budget_ok"] = (
        int(guard.snapshot()["model_calls_used"] or 0) <= MAX_CALLS
        and float(guard.snapshot()["cost_used_usd"] or 0.0) <= MAX_COST_USD + 1e-9
    )

    (out_dir / "summary_pilot.json").write_text(
        json.dumps(
            _redact(
                {
                    "failures": batch.failures,
                    "success_count": len(batch.ordered_records),
                    "usage": usage_summary,
                    "spend_guard": guard.snapshot(),
                    "elapsed_seconds": pilot_elapsed + smoke_elapsed,
                }
            ),
            indent=2,
        ),
        encoding="utf-8",
    )
    (out_dir / "live_pilot_orchestration.json").write_text(
        json.dumps(_redact(report), indent=2), encoding="utf-8"
    )
    print(json.dumps(_redact(report), indent=2))

    if redaction_issues:
        print("STOP: credential-like material found in traces")
        return 12
    if batch.failures:
        print("STOP: pilot incomplete failures=", batch.failures)
        return 13
    if solution.provider_mode_note:
        print("STOP: provider fell back unexpectedly:", solution.provider_mode_note)
        return 14
    return 0


def _mime(suffix: str) -> str:
    return {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".gif": "image/gif",
    }.get(suffix, "image/jpeg")


if __name__ == "__main__":
    raise SystemExit(main())

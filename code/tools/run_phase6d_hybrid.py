#!/usr/bin/env python3
"""Authorized Phase 6D targeted hybrid 500-case run under SpendGuard.

Requires --i-authorize-phase6d-live. Writes only under code/dev_outputs/phase6d_hybrid_candidate/.
Does not overwrite root output.csv or the preserved deterministic baseline.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CODE_DIR.parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

AUTHORIZED_MODEL = "gemini-3.5-flash-lite"
AUTHORIZED_PROVIDER = "gemini"
MAX_CALLS = 3000
MAX_COST_USD = 10.0
# Free-tier Gemini RPM is ~15; keep concurrency 1 and pace calls.
MAX_CONCURRENCY = 1
MAX_RETRIES = 2
MIN_LIVE_INTERVAL_SECONDS = 4.5
CANDIDATE_DIR = CODE_DIR / "dev_outputs" / "phase6d_hybrid_candidate"
BASELINE_DIR = CODE_DIR / "dev_outputs" / "phase6c_baseline_deterministic"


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
        if re.search(r"(AIza[0-9A-Za-z_\-]{20,}|sk-[A-Za-z0-9_\-]{20,})", obj):
            return "***REDACTED***"
        return obj
    return obj


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def estimate_routing() -> dict:
    from marketing.paths import DatasetPaths
    from marketing.requests_loader import load_scored_requests
    from marketing.routing import classify_request_route
    from marketing.evidence import EvidenceStore

    paths = DatasetPaths.from_repo_root()
    requests = load_scored_requests(paths)
    counts = Counter()
    reason_counts = Counter()
    multimodal = 0
    with EvidenceStore.open(paths) as store:
        for req in requests:
            ads = store.get_ads_by_campaign(req.campaign_id, ad_source="client")
            peers = store.get_peer_ads(req.campaign_id)
            decision = classify_request_route(
                req.question,
                campaign_ads=ads,
                has_peer_ads=bool(peers),
            )
            counts[decision.mode] += 1
            for r in decision.reasons:
                reason_counts[r] += 1
            if decision.use_multimodal:
                multimodal += 1
    ai = int(counts.get("ai", 0))
    det = int(counts.get("deterministic", 0))
    # Pilot-grounded mid estimate ~3.1 successful calls / AI case; retries inflate slots.
    est_success_calls = ai * 3.1
    est_slots = ai * 3.5
    est_cost = ai * 0.0041
    return {
        "ai_routed": ai,
        "deterministic": det,
        "multimodal_capable": multimodal,
        "reason_counts": dict(reason_counts),
        "estimated_successful_calls": round(est_success_calls, 1),
        "estimated_spend_guard_slots": round(est_slots, 1),
        "estimated_cost_usd": round(est_cost, 4),
        "fits_authorized_limits": est_slots < MAX_CALLS and est_cost < MAX_COST_USD,
    }


def verify_baseline() -> dict:
    root = REPO_ROOT / "output.csv"
    base = BASELINE_DIR / "output.csv"
    if not base.is_file():
        raise SystemExit(f"Missing preserved baseline: {base}")
    root_hash = sha256_file(root)
    base_hash = sha256_file(base)
    traces = list((BASELINE_DIR / "traces" / "scored").glob("*.json"))
    return {
        "root_sha256": root_hash,
        "baseline_sha256": base_hash,
        "match": root_hash == base_hash,
        "baseline_traces": len(traces),
        "baseline_dir": str(BASELINE_DIR),
    }


def run_smoke(provider) -> dict:
    from marketing.db import open_readonly
    from marketing.media import resolve_media_files
    from marketing.paths import DatasetPaths

    paths = DatasetPaths.from_repo_root()
    db = open_readonly(paths.sqlite_path("ads.sqlite"))
    try:
        rows = db.execute(
            "SELECT ad_id, media_path FROM ads WHERE media_path IS NOT NULL LIMIT 200"
        ).fetchall()
        image = None
        for row in rows:
            for f in resolve_media_files(row["media_path"], dataset_dir=paths.dataset_dir):
                if f.is_file() and f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                    image = {
                        "ad_id": row["ad_id"],
                        "path": str(f.resolve()),
                        "bytes": f.stat().st_size,
                    }
                    break
            if image:
                break
    finally:
        db.close()
    if not image:
        raise RuntimeError("No image for smoke test")
    resp = provider.analyze_image(
        image["path"],
        "Describe only visible objects, text, and layout. JSON with keys observations, uncertain_interpretations.",
        prompt_version="phase6d-smoke-v1",
    )
    return {
        "image": image,
        "mode": resp.mode,
        "provider": resp.provider,
        "model": resp.model,
        "usage": {
            "input_tokens": resp.usage.input_tokens,
            "output_tokens": resp.usage.output_tokens,
            "estimated_cost_usd": resp.usage.estimated_cost_usd,
            "source": resp.usage.source,
        },
        "has_json": resp.json_data is not None,
        "text_preview": (resp.text or "")[:240],
    }


def compare_to_baseline(candidate_csv: Path, baseline_csv: Path) -> dict:
    def load(path: Path) -> dict[str, dict]:
        rows = {}
        with path.open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                rows[row["case_id"]] = row
        return rows

    cand = load(candidate_csv)
    base = load(baseline_csv)
    changed = Counter()
    for cid, brow in base.items():
        crow = cand.get(cid)
        if crow is None:
            changed["missing_in_candidate"] += 1
            continue
        if crow.get("allocations_json") != brow.get("allocations_json"):
            changed["allocations"] += 1
        if crow.get("unallocated_budget_usd") != brow.get("unallocated_budget_usd"):
            changed["unallocated"] += 1
        if crow.get("decision_metrics_json") != brow.get("decision_metrics_json"):
            changed["decision_metrics"] += 1
        if crow.get("rationale") != brow.get("rationale"):
            changed["rationale"] += 1
        if crow.get("creative_recommendations_json") != brow.get("creative_recommendations_json"):
            changed["creative"] += 1
        if crow.get("comparisons_json") != brow.get("comparisons_json"):
            changed["comparisons"] += 1
    return {"counts": dict(changed), "baseline_rows": len(base), "candidate_rows": len(cand)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--i-authorize-phase6d-live", action="store_true", required=True)
    parser.add_argument("--skip-smoke", action="store_true")
    parser.add_argument("--skip-sample", action="store_true")
    parser.add_argument("--estimate-only", action="store_true")
    parser.add_argument("--resume", action="store_true", default=True)
    parser.add_argument("--no-resume", action="store_true")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument(
        "--run-name",
        type=str,
        default="live_run_v2",
        help="Candidate subdirectory under phase6d_hybrid_candidate (default live_run_v2)",
    )
    args = parser.parse_args()

    _load_dotenv(REPO_ROOT / ".env")
    # Process-local paid authorization (do not persist to .env).
    os.environ["MARKETING_AI_ALLOW_PAID"] = "1"
    os.environ["MARKETING_AI_PROVIDER"] = AUTHORIZED_PROVIDER
    os.environ["MARKETING_AI_MODEL"] = AUTHORIZED_MODEL
    os.environ["MARKETING_AI_MAX_RETRIES"] = str(MAX_RETRIES)
    os.environ["MARKETING_AI_RETRY_BACKOFF_SECONDS"] = "8"

    CANDIDATE_DIR.mkdir(parents=True, exist_ok=True)
    run_dir = CANDIDATE_DIR / str(args.run_name)
    run_dir.mkdir(parents=True, exist_ok=True)

    baseline_info = verify_baseline()
    if not baseline_info["match"]:
        raise SystemExit("Root output.csv does not match preserved baseline; refusing hybrid run.")

    routing_est = estimate_routing()
    (run_dir / "routing_estimate.json").write_text(
        json.dumps(routing_est, indent=2), encoding="utf-8"
    )
    print(json.dumps({"baseline": baseline_info, "routing_estimate": routing_est}, indent=2))
    if args.estimate_only:
        return 0
    if not routing_est["fits_authorized_limits"]:
        raise SystemExit("Projected routing does not fit authorized limits")

    from marketing.ai.config import load_provider_config
    from marketing.ai.pricing import pricing_known, PRICING_CATALOG
    from marketing.ai.provider import create_provider
    from marketing.ai.spend_guard import SpendGuard
    from marketing.ai.usage import UsageTracker
    from marketing.batch import BatchConfig, run_batch
    from marketing.paths import DatasetPaths
    from marketing.requests_loader import load_sample_requests, load_scored_requests
    from marketing.solution import Solution
    from marketing.version import SOLUTION_VERSION

    # Model availability check
    cfg = load_provider_config(repo_root=REPO_ROOT)
    cfg.provider = AUTHORIZED_PROVIDER
    cfg.model = AUTHORIZED_MODEL
    cfg.allow_paid_calls = True
    if not cfg.credentials_present:
        raise SystemExit("Credentials missing")
    if not pricing_known(AUTHORIZED_MODEL):
        raise SystemExit(f"Pricing unknown for {AUTHORIZED_MODEL}")

    try:
        from google import genai

        client = genai.Client(api_key=cfg.api_key)
        model_meta = client.models.get(model=AUTHORIZED_MODEL)
        model_ok = True
        model_name = getattr(model_meta, "name", AUTHORIZED_MODEL)
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(f"Model readiness failed for {AUTHORIZED_MODEL}: {exc}") from exc

    usage = UsageTracker()
    spend_path = run_dir / "checkpoints" / "spend_guard.json"
    guard = SpendGuard.load_or_create(
        persist_path=spend_path,
        max_model_calls=MAX_CALLS,
        max_estimated_cost_usd=MAX_COST_USD,
        model=AUTHORIZED_MODEL,
    )
    guard.min_interval_seconds = MIN_LIVE_INTERVAL_SECONDS
    provider = create_provider(cfg, usage=usage, spend_guard=guard)

    orchestration: dict = {
        "started_at": datetime.now(timezone.utc).isoformat(),
        "authorized_model": AUTHORIZED_MODEL,
        "authorized_provider": AUTHORIZED_PROVIDER,
        "max_calls": MAX_CALLS,
        "max_cost_usd": MAX_COST_USD,
        "solution_version": SOLUTION_VERSION,
        "baseline": baseline_info,
        "routing_estimate": routing_est,
        "pricing": PRICING_CATALOG.get(AUTHORIZED_MODEL),
        "model_ready": {"ok": model_ok, "name": model_name},
    }

    if not args.skip_smoke:
        print("Running smoke test (counts toward budget)...")
        smoke = run_smoke(provider)
        orchestration["smoke"] = _redact(smoke)
        (run_dir / "smoke.json").write_text(json.dumps(_redact(smoke), indent=2), encoding="utf-8")
        print(json.dumps({"smoke_ok": smoke["mode"] == "live", "usage": smoke["usage"]}, indent=2))
        if smoke["mode"] != "live":
            raise SystemExit("Smoke did not return live mode")

    paths = DatasetPaths.from_repo_root()
    if not args.skip_sample:
        print("Running 37 sample regression (deterministic)...")
        sample_out = CANDIDATE_DIR / "sample_regression" / "sample_output_pred.csv"
        sample_out.parent.mkdir(parents=True, exist_ok=True)
        sol = Solution.create(deterministic=True)
        sample_ids = [r.case_id for r in load_sample_requests(paths)]
        sample_result = sol.run_cases(
            sample_ids,
            prefer_sample=True,
            deterministic=True,
            ai_routing="off",
            max_workers=2,
            output_path=sample_out,
            trace_dir=sample_out.parent / "traces",
            checkpoint_dir=sample_out.parent / "checkpoints",
            resume=True,
        )
        from marketing.replay import _alloc_set, load_sample_outputs

        gold_rows = load_sample_outputs(paths)
        pred_rows = list(csv.DictReader(sample_out.open(encoding="utf-8")))
        matches = 0
        for row in pred_rows:
            g = gold_rows.get(row["case_id"])
            if not g:
                continue
            pred_alloc = json.loads(row["allocations_json"])
            gold_alloc = json.loads(g["allocations_json"])
            if _alloc_set(pred_alloc) == _alloc_set(gold_alloc) and str(
                row.get("unallocated_budget_usd")
            ) == str(g.get("unallocated_budget_usd")):
                matches += 1
        orchestration["sample_regression"] = {
            "success": len(sample_result.failures) == 0,
            "semantic_allocation_matches": matches,
            "total": len(pred_rows),
        }
        print(json.dumps(orchestration["sample_regression"], indent=2))
        if matches != 37:
            raise SystemExit(f"Sample regression failed: {matches}/37")

    resume = bool(args.resume) and not bool(args.no_resume)
    case_ids = [r.case_id for r in load_scored_requests(paths)]
    if args.limit:
        case_ids = case_ids[: args.limit]

    print(f"Starting hybrid scored run: {len(case_ids)} cases, resume={resume}")
    t0 = time.perf_counter()
    batch_cfg = BatchConfig(
        prefer_sample=False,
        use_ai_interpretation=True,
        use_multimodal=True,
        deterministic=False,
        provider_name=AUTHORIZED_PROVIDER,
        model=AUTHORIZED_MODEL,
        max_workers=MAX_CONCURRENCY,
        max_retries=MAX_RETRIES,
        max_model_calls=MAX_CALLS,
        max_estimated_cost_usd=MAX_COST_USD,
        allow_paid=True,
        ai_routing="targeted",
    )
    result = run_batch(
        case_ids,
        paths=paths,
        batch_config=batch_cfg,
        provider=provider,
        usage_tracker=usage,
        checkpoint_dir=run_dir / "checkpoints",
        resume=resume,
        trace_dir=run_dir / "traces",
        output_path=run_dir / "output_candidate.csv",
        require_complete_for_output=True,
    )
    elapsed = time.perf_counter() - t0
    orchestration["batch"] = {
        "elapsed_seconds": elapsed,
        "success_count": len(result.ordered_records),
        "failures": result.failures,
        "dataset_hash": result.dataset_hash,
        "config_fingerprint": result.config_fingerprint,
        "usage_aggregate": _redact(result.usage_aggregate),
        "spend_guard": guard.snapshot(),
    }
    compare = compare_to_baseline(run_dir / "output_candidate.csv", BASELINE_DIR / "output.csv")
    orchestration["baseline_compare"] = compare
    orchestration["finished_at"] = datetime.now(timezone.utc).isoformat()
    orchestration["candidate_sha256"] = sha256_file(run_dir / "output_candidate.csv")
    orchestration["root_unchanged"] = sha256_file(REPO_ROOT / "output.csv") == baseline_info["root_sha256"]
    (run_dir / "orchestration.json").write_text(
        json.dumps(_redact(orchestration), indent=2, default=str), encoding="utf-8"
    )
    (run_dir / "batch_summary.json").write_text(
        json.dumps(_redact(orchestration["batch"]), indent=2, default=str), encoding="utf-8"
    )
    print(json.dumps(_redact({
        "success_count": len(result.ordered_records),
        "failures": result.failures,
        "elapsed_seconds": elapsed,
        "usage": result.usage_aggregate.get("shared_tracker"),
        "routing_counts": result.usage_aggregate.get("routing_counts"),
        "baseline_compare": compare,
        "root_unchanged": orchestration["root_unchanged"],
        "spend_guard": guard.snapshot(),
    }), indent=2, default=str))
    return 0 if not result.failures else 2


if __name__ == "__main__":
    raise SystemExit(main())

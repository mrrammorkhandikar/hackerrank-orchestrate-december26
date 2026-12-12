#!/usr/bin/env python3
"""Detailed quality audit of >=30 diverse hybrid cases with media inspection notes."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from marketing.evidence import EvidenceStore
from marketing.paths import DatasetPaths
from marketing.routing import classify_request_route
from marketing.requests_loader import load_scored_requests
from marketing.media import resolve_media_files


def main() -> int:
    run = CODE_DIR / "dev_outputs" / "phase6d_hybrid_candidate" / "live_run_v2"
    baseline = CODE_DIR / "dev_outputs" / "phase6c_baseline_deterministic" / "output.csv"
    cand_rows = {r["case_id"]: r for r in csv.DictReader((run / "output_candidate.csv").open(encoding="utf-8"))}
    base_rows = {r["case_id"]: r for r in csv.DictReader(baseline.open(encoding="utf-8"))}
    paths = DatasetPaths.from_repo_root()
    requests = {r.case_id: r for r in load_scored_requests(paths)}

    # Diverse sample: AI image/video/peer/experiment + deterministic financial + changed creative
    selected: list[str] = []
    buckets = {
        "image": [],
        "video": [],
        "peer": [],
        "experiment": [],
        "language": [],
        "deterministic": [],
        "creative_changed": [],
    }
    for cid, req in requests.items():
        tr_path = run / "traces" / f"{cid}.json"
        if not tr_path.is_file():
            continue
        tr = json.loads(tr_path.read_text(encoding="utf-8"))
        route = tr.get("routing") or {}
        reasons = set(route.get("reasons") or [])
        if "image_specific" in reasons:
            buckets["image"].append(cid)
        if "video_opening_or_playback" in reasons:
            buckets["video"].append(cid)
        if "peer_creative" in reasons:
            buckets["peer"].append(cid)
        if "experiment_design" in reasons:
            buckets["experiment"].append(cid)
        if "language_creative" in reasons:
            buckets["language"].append(cid)
        if route.get("mode") == "deterministic":
            buckets["deterministic"].append(cid)
        if cand_rows[cid].get("creative_recommendations_json") != base_rows[cid].get(
            "creative_recommendations_json"
        ):
            buckets["creative_changed"].append(cid)

    for key, ids in buckets.items():
        for cid in ids[:5]:
            if cid not in selected:
                selected.append(cid)
        if len(selected) >= 30:
            break
    # Ensure at least 30
    for cid in requests:
        if len(selected) >= 30:
            break
        if cid not in selected:
            selected.append(cid)

    audits = []
    with EvidenceStore.open(paths) as store:
        for cid in selected[:32]:
            req = requests[cid]
            tr = json.loads((run / "traces" / f"{cid}.json").read_text(encoding="utf-8"))
            ads = store.get_ads_by_campaign(req.campaign_id, ad_source="client")
            media_notes = []
            for ad in ads[:4]:
                files = resolve_media_files(ad.get("media_path"), dataset_dir=paths.dataset_dir)
                for f in files[:2]:
                    media_notes.append(
                        {
                            "ad_id": ad.get("ad_id"),
                            "path": str(f.relative_to(paths.repo_root)) if f.is_file() else str(f),
                            "exists": f.is_file(),
                            "bytes": f.stat().st_size if f.is_file() else 0,
                            "suffix": f.suffix.lower() if f.is_file() else None,
                        }
                    )
            creative = json.loads(cand_rows[cid]["creative_recommendations_json"])
            comparisons = json.loads(cand_rows[cid]["comparisons_json"])
            audits.append(
                {
                    "case_id": cid,
                    "routing": tr.get("routing"),
                    "live_ai_effective": (tr.get("routing") or {}).get("live_ai_effective"),
                    "provider_mode": tr.get("mode"),
                    "allocations_unchanged": cand_rows[cid]["allocations_json"]
                    == base_rows[cid]["allocations_json"],
                    "metrics_unchanged": cand_rows[cid]["decision_metrics_json"]
                    == base_rows[cid]["decision_metrics_json"],
                    "rationale_changed": cand_rows[cid]["rationale"] != base_rows[cid]["rationale"],
                    "creative_changed": cand_rows[cid]["creative_recommendations_json"]
                    != base_rows[cid]["creative_recommendations_json"],
                    "comparisons_changed": cand_rows[cid]["comparisons_json"]
                    != base_rows[cid]["comparisons_json"],
                    "creative_count": len(creative),
                    "comparison_count": len(comparisons),
                    "fallback_decisions": tr.get("fallback_decisions"),
                    "media_inspected": media_notes,
                    "model_calls": tr.get("model_calls"),
                    "usage_source": tr.get("usage_source"),
                    "question_excerpt": (req.question or "")[:220],
                }
            )

    out = {
        "audited_cases": len(audits),
        "allocations_locked": all(a["allocations_unchanged"] for a in audits),
        "metrics_locked": all(a["metrics_unchanged"] for a in audits),
        "audits": audits,
    }
    dest = run / "quality_audit_30plus.json"
    dest.write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("audited_cases", "allocations_locked", "metrics_locked")}, indent=2))
    print(f"wrote {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

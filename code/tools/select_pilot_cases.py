#!/usr/bin/env python3
"""Reproducible scored pilot case selection (Phase 6C default: 12 requests)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from marketing.paths import DatasetPaths
from marketing.requests_loader import load_scored_requests


SALT = "phase6c-pilot-v1"


def _stable_rank(case_id: str, salt: str = SALT) -> str:
    return hashlib.sha256(f"{salt}:{case_id}".encode("utf-8")).hexdigest()


def select_pilot_case_ids(*, target: int = 12, paths: DatasetPaths | None = None) -> list[str]:
    dataset = paths or DatasetPaths.from_repo_root()
    requests = load_scored_requests(dataset)

    selected: list = []
    seen: set[str] = set()

    def take(pred, n: int) -> None:
        nonlocal selected
        pool = [r for r in requests if pred(r) and r.case_id not in seen]
        pool.sort(key=lambda r: _stable_rank(r.case_id))
        for r in pool[:n]:
            selected.append(r)
            seen.add(r.case_id)

    # Diversity buckets required by Phase 6C.
    take(lambda r: bool(re.search(r"\b(image|carousel|creative|headline|product card)\b", r.question or "", re.I)), 2)
    take(lambda r: bool(re.search(r"opening|first (frame|shot)|timestamp 0", r.question or "", re.I)), 1)
    take(lambda r: bool(re.search(r"playback|between|window|segment|ms\b|:\d{2}", r.question or "", re.I)), 1)
    take(lambda r: bool(re.search(r"peer|competitor|benchmark", r.question or "", re.I)), 1)
    take(lambda r: bool(re.search(r"language|spanish|french|german|locale|translation", r.question or "", re.I)), 1)
    take(lambda r: bool(re.search(r"A/B|ab test|completed (test|comparison)|compare arms", r.question or "", re.I)), 1)
    take(lambda r: bool(re.search(r"per arm|setup fee|deadline|fits|proposed test|experiment", r.question or "", re.I)), 1)
    take(lambda r: bool(re.search(r"fixed|book|package|net value|contribution|shared cap|capacity", r.question or "", re.I)) or r.objective == "net_value", 2)

    # Objective coverage fill
    for obj in ("cost_per_outcome", "max_confirmed_outcomes", "net_value"):
        take(lambda r, o=obj: r.objective == o, 1)

    for r in sorted(requests, key=lambda x: _stable_rank(x.case_id)):
        if len(selected) >= target:
            break
        if r.case_id not in seen:
            selected.append(r)
            seen.add(r.case_id)

    order = {r.case_id: i for i, r in enumerate(requests)}
    chosen = sorted(selected[:target], key=lambda r: order[r.case_id])
    return [r.case_id for r in chosen]


def classify_case(question: str, objective: str) -> list[str]:
    tags: list[str] = [f"objective:{objective}"]
    q = question or ""
    checks = [
        ("image_creative", r"\b(image|carousel|creative|headline|product card)\b"),
        ("video_opening", r"opening|first (frame|shot)|timestamp 0"),
        ("video_window", r"playback|between|window|segment"),
        ("peer", r"peer|competitor|benchmark"),
        ("language", r"language|spanish|french|german|locale|translation"),
        ("ab_completed", r"A/B|ab test|completed (test|comparison)"),
        ("experiment_pricing", r"per arm|setup fee|deadline|fits|proposed test|experiment"),
        ("fixed_or_net", r"fixed|book|package|net value|contribution|shared cap|capacity"),
    ]
    for tag, pat in checks:
        if re.search(pat, q, re.I) or (tag == "fixed_or_net" and objective == "net_value"):
            tags.append(tag)
    return tags


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=12)
    parser.add_argument("--json-out", type=Path, default=None)
    args = parser.parse_args()
    dataset = DatasetPaths.from_repo_root()
    requests = {r.case_id: r for r in load_scored_requests(dataset)}
    ids = select_pilot_case_ids(target=args.target, paths=dataset)
    cases = []
    for cid in ids:
        req = requests[cid]
        cases.append(
            {
                "case_id": cid,
                "campaign_id": req.campaign_id,
                "objective": req.objective,
                "tags": classify_case(req.question or "", req.objective),
                "question_preview": (req.question or "")[:180],
            }
        )
    payload = {
        "method": f"stable_sha256_{SALT} with Phase 6C diversity buckets",
        "count": len(ids),
        "case_ids": ids,
        "cases": cases,
    }
    print(json.dumps(payload, indent=2))
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

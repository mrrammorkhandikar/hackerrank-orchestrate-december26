#!/usr/bin/env python3
"""Reproducible scored pilot case selection (~20 requests)."""

from __future__ import annotations

import argparse
import csv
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


def _stable_rank(case_id: str, salt: str = "phase5-pilot-v1") -> str:
    return hashlib.sha256(f"{salt}:{case_id}".encode("utf-8")).hexdigest()


def select_pilot_case_ids(*, target: int = 20, paths: DatasetPaths | None = None) -> list[str]:
    dataset = paths or DatasetPaths.from_repo_root()
    requests = load_scored_requests(dataset)
    by_obj: dict[str, list] = {"cost_per_outcome": [], "max_confirmed_outcomes": [], "net_value": []}
    for req in requests:
        by_obj.setdefault(req.objective, []).append(req)

    selected: list = []
    seen: set[str] = set()

    def take(pred, n: int) -> None:
        nonlocal selected
        pool = [r for r in requests if pred(r) and r.case_id not in seen]
        pool.sort(key=lambda r: _stable_rank(r.case_id))
        for r in pool[:n]:
            selected.append(r)
            seen.add(r.case_id)

    # Cover all three objective types
    for obj, n in (("cost_per_outcome", 5), ("max_confirmed_outcomes", 4), ("net_value", 4)):
        take(lambda r, o=obj: r.objective == o, n)

    # Both secondary operators
    take(lambda r: r.secondary_operator == "<=", 2)
    take(lambda r: r.secondary_operator == ">=", 2)

    # Pending / creative / video / peer / AB / complex NL signals from question text
    take(lambda r: bool(re.search(r"pending|still coming|await", r.question or "", re.I)), 2)
    take(lambda r: bool(re.search(r"video|opening|timestamp|frame", r.question or "", re.I)), 2)
    take(lambda r: bool(re.search(r"peer|competitor|benchmark", r.question or "", re.I)), 2)
    take(lambda r: bool(re.search(r"A/B|ab test|test whether|compare", r.question or "", re.I)), 2)
    take(lambda r: bool(re.search(r"\$\d+|per arm|deadline|fits", r.question or "", re.I)), 2)
    take(lambda r: bool(re.search(r"carousel|image|creative|headline", r.question or "", re.I)), 2)
    take(lambda r: r.objective == "net_value", 2)

    # Diversify campaigns
    campaigns = {r.campaign_id for r in selected}
    for r in sorted(requests, key=lambda x: _stable_rank(x.case_id)):
        if len(selected) >= target:
            break
        if r.case_id in seen:
            continue
        if r.campaign_id not in campaigns or len(campaigns) < 8:
            selected.append(r)
            seen.add(r.case_id)
            campaigns.add(r.campaign_id)

    # Fill to target with stable hash order
    for r in sorted(requests, key=lambda x: _stable_rank(x.case_id)):
        if len(selected) >= target:
            break
        if r.case_id not in seen:
            selected.append(r)
            seen.add(r.case_id)

    # Preserve scored request file order for the chosen set
    order = {r.case_id: i for i, r in enumerate(requests)}
    chosen = sorted(selected[:target], key=lambda r: order[r.case_id])
    return [r.case_id for r in chosen]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=20)
    parser.add_argument("--json-out", type=Path, default=None)
    args = parser.parse_args()
    ids = select_pilot_case_ids(target=args.target)
    payload = {
        "method": "stable_sha256_phase5-pilot-v1 with objective/operator/question coverage",
        "count": len(ids),
        "case_ids": ids,
    }
    print(json.dumps(payload, indent=2))
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

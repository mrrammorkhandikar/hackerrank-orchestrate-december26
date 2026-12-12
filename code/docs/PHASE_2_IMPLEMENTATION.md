# Phase 2 · Evidence Retrieval Foundation

**Challenge:** HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*  
**Status:** Complete (foundation only; no full agent, evaluator, or scored `output.csv`)  
**Date:** 2026-12-12

---

## 1. Folder structure

```text
code/
  marketing/                 # Phase 2 Python package (stdlib only)
    __init__.py              # Public exports
    paths.py                 # Repo/dataset path resolution
    db.py                    # Read-only SQLite bundle
    models.py                # MarketingRequest, CampaignBrief, brief map
    requests_loader.py       # Scored + sample CSV loaders
    briefs.py                # Campaign brief markdown loader
    context.py               # CaseContext builder
    cutoff.py                # as_of classification helpers
    media.py                 # media_path split / normalize
    evidence.py              # EvidenceStore retrieval API
    metrics.py               # Decimal metric utilities
    validate.py              # Allocation record validator
  tests/                     # unittest suite against real sample dataset
    _support.py
    test_paths_and_loaders.py
    test_cutoff_and_evidence.py
    test_metrics.py
    test_media.py
    test_validate.py
  docs/
    PHASE_1_DATASET_ANALYSIS.md
    PHASE_2_IMPLEMENTATION.md   # this file
    _phase1_*_findings.md       # retained Phase 1 reports
  main.py / evaluation/         # still placeholders (later phases)
dataset/                        # unchanged official kickoff inputs
.gitignore                      # ignores log, venv, zips, temp probes
```

---

## 2. Module responsibilities

| Module | Responsibility |
|--------|----------------|
| `paths` | Locate repo root via `AGENTS.md` + `dataset/`; expose absolute dataset paths independent of CWD |
| `db` | Open all eight SQLite files with URI `mode=ro` + `PRAGMA query_only`; lazy `DatabaseBundle` |
| `requests_loader` | Load scored (500) and sample (37) requests into `MarketingRequest` |
| `briefs` | Load/parse 30 campaign briefs; map `campaign_id` → filename |
| `context` | Assemble request + brief + scopes (+ ads) for one `case_id` |
| `cutoff` | Classify deliveries/reports/limits as confirmed / pending / future / unavailable |
| `media` | Split newline carousel paths; detect text-only ads |
| `evidence` | Deterministic retrieval preserving original source IDs |
| `metrics` | Cost/outcome/rate/limit/net-contribution helpers using `Decimal` |
| `validate` | Reject unsupported allocations (eligibility, ownership, caps, budget identity, JSON shape) |

---

## 3. Public interfaces (selected)

```python
from marketing import (
    DatasetPaths,
    EvidenceStore,
    build_case_context,
    load_sample_requests,
    load_scored_requests,
    load_campaign_brief_by_id,
    cost_per_qualifying_outcome,
    secondary_rate,
    check_secondary_limit,
    validate_allocation_record,
)

paths = DatasetPaths.from_repo_root()
with EvidenceStore.open(paths) as store:
    ctx = build_case_context("case_01", paths=paths, evidence=store)
    deliveries = store.get_deliveries_for_scopes(ctx.scope_ids(), as_of=ctx.as_of)
    secs = store.get_secondary_reports_for_deliveries(
        [d["delivery_id"] for d in deliveries],
        as_of=ctx.as_of,
        include_pending=True,
    )
```

### EvidenceStore methods

- Ads: `get_ad`, `get_ads_by_campaign`, `get_peer_ads`, `get_ads_by_ids`
- Scopes: `get_scopes_for_case`, `get_scope`
- Deliveries: `get_delivery`, `get_deliveries_by_scope`, `get_deliveries_by_ad`, `get_deliveries_for_scopes`
- Outcomes: `get_outcome_reports_by_delivery`, `get_outcome_reports_for_deliveries`
- Secondaries: `get_secondary_reports_by_delivery`, `get_secondary_reports_for_deliveries`
- Limits: `get_ad_limits`
- A/B: `get_ab_test_rows`, `get_completed_ab_comparisons_for_deliveries` (multi-delivery arms)
- Video: `get_video_segments_by_delivery`, `get_video_segments_for_deliveries`

Annotated rows include `source_id`, `cutoff_status`, `available_for_decision`, and `cutoff_reason` when `as_of` is supplied.

### Cutoff rules (summary)

| Source | Rule |
|--------|------|
| Deliveries | `delivery_date <= as_of` |
| Outcomes / secondaries | `reported_on > as_of` → future (excluded by default); `settles_on > as_of` or missing value with visible report → **pending** (kept when `include_pending=True`); settled value on/before cutoff → confirmed |
| Ad limits | both `effective_on` and `reported_on` ≤ `as_of` |
| A/B + video | `reported_on` ≤ `as_of` |

Pending rows are not discarded when callers need them for explanations; they are marked not available for booking decisions.

---

## 4. How to run tests

From the repository root (Windows PowerShell or any shell):

```text
python -m unittest discover -s code/tests -v
```

No third-party test framework is required. Tests import the package by adding `code/` to `sys.path` via `code/tests/_support.py`.

---

## 5. Test results

**Command:** `python -m unittest discover -s code/tests -v`  
**Result:** `Ran 53 tests in ~0.09s` — **OK** (0 failures, 0 errors)

Coverage highlights:

- Path/CWD independence; all 8 SQLite sources open read-only
- Sample/scored loaders (37 / 500); briefs (30); case context for `case_01`
- `as_of` filtering: future deliveries/reports, pending `settles_on`, A/B before `reported_on`
- Pending secondary kept (`secondary-report_04` / `case_01`; `secondary-report_08` / `case_02`) without treating later confirmed snapshots as available
- Confirmed cost-per-outcome and secondary limit failure on Boston video (`$6`, 12% vs 10%)
- Eligible vs ineligible scopes on `case_02`
- Multi-delivery A/B arm retrieval (`ab-test_107`)
- Media path carousel split + text-only ads
- Metric edge cases: zero denominator, missing values, pending, net contribution
- Validator: sample `case_01` passes; rejects ineligible scope, wrong campaign ad, scope/ad caps, negative amounts, budget mismatch; does not mutate inputs

---

## 6. Known limitations

- No allocation optimizer / agent loop yet.
- Metric-name fuzzy mapping (request `secondary_metric` ↔ DB `metric`) is left explicit to callers; retrieval can filter by exact metric string.
- `remaining_capacity` on ad limits is only treated as a hard block when ≤ 0; unit meaning (orders vs dollars) is not fully modeled.
- `partial_window` / `projected` statuses are represented in types but not auto-inferred beyond dated report rules.
- Creative multimodal inspection (image/video decode) is out of scope for Phase 2.
- Root `output.csv` / evaluator / LLM orchestration intentionally not implemented.

---

## 7. Next implementation tasks (Phase 3+)

1. Per-case evidence assembly into decision-ready summaries (primary + secondary by ad×scope).
2. Allocation engine respecting eligibility, caps, secondary limits, and objective.
3. Comparison analyzer (analyzed A/B + proposed tests with cost/timing fields).
4. Creative recommendation helpers (segment timestamps, copy/CTA citations).
5. CSV writer for root `output.csv` (500 rows) via the solution API.
6. Evaluator + usage report generation.
7. Optional caching / batching for scored runs.

---

## 8. Repository hygiene notes

- Added `.gitignore` for `log.txt`, `.env`, venvs, caches, zips, generated root `output.csv`, and temporary Phase 1/2 probe scripts.
- Removed from Git **tracking** (files kept locally where present): `log.txt`, Phase 1 temp scripts/outputs under `code/docs/_phase1_analyze*`, `_phase1_inspect*`, `_phase1_probe_extra.py`, `_phase1_sqlite_full_report.py`.
- Retained Phase 1 analysis docs: `PHASE_1_DATASET_ANALYSIS.md`, `_phase1_sqlite_findings.md`, `_phase1_csv_findings.md`, `_phase1_briefs_media_findings.md`.
- No commit/push performed in Phase 2.

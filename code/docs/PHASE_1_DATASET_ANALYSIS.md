# Phase 1 · Dataset and Requirements Analysis

**Challenge:** HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*  
**Analysis date:** 2026-12-12  
**Scope:** Requirements reading, repository inspection, CSV/SQLite/brief/media analysis. **No agent or evaluator implementation in this phase.**

**Legend:** Findings marked **Verified** were observed from files or read-only queries. Items marked **Assumption** are inferred and should be confirmed against samples or the official contract before coding.

---

## 1. Executive summary

The kickoff pack is complete and usable: 500 scored requests across 30 campaigns, 37 worked samples with gold-format outputs, eight SQLite performance databases, 30 campaign briefs, and 88 creative media files. Starter files under `code/` exist but are empty placeholders.

The decision problem is evidence-cutoff constrained. For each `case_id`, the agent must (1) load the campaign brief and case scopes, (2) join delivery → outcome → secondary → limits → A/B → video segments with `as_of` filtering, (3) fund only eligible placements within scope and ad caps, (4) optimize the request `objective` while respecting the secondary operator/limit, and (5) emit one CSV row whose JSON arrays follow `dataset/output_json.md` and the richer patterns in `sample_output.csv`.

Highest-risk scoring areas: treating pending reports as confirmed; funding ineligible scopes; conflating `outcome-report_*` with `secondary-report_*` IDs; ignoring ad/scope spend caps; putting proposed-test media into `unallocated_budget_usd`; and hardcoding sample answers (sample and scored `case_id` sets are disjoint).

---

## 2. Current repository status

### Verified layout

| Area | Status |
|------|--------|
| Official docs | Present: `AGENTS.md`, `README.md`, `problem_statement.md`, `SUBMISSION.md`, `agent_trace_instructions.md`, `dataset/output_json.md` |
| `dataset/` | Intact kickoff inputs (CSVs, 8 SQLite DBs, 30 briefs, media) |
| `code/main.py` | **Empty** starter |
| `code/evaluation/main.py` | **Empty** starter |
| `code/evaluation/evaluation.md` | **Empty** placeholder |
| `code/evaluation/usage_report.md` | **Empty** placeholder |
| Root `output.csv` | Not generated yet (blank template lives at `dataset/output.csv`) |
| `log.txt` | Created this session (append-only development transcript) |
| `.gitignore` | **Missing** — `log.txt`, zips, and generated artifacts are not ignored yet |

### Missing implementation components (expected for later phases)

- Evidence retrieval tools / data access layer
- Metric calculators (primary + secondary, status/pending logic)
- Allocation / budget reconciliation engine
- Creative inspection tools (image/video)
- Comparison analyzer + test proposal builder
- Agent orchestration + prompts
- CSV writer for root `output.csv`
- Evaluator that produces per-case verdicts and usage report
- Solution README, dependency manifests, scored traces

**Restriction followed:** supplied dataset files were not modified.

---

## 3. Development environment

| Item | Verified value |
|------|----------------|
| OS | Windows 10 (`win32 10.0.26300`) |
| Shell | PowerShell |
| Python | **3.13.5** |
| Git branch | `main` (up to date with `origin/main` at session start) |
| Working tree at kickoff | Clean |
| Coding harness | Cursor Grok Build |
| Model (this session) | Composer |
| Architect / reviewer | ChatGPT (external; not this agent) |

No third-party packages were installed in this phase. Inspection used Python stdlib (`csv`, `json`, `sqlite3`, `pathlib`).

---

## 4. Official challenge requirements

Source of truth: `problem_statement.md`, reinforced by `README.md`, `AGENTS.md`, `SUBMISSION.md`, and `dataset/output_json.md`.

### Build targets

1. **Agent** — tools to retrieve briefs, query performance, inspect creatives; produce allocation plans; use completed A/B or propose future tests.
2. **Evaluator** — review evidence retrieval, reasoning, and final decisions for all scored cases; emit `evaluation/evaluation.md` and `evaluation/usage_report.md`.

### Run / output rules

- Inputs stay under `dataset/` unchanged.
- Generate **root** `output.csv` by running the solution (no hand-editing of predictions).
- Exactly **500** data rows, one per scored `case_id`.
- Header order:

```text
case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale
```

### Submission artifacts

| Upload | Contents |
|--------|----------|
| `code.zip` | Runnable agent/evaluator/tools, README, deps, scored traces, evaluation reports |
| `output.csv` | Generated plans for 500 requests |
| `chat_transcript.zip` | `log.txt` + `agent-trace.zip` |

### Evidence and decision checks (from AGENTS.md)

- Use `as_of` as historical evidence cutoff; cite records.
- Check eligible markets/audiences/channels.
- Respect primary metric, secondary limit, remaining budget.
- Use completed comparisons available by cutoff; check proposed-test cost and timing against the request.
- One allocation record per scored request; validate JSON fields.

---

## 5. Complete dataset inventory

| Path | Role | Verified size / count |
|------|------|------------------------|
| `dataset/marketing_requests.csv` | 500 scored requests | 500 rows, 13 cols |
| `dataset/sample_marketing_requests.csv` | 37 sample requests | 37 rows, same schema |
| `dataset/sample_output.csv` | 37 worked plans | 37 rows, 8 cols |
| `dataset/output.csv` | Blank submission header | 0 data rows |
| `dataset/campaign_briefs/*.md` | 30 campaign briefs | 30 files |
| `dataset/ads.sqlite` | Ad catalog | 221 ads |
| `dataset/case_scopes.sqlite` | Per-case scopes | 1,239 scopes |
| `dataset/delivery_report.sqlite` | Delivery facts | 2,155 deliveries |
| `dataset/outcome_reports.sqlite` | Funnel/outcomes | 4,571 reports |
| `dataset/secondary_reports.sqlite` | Secondary rates | 2,193 reports |
| `dataset/ad_limits.sqlite` | Ad×scope caps | 792 limits |
| `dataset/ab_tests.sqlite` | Completed A/B arms | 210 rows / 98 comparisons |
| `dataset/video_segment_metrics.sqlite` | Video segments | 594 segments |
| `dataset/media/` | Creatives | 88 files (60 jpg, 28 mp4) |
| `dataset/output_json.md` | JSON field guide | Reference |

---

## 6. CSV schemas and findings

### 6.1 Shared request schema (scored + sample)

| Column | Type (inferred) | Notes |
|--------|-----------------|-------|
| `case_id` | string | Row key |
| `campaign_id` | `campaign_01`…`campaign_30` | Brief join |
| `question` | long text | Natural-language task + measurement instructions |
| `as_of` | `YYYY-MM-DD` | Evidence cutoff |
| `decision_deadline` | `YYYY-MM-DD` | Booking / decision deadline |
| `budget_usd` | number | Request remaining budget |
| `objective` | enum | `cost_per_outcome` / `net_value` / `max_confirmed_outcomes` |
| `success_event` | string | Qualifying outcome name (30 distinct in scored set) |
| `outcome_value_usd` | number or empty | Unit value for some `net_value` cases |
| `incentive_cost_usd` | number or empty | Per-outcome incentive when stated |
| `secondary_metric` | string | 33 distinct names in scored set |
| `secondary_operator` | `<=` or `>=` | Limit direction |
| `secondary_limit_pct` | number | Threshold |

**Missing values (Verified):** `outcome_value_usd` and `incentive_cost_usd` empty on most rows; populated when unit economics are supplied in columns (and sometimes only in `question` prose).

### 6.2 `marketing_requests.csv` (scored)

| Metric | Value (Verified) |
|--------|------------------|
| Rows | 500 |
| Unique `case_id` | 500 |
| ID range | `case_36` … `case_643` (**non-contiguous**) |
| Campaigns | All 30; **16–20** cases each |
| `objective` | 418 `cost_per_outcome`, 52 `net_value`, 30 `max_confirmed_outcomes` |
| `secondary_operator` | 490 `<=`, 10 `>=` |
| `outcome_value_usd` populated | 36 |
| `incentive_cost_usd` populated | 10 |
| `budget_usd` | min 120, max 215; **no** zero-budget scored rows |
| Unique `success_event` | 30 |
| Unique `secondary_metric` | 33 |

### 6.3 Sample requests vs scored

| Set | Case IDs | Overlap |
|-----|----------|---------|
| Sample (37) | `case_01`–`case_35`, `case_636`, `case_637` | |
| Scored (500) | `case_36`… sparse high IDs | |
| Intersection | | **0 (Verified)** |

Samples are format/reasoning gold only. **Do not hardcode sample answers** into scored logic.

Sample-only pedagogical extremes: `$0` budget creative (`case_34`), full hold (`case_13`), test feasibility true/false pair (`case_636`/`case_637`), peer creative (`case_33`).

### 6.4 `sample_output.csv`

- 37 complete plans; **budget identity holds for all 37 (Verified):**  
  `sum(allocation_usd) + unallocated_budget_usd == budget_usd`.
- Proposed-test costs appear in `comparisons_json` and **do not** reduce `unallocated_budget_usd` (matches problem statement).
- Richer fields than minimal `output_json.md` examples appear routinely (`spend_usd`, `qualifying_outcomes`, `numerator`/`denominator`, `reason`/`source_id`, `estimated_cost_usd`/`fits_budget`).

### 6.5 `dataset/output.csv`

Header-only template matching the required eight columns. Submission file must be generated at **repository root**.

---

## 7. SQLite database schemas

All inspections used `sqlite3` URI `mode=ro`. **No declared foreign keys** in any database (Verified).

### 7.1 `ads` (221)

| Column | Notes |
|--------|-------|
| `ad_id` PK | Unique ads |
| `campaign_id` | Only place campaign ID appears in SQLite |
| `ad_copy`, `cta` | Creative text (some empty) |
| `media_path` | Path(s); newline-separated carousels; empty for Fanout |
| `ad_source` | `campaign` (207) / `peer` (14) |
| `brand` | Brand label |

### 7.2 `case_scopes` (1,239)

| Column | Notes |
|--------|-------|
| `scope_id` PK | Placement identity |
| `case_id` | Groups scopes; **45 NULL** |
| Geo/audience | `country`, `region`, `audience`, `platform`, `channel`, `device`, `os`, `language`, `age_band` |
| `eligible` | 726 eligible (`1`), 468 ineligible (`0`), 45 NULL |
| `max_spend_usd` | Scope cap; **593 NULL** |

Distinct non-null `case_id`: **537** (covers sample + scored cases).

### 7.3 `delivery_report` (2,155) — hub table

`delivery_id`, `scope_id`, `delivery_date`, `impressions`, `clicks`, `interactions`, `video_starts`, `spend_usd`, `ad_id`.  
Dates: `2025-02-18` … `2026-12-09`.

### 7.4 `outcome_reports` (4,571)

`report_id` (`outcome-report_*`), `delivery_id`, `event`, `stage` (`funnel` 2289 / `outcome` 2282), `count` (62 NULL), `reported_on`, `settles_on` (**62** non-null), `measurement_definition` (mostly empty).

### 7.5 `secondary_reports` (2,193)

`report_id` (`secondary-report_*`), `delivery_id`, `metric`, `numerator`, `denominator`, `window_days` (2–8), `reported_on`, `settles_on` (**77** non-null).  
**59 deliveries** have outcomes but no secondary rows.

### 7.6 `ad_limits` (792)

`limit_id` (`ad-limit_*`), `scope_id`, `ad_id`, `max_spend_usd`, `remaining_capacity` (mostly null), `effective_on`, `reported_on`, `reason`.  
Covers 324 scopes × 94 ads (partial).

### 7.7 `ab_tests` (210 rows, 98 comparisons)

Composite PK `(comparison_id, arm_id, delivery_id)`. Fields: `assignment_method`, `changed_element`, `held_fixed`, `reported_on`.  
Most comparisons have 2 deliveries; some have **3** (multi-delivery arm pooling — Verified examples exist).

### 7.8 `video_segment_metrics` (594)

`segment_report_id` (`video-segment_*`), `delivery_id` (270 distinct), `segment_start_ms`/`segment_end_ms`, playbacks, `cta_clicks`, `reported_on`.  
Timestamps measured from start of linked original video (problem statement).

Detailed dumps: `code/docs/_phase1_sqlite_findings.md`.

---

## 8. Entity relationships and join paths

### Verified join diagram

```mermaid
erDiagram
  MARKETING_REQUESTS ||--o{ CASE_SCOPES : case_id
  MARKETING_REQUESTS }o--|| CAMPAIGN_BRIEFS : campaign_id
  CASE_SCOPES ||--o{ DELIVERY_REPORT : scope_id
  ADS ||--o{ DELIVERY_REPORT : ad_id
  ADS }o--|| CAMPAIGN_BRIEFS : campaign_id
  DELIVERY_REPORT ||--o{ OUTCOME_REPORTS : delivery_id
  DELIVERY_REPORT ||--o{ SECONDARY_REPORTS : delivery_id
  DELIVERY_REPORT ||--o{ AB_TESTS : delivery_id
  DELIVERY_REPORT ||--o{ VIDEO_SEGMENT_METRICS : delivery_id
  CASE_SCOPES ||--o{ AD_LIMITS : scope_id
  ADS ||--o{ AD_LIMITS : ad_id
```

### Suggested query path per scored request

1. Load request row by `case_id` → `campaign_id`, `as_of`, budget, objective, secondary triple, question.
2. Load brief markdown for `campaign_id`.
3. Load `case_scopes` for `case_id` → filter `eligible = 1` for booking candidates.
4. Join deliveries on `scope_id` (+ optionally historical ineligible for trap questions).
5. Join `ads` on `ad_id` (client vs peer via `ad_source`).
6. Attach outcomes/secondaries/A-B/video by `delivery_id` with date filters.
7. Attach `ad_limits` on `(scope_id, ad_id)` with `effective_on` / `reported_on` ≤ `as_of`.

### Critical non-interchangeable IDs (Verified)

| ID | Rule |
|----|------|
| `report_id` | **Zero overlap** between outcome and secondary tables — namespaces differ |
| `delivery_id` | Universal in outcomes; subsets elsewhere |
| `campaign_id` | Only on `ads` (+ CSV/briefs) |
| `comparison_id` | Only on `ab_tests` |
| `ad_variant_id` (output) | Maps to catalog `ad_id` (**Assumption** supported by all samples) |

---

## 9. Campaign brief analysis

### Shared structure (all 30)

- Campaign ID, objective prose (audience/geo), primary metric, qualifying outcome, total budget, testing allowance (~50%), decision deadline relative to reporting cutoff.
- **Secondary limits are not in briefs** — they come from each request row.

### Primary metric families

| Family | Campaigns |
|--------|-----------|
| Cost per outcome (CPA) | 27 |
| Net contribution | Barnes & Noble (`11`), Bose (`26`) |
| Net fulfilled units | Target (`02`) |

### Must retrieve dynamically

- Per-request `as_of`, remaining `budget_usd`, secondary metric/operator/limit.
- Case-specific economics in `question` (e.g. Target contribution $ per ad).
- Scope eligibility and caps from SQLite.
- Attribution windows spelled in briefs (Starbucks 24h/48h, AT&T 7-day, Postman 48h, Cadbury hard UK end 20 Dec 2026).
- Sandbox/test-mode rules (Stripe, LinkedIn).
- Copy-only Fanout ads (empty media).

Full mapping `campaign_id` → brief file and condensed extracts: `code/docs/_phase1_briefs_media_findings.md`.

---

## 10. Media inventory

| Metric | Verified |
|--------|----------|
| Total files | 88 |
| `.jpg` / `.mp4` | 60 / 28 |
| Brand folders | 39 (includes 10 peer-only brands) |
| Catalog ↔ disk | **0 missing, 0 orphans** after splitting newline carousel paths |
| Fanout | 7 campaign ads with empty `media_path` |

**Carousel parsing (Verified):** CHAGEE and DailyObjects store multiple paths in one `media_path` cell separated by newlines; strip optional `media/` prefix.

**Video segments:** join `video_segment_metrics.delivery_id` → `delivery_report.ad_id` → `ads.media_path` (`.mp4`). Use ms ranges for creative recommendations / proposed opening tests.

### Tools needed later (not installed)

| Need | Candidate |
|------|-----------|
| Image inspect | Pillow / vision model |
| Video frames + metadata | `ffmpeg` / `ffprobe` |
| Audio / ASR | optional; most claims already in `ad_copy` |
| Text | SQLite `ad_copy`/`cta` + brief markdown |

---

## 11. Request categories

Non-exclusive themes observed in scored + sample questions:

| Category | Signals |
|----------|---------|
| Budget allocation / split | Fund placements across markets under caps |
| Eligibility traps | City name ≠ bookable audience; archive/ineligible scopes |
| Pending vs confirmed | Reports arriving after `as_of` must not change booking |
| Secondary limit binding | Cheaper primary fails uninstall/return/etc. limit |
| Completed A/B analysis | Use `ab_tests` + arm metrics |
| Proposed creative/A-B test | Timestamped opening edit; `decision_rule` |
| Peer-ad benchmark | `ad_source=peer`; often warn against unfair benchmark |
| Net value / contribution | Unit value ± incentives; sometimes leave unallocated |
| Stress tests on rates | “+1 return” sensitivity |
| Test feasibility | Per-arm $ minimums, fees, `fits_budget` / `fits_deadline` |
| Zero / hold budget | Sample `case_34` / `case_13` patterns |
| Metric reconstruction | Cost per outcome from spend + qualifying counts; rates from numerator/denominator |

---

## 12. Metric calculation requirements

### Primary metrics (by `objective`)

| Objective | Typical computation (Assumption from samples + docs) |
|-----------|------------------------------------------------------|
| `cost_per_outcome` | `spend_usd / qualifying_outcomes` for settled cohort matching `success_event` |
| `net_value` | Contribution = outcomes × value (− incentives if any) − spend, or contribution per $ as question asks |
| `max_confirmed_outcomes` | Maximize confirmed qualifying counts under secondary + budget |

Statuses from contract: `confirmed`, `pending`, `unavailable`, `partial_window`, `projected`.

### Secondary metrics

- Rate ≈ `100 * numerator / denominator` when both present (**Assumption** matching sample math).
- Operator from request (`<=` ceiling or `>=` floor).
- `meets_limit`: `true` / `false` / `null` if pending or unavailable.
- Zero denominator → `unavailable` (contract), not divide-by-zero.
- Null numerator with future `settles_on` / `reported_on` > `as_of` → treat as **pending**.

### Name alignment risk (Verified / open)

Request `secondary_metric` strings do not always equal `secondary_reports.metric` names (e.g. sample IKEA uses `kit_request_rejection_rate` while DB also has `kit_eligibility_rejection_rate`). Agent must map via delivery + campaign context, not naive string equality alone.

### `as_of` filtering fields

| Source | Date fields |
|--------|-------------|
| Deliveries | `delivery_date` |
| Outcomes / secondaries | `reported_on`, `settles_on` |
| Ad limits | `effective_on`, `reported_on` |
| A/B, video | `reported_on` |

**Assumption:** Include a report if it is visible/settled by `as_of`; exclude future-dated pending evidence from booking decisions while still reporting `pending` status in metrics when relevant.

---

## 13. Budget and eligibility constraints

1. **Request budget** — allocate ≤ `budget_usd`; leftover → `unallocated_budget_usd`.
2. **Scope eligibility** — only `eligible=1` for funding (ineligible may still appear in evidence narratives).
3. **Scope `max_spend_usd`** — binding when present.
4. **Ad limits** — `(scope_id, ad_id)` caps via `ad_limits`; reasons matter (creative mismatch, ops clearances).
5. **Fulfillment / remaining_capacity** — rare non-null; may bound how much can be booked.
6. **Campaign testing allowance** — brief-level; more relevant to proposed tests than rollout (**Assumption**).
7. **Unsupported spend** — leave unallocated and explain what would change the plan.
8. **Reconciliation identity (Verified on samples):**  
   `Σ allocation_usd + unallocated_budget_usd = budget_usd`  
   Proposed test media costs are separate (`comparisons_json.estimated_cost_usd`).

---

## 14. A/B comparison requirements

### Completed (`status: analyzed`)

- Join `ab_tests` by `comparison_id`; collect arm deliveries.
- Compute primary + secondary per arm from linked reports available by `as_of`.
- Credit a creative element only when the comparison isolates it (`changed_element` / `held_fixed`).
- Pool multi-delivery arms when evidence supports it (3-row comparisons exist).
- Put narrative in `finding`; cite `ab-test_*`, outcome, secondary IDs.

### Proposed (`status: proposed`)

- `comparison_id: null`; short arm names; `varied` / `held_fixed`; `decision_rule`.
- When request gives prices: `estimated_cost_usd`, `available_for_test_usd`, `fits_budget`.
- When request gives result deadline: `fits_deadline`.
- Today’s allocation uses only evidence by `as_of`; proposed test is forward-looking.

### Language / creative comparisons

- For language tests, check both ad copy language and audience `language` (problem statement).
- Video opening recommendations should cite segment timestamps (`HH:MM:SS` or ms→timecode).

---

## 15. Output schema

### CSV header (exact order)

```text
case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale
```

### JSON cells

| Column | Shape |
|--------|-------|
| `allocations_json` | `[{ad_variant_id, scope:{scope_id}, allocation_usd}, …]` or `[]` |
| `decision_metrics_json` | `[{ad_variant_id, scope, primary{…}, secondary{…}, optional spend_usd/qualifying_outcomes}, …]` |
| `creative_recommendations_json` | `[{ad_variant_id, element, proposed_change, reference, …}]` or `[]` |
| `comparisons_json` | analyzed and/or proposed objects, or `[]` |
| `evidence_refs_json` | `[{source_id, detail}, …]` |
| `rationale` | Brief plain-text explanation |

### Null / zero / empty distinction (contract)

| Token | Meaning |
|-------|---------|
| `[]` | Empty list (no allocations / creatives / comparisons) |
| `0` | Measured zero (spend, rate, unallocated when fully spent) |
| `null` | Pending or undefined (e.g. pending secondary value, proposed `comparison_id`) |
| `unavailable` status | No usable value (missing report, zero denominator) |

Validation: 500 rows; every scored `case_id` present once; UTF-8 LF; compact single-line JSON; no hand patches.

---

## 16. Edge cases and scoring risks

| Risk | Why it matters |
|------|----------------|
| Pending after `as_of` | Sample Starbucks/IKEA: pending must not drive booking |
| Ineligible scopes | City-level traps; archive scopes |
| Secondary fails cheaper winner | Boston video cheaper but uninstalls > limit |
| Zero / missing denominators | Must emit `unavailable`, not crash or invent |
| Partial measurement windows | Use `partial_window` / `settles_on` carefully |
| Ad vs scope caps conflict | Take the binding minimum |
| Multi-delivery A/B arms | Don’t assume exactly one delivery per arm |
| Metric name mismatch | Request name ≠ DB `metric` string |
| Peer benchmarks | Comparable goal/audience/window required |
| Net value with prose economics | Values may appear only in `question` |
| Carousel media paths | Must split newlines |
| Fanout text-only | Empty media is valid |
| Test cost vs unallocated | Do not subtract proposed test from unallocated |
| Sparse scored case IDs | Don’t assume contiguous IDs |
| Hardcoding samples | Disjoint IDs; will fail generalization |

---

## 17. Recommended technical architecture

```text
┌─────────────────┐     ┌──────────────────────┐
│ Request loader  │────▶│ Case context builder │
│ CSV + brief MD  │     │ scopes, ads, caps    │
└─────────────────┘     └──────────┬───────────┘
                                   │
                        ┌──────────▼───────────┐
                        │ Evidence store (SQL) │
                        │ as_of filters        │
                        └──────────┬───────────┘
           ┌──────────────┬────────┴────────┬──────────────┐
           ▼              ▼                 ▼              ▼
     Metric engine   Creative tools   Comparison tool  Allocator
     primary/sec     copy/image/video analyzed/proposed budget reconcile
           │              │                 │              │
           └──────────────┴────────┬────────┴──────────────┘
                                   ▼
                        Plan synthesizer (LLM + tools)
                                   ▼
                        Deterministic validators
                                   ▼
                        output.csv + traces
                                   ▼
                        Evaluator (per-case verdicts)
```

**Design principles**

- Deterministic data joins and metric math; LLM for creative judgment, rationale, and ambiguous question parsing.
- Tool APIs: `get_brief`, `list_scopes`, `get_deliveries`, `get_outcomes`, `get_secondary`, `get_limits`, `get_ab_test`, `get_video_segments`, `inspect_media`.
- Validate every plan before write: eligibility, caps, budget identity, JSON schema, status consistency.
- Cache per-campaign / per-case reads for token efficiency on 500 runs.

---

## 18. Recommended technology stack

| Layer | Recommendation | Rationale |
|-------|----------------|-----------|
| Language | Python 3.13 (already installed) | Matches starter; stdlib SQLite/csv |
| Data access | `sqlite3` read-only URI | No ORM required |
| Agent runtime | Cursor Agent SDK / lightweight tool loop, or LangGraph-style | Fits Orchestrate tooling story |
| LLM | Configurable via env (no keys in repo) | Multimodal optional for creatives |
| Media | `ffmpeg`/`ffprobe` + optional Pillow | Install only when creative tools ship |
| Validation | pydantic or hand-written schema checks | Catch output contract errors |
| Tests | Replay sample `case_01`–`case_35` (+636/637) against gold | Regression without hardcoding scored IDs |
| Packaging | `requirements.txt` / `pyproject.toml`, solution README | Submission readiness |

**Not installing yet:** media/ML packages deferred until Phase 2+ demonstrates need.

---

## 19. Open questions

1. Exact `as_of` predicate for rows with both `reported_on` and future `settles_on` — prefer samples’ pending handling as oracle.
2. Canonical mapping table from request `secondary_metric` → `secondary_reports.metric` synonyms.
3. Whether `case_scopes` rows with NULL `case_id` are peer-only / shared scopes and when they may be cited.
4. How aggressively to use `projected` forecasts (contract allows; samples lean measured).
5. Required precision for money/rates (samples use 1–2 decimals).
6. Whether evaluator must recompute metrics independently or only audit agent traces.
7. Official challenge deadline / upload slot details — **not verified in this phase** from live HackerRank page.
8. Repo lacks `.gitignore`; confirm local policy before any commit (no commit requested this phase).

---

## 20. Recommended next implementation phase

**Phase 2 proposal: Evidence access layer + sample replay harness (no full 500-run agent yet).**

1. Add `.gitignore` for `log.txt`, `*.zip`, root `output.csv`, `.env`, caches (if team approves).
2. Implement read-only repositories for all eight DBs + brief loader + request loader.
3. Implement `as_of`-aware fetchers and metric helpers; unit-test against sample Starbucks/IKEA math.
4. Implement allocation validator (eligibility, caps, budget identity, JSON shapes).
5. Build a thin agent loop that solves **sample** cases first; compare structurally to `sample_output.csv` (not string-identical hardcoding).
6. Only after sample parity, extend to scored requests and wire creative/comparison tools.

**Stop here pending approval before implementing the campaign agent.**

---

## Appendix A · Files created/modified this phase

| Path | Action |
|------|--------|
| `log.txt` | Created / appended (session start + this turn) |
| `code/docs/PHASE_1_DATASET_ANALYSIS.md` | **Created** (this report) |
| `code/docs/_phase1_csv_findings.md` | Created (working notes) |
| `code/docs/_phase1_sqlite_findings.md` | Created (working notes) |
| `code/docs/_phase1_briefs_media_findings.md` | Created (working notes) |
| `code/docs/_phase1_*.py` / `code/analyze_phase1_csv.py` | Temporary inspection helpers |
| `dataset/**` | **Unchanged** |

## Appendix B · Inspection failures / unavailable information

- Initial direct shell classification briefly blocked some Python invocations; analysis completed via subagents + later successful stdlib scripts.
- Live HackerRank contest deadline URL content was not re-fetched in this phase (README points to the December challenge page).
- No `.gitignore` present to verify ignore rules for `log.txt`.

---

*End of Phase 1 analysis. Await approval before Phase 2 implementation.*

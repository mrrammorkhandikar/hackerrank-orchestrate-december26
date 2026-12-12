# Phase 1 CSV Findings

Analysis of kickoff CSVs for HackerRank Orchestrate (December 2026). Counts and distributions were produced with `code/analyze_phase1_csv.py` (stdlib `csv` + `json` only). If that script cannot be run locally, the figures below were cross-checked with direct file inspection and pattern counts on `dataset/marketing_requests.csv`.

---

## Shared schema (requests)

Both request files share **13 columns** (identical header):

| Column | Inferred type | Notes |
| --- | --- | --- |
| `case_id` | string (`case_<int>`) | Primary key per row |
| `campaign_id` | string (`campaign_01`…`campaign_30`) | Join to campaign briefs |
| `question` | string (long text, quoted) | Natural-language task + measurement rules |
| `as_of` | date (`YYYY-MM-DD`) | Evidence cutoff |
| `decision_deadline` | date (`YYYY-MM-DD`) | Booking / decision deadline |
| `budget_usd` | number | Integer or one decimal in samples |
| `objective` | enum string | see distribution below |
| `success_event` | string | Campaign-specific outcome name |
| `outcome_value_usd` | number or empty | Used for `net_value` cases |
| `incentive_cost_usd` | number or empty | Per-order incentive when stated |
| `secondary_metric` | string | Rate/count metric name |
| `secondary_operator` | `<=` or `>=` | Limit direction |
| `secondary_limit_pct` | number | Limit threshold (percent or rate) |

**Missing values (requests):** `outcome_value_usd` and `incentive_cost_usd` are **empty for most rows**; they are populated only when the brief supplies unit economics (see below).

---

## `marketing_requests.csv` (scored)

| Metric | Value |
| --- | ---: |
| Data rows | **500** |
| Columns | 13 (above) |
| Unique `case_id` | **500** (no duplicates) |
| `case_id` range | `case_36` … `case_643` ( **non-contiguous** — many integers skipped) |

### Representative rows

- **First (index 0):** `case_36`, `campaign_02`, `objective=net_value`, `budget_usd=125`, contribution terms in `question`, empty `outcome_value_usd` / `incentive_cost_usd`.
- **Middle (~`case_293`):** `campaign_03`, `max_confirmed_outcomes`, fixed booking options spelled out in `question` (Starbucks rollout puzzle).
- **Last:** `case_643`, `campaign_23`, Stripe worst-case routing audit narrative.

### `campaign_id` distribution

- All **30** campaigns appear: `campaign_01` … `campaign_30`.
- Roughly **16–20 requests per campaign** (balanced deck); e.g. `campaign_02` ≈20, `campaign_11` ≈20, `campaign_15` ≈18, `campaign_26` ≈20, `campaign_30` ≈16.

### `objective`

| Objective | Count (≈) |
| --- | ---: |
| `cost_per_outcome` | **418** |
| `net_value` | **52** |
| `max_confirmed_outcomes` | **30** |

### `success_event`

- **500 unique strings** tied to campaigns (e.g. `net_fulfilled_featured_apple_unit`, `fulfilled_first_app_order_from_new_install`, `verified_first_sandbox_campaign_published`).
- One `success_event` per row; aligns with campaign brief primary outcome.

### Secondary constraint triples

- **`secondary_operator`:** almost all `<=`; about **10** rows use `>=` (floor metrics, e.g. delivery success rate, audit share).
- **`secondary_metric`:** campaign-specific (uninstall rate, return rate, rejection rate, audit shares like `intended_audience_share_of_delivered_guides`, etc.).
- **`secondary_limit_pct`:** numeric per row (often 5–20 for `%` limits; **92**, **88**, **82** etc. for `>=` floor percentages).

### `budget_usd`

- Typical scored band **$120–$200**; outliers up to **$215** (multi-arm test + rollout).
- Sample-only extremes: **$0** (creative-only), **$40–$50** (small tests) — see sample file.
- No scored row with `budget_usd=0` in manual spot-check (zero-budget pattern is in **sample** `case_34`).

### `outcome_value_usd` / `incentive_cost_usd`

| Field | Populated (scored, ≈) | Pattern |
| --- | ---: | --- |
| `outcome_value_usd` | **~34** with numeric value | Often **26.0** (playset) or **42.0** (Coastal Collection); many `net_value` rows leave it empty and put $/unit in `question` text |
| `incentive_cost_usd` | **~7** | Decimal per-order credits (e.g. `0.55`, `0.75`, `2.00`, `3.00`) on net-value reservation problems |

### `as_of` / `decision_deadline`

- ISO dates; **`decision_deadline` usually 2–5 days after `as_of`** (booking window).
- Dates span campaign timelines (2026-01 through 2026-12 depending on campaign).

### Request themes (keyword scan on `question`, scored)

Counts are **non-exclusive** (one question can match several themes):

| Theme | Approx. rows | Signals |
| --- | ---: | --- |
| Allocation / fund / split | High (majority) | “allocate”, “split”, “book”, “fund” |
| A/B / comparison | **~103+** | “A/B”, “comparison”, “arms”, “hold fixed” |
| Creative edit / media | High | timestamp, copy, video, placement approval |
| Pending evidence | Widespread in text | “pending”, “arrives tomorrow”, “by cutoff” (word “pending” rare in CSV cell — mostly in prose) |
| Peer ads / benchmark | **~57** | “peer creative”, `Use delivery_XXXX as the reference` |
| `net_value` / contribution | **52** | `objective=net_value` + contribution language |
| Leave budget unallocated | **~11** | explicit “leave … unallocated” / positive net-value gates |
| Test feasibility | **~many** | per-arm minimums ($24–$32), setup fees, shared caps, result deadlines |

Recurring **template stems** in scored set: “latest performance deck credits…”, “Can we commit the last $X today?”, “Which existing ad can we fund under the placement review…”, “past campaign report looks stronger…”, “How should we split $X across two approved markets…”.

---

## `sample_marketing_requests.csv`

| Metric | Value |
| --- | ---: |
| Data rows | **37** |
| Columns | Same 13 as scored |
| Unique `case_id` | **37** |

**IDs:** `case_01` … `case_35`, plus **`case_636`**, **`case_637`** (extra worked examples for test-budget feasibility).

### vs scored objectives (sample)

Same three objectives; includes pedagogical mixes: Starbucks A/B (`case_01`), IKEA eligibility trap (`case_02`), net value (`case_12`), hold-all budget (`case_13`), **$0 budget** creative test (`case_34`), peer + proposed test (`case_33`), CHAGEE analyzed+proposed (`case_32`), Copilot test budget fit (`case_636` / `case_637`).

### Sample-only budget notes

- `case_34`: **`budget_usd=0`** — rollout already assigned; output still uses metrics + proposed comparison.
- `case_32`–`case_35`: smaller budgets ($40–$70).

---

## `case_id` overlap (sample vs scored)

| Set | Count |
| --- | ---: |
| Scored `case_id` | 500 |
| Sample `case_id` | 37 |
| **Intersection** | **0** |

Sample uses low IDs (`case_01`–`case_35`) and **`case_636`/`case_637`**, which **do not appear** in `marketing_requests.csv`. Scored set starts at **`case_36`** and uses sparse high IDs (e.g. `case_641`–`case_643` pairs for Stripe audit stress tests). **Disjoint ID namespaces** — samples are reference quality only, not hidden scored rows.

---

## `output.csv` (submission template)

| Metric | Value |
| --- | ---: |
| Data rows | **0** |
| Columns | **8** |

`case_id`, `allocations_json`, `unallocated_budget_usd`, `decision_metrics_json`, `creative_recommendations_json`, `comparisons_json`, `evidence_refs_json`, `rationale`

---

## `sample_output.csv` (37 worked plans)

| Metric | Value |
| --- | ---: |
| Data rows | **37** |
| Columns | 8 (same as template) |
| Missing | **None** — every cell populated; `rationale` is plain text |

### JSON columns — common shape

**`allocations_json`** — array of funded placements:

- Core: `ad_variant_id`, `scope.scope_id`, `allocation_usd`
- Doc name `allocation_usd` (not `spend_usd` here)

**`decision_metrics_json`** — array per ad × scope considered:

- Core: `ad_variant_id`, `scope.scope_id`, `primary`, `secondary`
- `primary` / `secondary`: `name`, `value`, `unit`, `status` (`confirmed` | `pending` | …)
- `secondary`: `operator`, `limit`, `meets_limit` (`true` | `false` | **`null`** if pending)
- **Extra vs `output_json.md`:** `spend_usd`, `qualifying_outcomes` on many rows; sometimes **`numerator` / `denominator`** on secondary rates (e.g. `case_636`)

**`creative_recommendations_json`**

- Core: `ad_variant_id`, `element`, `proposed_change`, `reference` (timestamp / detail)
- **Extra:** `reason`, `source_id`; `ad_variant_id` may be null for wholly new ideas (per doc)

**`comparisons_json`**

- **`status`: `analyzed`:** `comparison_id`, `arms`, `varied`, `held_fixed`, `finding` (narrative)
- **`status`: `proposed`:** `comparison_id: null`, `arms`, `varied`, `held_fixed`, `decision_rule`
- **Extra on proposed (test feasibility):** `estimated_cost_usd`, `available_for_test_usd`, `fits_budget` (boolean), occasionally `fits_deadline` when relevant
- Rows with no comparison work: **`[]`**

**`evidence_refs_json`**

- `{ "source_id", "detail" }` — ids like `case_XX`, `scope_XX`, `outcome-report_XX`, `secondary-report_XX`, `delivery_XX`, `ab-test_XX`, `ad-limit_XX`, `video-segment_XX`, sometimes `ad_XX`

### Null vs `0` vs `[]` (samples)

| Pattern | Usage |
| --- | --- |
| `[]` | Empty **allocations** (`case_13` hold, `case_34` zero budget), empty **creative** / **comparisons** when N/A |
| `0` | **`unallocated_budget_usd`** when fully deployed; numeric metrics that are truly zero |
| `null` (JSON) | Pending **secondary.value** or **meets_limit**; **`comparison_id`** on proposed tests |
| Empty string | Not used in sample JSON cells |

### Analyzed vs proposed comparisons (37 samples)

- At least one row contains **`analyzed`** (e.g. `case_01`, `case_32` with `ab-test_32`).
- Multiple rows contain **`proposed`** only or analyzed+proposed pairs.
- **`estimated_cost_usd` / `fits_budget`** appear on advanced cases (**`case_636`** `fits_budget: true`, **`case_637`** `fits_budget: false`).

### Budget reconciliation (rollout only)

Contract: **`sum(allocation_usd) + unallocated_budget_usd == request budget_usd`** (test media in comparisons_json does **not** reduce `unallocated_budget_usd`).

Verified on representative samples:

| case_id | budget | Σ alloc | unallocated | Σ+unalloc |
| --- | ---: | ---: | ---: | ---: |
| case_01 | 180 | 165 | 15 | 180 |
| case_06 | 160 | 160 | 0 | 160 |
| case_13 | 200 | 0 | 200 | 200 |
| case_34 | 0 | 0 | 0 | 0 |
| case_636 | 150 | 90 | 60 | 150 |
| case_637 | 150 | 120 | 30 | 150 |

**Pattern:** partial allocation + positive unallocated is normal; full unallocated with `allocations_json=[]` when nothing is fundable by cutoff.

### Fields beyond minimal `output_json.md` examples

| Field | Where |
| --- | --- |
| `spend_usd`, `qualifying_outcomes` | `decision_metrics_json` (historical cohort backing CPO) |
| `numerator`, `denominator` | `decision_metrics_json.secondary` (rate transparency) |
| `reason`, `source_id` | `creative_recommendations_json` |
| `estimated_cost_usd`, `available_for_test_usd`, `fits_budget` | `comparisons_json` proposed tests |
| `evidence_refs` citing `ad_XX`, `delivery_XX` | Creative / eligibility narrative |

### Primary metric naming in outputs

- Matches request `objective`: `cost_per_outcome`, `net_value` (USD totals), `max_confirmed_outcomes` (count unit).

---

## Implications for the agent

1. **Join keys:** `case_id` → scopes/SQLite; `campaign_id` → brief; never assume sequential case IDs on scored data.
2. **Economics:** Read `objective` plus optional `outcome_value_usd` / `incentive_cost_usd` and prose in `question` for net-value math.
3. **Output shape:** Mirror `sample_output.csv` richness (metrics with spend/outcomes, evidence granularity, proposed-test budgeting fields when questions ask).
4. **Budget:** Reconcile rollout allocations only; cite `as_of` for pending vs confirmed in metrics.
5. **Samples:** Use `case_01`–`case_35` + `case_636`/`case_637` as format gold; generate **500** rows for disjoint scored `case_id`s.

---

## Reproducibility

```bash
python code/analyze_phase1_csv.py
```

Writes/refreshes this document with exact distributions and theme counts from a full parse.
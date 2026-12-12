# Phase 1 SQLite Dataset Findings

Generated: 2026-12-12 20:25 (read-only inspection via `sqlite3` URI `?mode=ro`).

## Database index

| Database | Size (bytes) | Tables |
|----------|--------------|--------|
| `ads.sqlite` | 81920 | `ads` |
| `case_scopes.sqlite` | 217088 | `case_scopes` |
| `delivery_report.sqlite` | 204800 | `delivery_report` |
| `outcome_reports.sqlite` | 921600 | `outcome_reports` |
| `secondary_reports.sqlite` | 417792 | `secondary_reports` |
| `ad_limits.sqlite` | 184320 | `ad_limits` |
| `ab_tests.sqlite` | 221184 | `ab_tests` |
| `video_segment_metrics.sqlite` | 106496 | `video_segment_metrics` |

## `ads.sqlite`

### Table `ads`

**Row count:** 221

**Columns:**

| Column | Type | Notes |
|--------|------|-------|
| `ad_id` | TEXT | **PK** NOT NULL |
| `campaign_id` | TEXT | NOT NULL |
| `ad_copy` | TEXT | |
| `cta` | TEXT | |
| `media_path` | TEXT | NOT NULL DEFAULT '' |
| `ad_source` | TEXT | NOT NULL |
| `brand` | TEXT | NOT NULL |

**Primary key(s):** `ad_id`

**Foreign keys (declared):** none

**Null / empty counts (non-zero only):**
- `ad_copy`: 3
- `cta`: 18
- `media_path`: 8

**Distinct counts (ID-like columns):**
- `ad_id`: 221
- `campaign_id`: 30

**Sample rows (1–2):**

Row 1:
```json
{
  "ad_id": "ad_28",
  "campaign_id": "campaign_06",
  "ad_copy": "Bring four eligible phones and see whether your household qualifies for the advertised AT&T unlimited plan. Review th...",
  "cta": "Shop Now",
  "media_path": "media/att/bring-your-phone-still-1448495016928983.jpg",
  "ad_source": "campaign",
  "brand": "AT&T"
}
```

Row 2:
```json
{
  "ad_id": "ad_52",
  "campaign_id": "campaign_11",
  "ad_copy": "Discover the Calico Critters Red Roof Cozy Cottage\u2014your new home-sweet-home in Calico Village! \ud83c\udfe1\u2728",
  "cta": "Shop now",
  "media_path": "media/barnes-and-noble/calico-critters-cozy-cottage-1540755104503237.mp4",
  "ad_source": "campaign",
  "brand": "Barnes & Noble"
}
```


## `case_scopes.sqlite`

### Table `case_scopes`

**Row count:** 1239

**Columns:**

| Column | Type | Notes |
|--------|------|-------|
| `scope_id` | TEXT | **PK** NOT NULL |
| `case_id` | TEXT | |
| `country` | TEXT | NOT NULL |
| `region` | TEXT | |
| `audience` | TEXT | NOT NULL |
| `platform` | TEXT | NOT NULL |
| `channel` | TEXT | NOT NULL |
| `device` | TEXT | |
| `os` | TEXT | |
| `language` | TEXT | |
| `age_band` | TEXT | |
| `eligible` | INTEGER | |
| `max_spend_usd` | REAL | |

**Primary key(s):** `scope_id`

**Foreign keys (declared):** none

**Null / empty counts (non-zero only):**
- `case_id`: 45
- `eligible`: 45
- `language`: 2
- `max_spend_usd`: 593

**Distinct counts (ID-like columns):**
- `case_id`: 537
- `scope_id`: 1239

**Date / timestamp columns (min / max):**
- `max_spend_usd`: min=`0.0`, max=`160.0`

**Sample rows (1–2):**

Row 1:
```json
{
  "scope_id": "scope_01",
  "case_id": "case_10",
  "country": "KR",
  "region": "Seoul",
  "audience": "working professionals considering a foldable phone",
  "platform": "Facebook",
  "channel": "facebook_feed",
  "device": "mobile",
  "os": "iOS",
  "language": "ko-KR",
  "age_band": "25\u201344",
  "eligible": "0",
  "max_spend_usd": "NULL"
}
```

Row 2:
```json
{
  "scope_id": "scope_02",
  "case_id": "case_06",
  "country": "US",
  "region": "United States",
  "audience": "platform engineering leads",
  "platform": "Facebook",
  "channel": "facebook_feed",
  "device": "mobile",
  "os": "iOS",
  "language": "en-US",
  "age_band": "18+",
  "eligible": "1",
  "max_spend_usd": "74.0"
}
```


## `delivery_report.sqlite`

### Table `delivery_report`

**Row count:** 2155

**Columns:**

| Column | Type | Notes |
|--------|------|-------|
| `delivery_id` | TEXT | **PK** NOT NULL |
| `scope_id` | TEXT | NOT NULL |
| `delivery_date` | TEXT | NOT NULL |
| `impressions` | INTEGER | NOT NULL |
| `clicks` | INTEGER | NOT NULL |
| `interactions` | INTEGER | |
| `video_starts` | INTEGER | |
| `spend_usd` | REAL | NOT NULL |
| `ad_id` | TEXT | NOT NULL |

**Primary key(s):** `delivery_id`

**Foreign keys (declared):** none

**Null / empty counts (non-zero only):**
- `video_starts`: 1252

**Distinct counts (ID-like columns):**
- `ad_id`: 221
- `delivery_id`: 2155
- `scope_id`: 1236

**Date / timestamp columns (min / max):**
- `delivery_date`: min=`2025-02-18`, max=`2026-12-09`
- `spend_usd`: min=`36.0`, max=`4187.54`
- `video_starts`: min=`420`, max=`98644`

**Sample rows (1–2):**

Row 1:
```json
{
  "delivery_id": "delivery_01",
  "scope_id": "scope_110",
  "delivery_date": "2026-05-26",
  "impressions": "6400",
  "clicks": "168",
  "interactions": "245",
  "video_starts": "1040",
  "spend_usd": "72.0",
  "ad_id": "ad_13"
}
```

Row 2:
```json
{
  "delivery_id": "delivery_02",
  "scope_id": "scope_110",
  "delivery_date": "2026-05-26",
  "impressions": "6400",
  "clicks": "132",
  "interactions": "164",
  "video_starts": "NULL",
  "spend_usd": "72.0",
  "ad_id": "ad_12"
}
```


## `outcome_reports.sqlite`

### Table `outcome_reports`

**Row count:** 4571

**Columns:**

| Column | Type | Notes |
|--------|------|-------|
| `report_id` | TEXT | **PK** NOT NULL |
| `delivery_id` | TEXT | NOT NULL |
| `event` | TEXT | NOT NULL |
| `stage` | TEXT | NOT NULL |
| `count` | INTEGER | |
| `reported_on` | TEXT | NOT NULL |
| `settles_on` | TEXT | |
| `measurement_definition` | TEXT | |

**Primary key(s):** `report_id`

**Foreign keys (declared):** none

**Null / empty counts (non-zero only):**
- `count`: 62
- `measurement_definition`: 4049
- `settles_on`: 4509

**Distinct counts (ID-like columns):**
- `delivery_id`: 2155
- `report_id`: 4571

**Date / timestamp columns (min / max):**
- `reported_on`: min=`2025-02-19`, max=`2026-12-22`

**Sample rows (1–2):**

Row 1:
```json
{
  "report_id": "outcome-report_01",
  "delivery_id": "delivery_01",
  "event": "attributed_new_install",
  "stage": "funnel",
  "count": "25",
  "reported_on": "2026-05-29",
  "settles_on": "NULL",
  "measurement_definition": "NULL"
}
```

Row 2:
```json
{
  "report_id": "outcome-report_02",
  "delivery_id": "delivery_01",
  "event": "first_fulfilled_attributed_app_order",
  "stage": "outcome",
  "count": "12",
  "reported_on": "2026-05-29",
  "settles_on": "NULL",
  "measurement_definition": "NULL"
}
```


## `secondary_reports.sqlite`

### Table `secondary_reports`

**Row count:** 2193

**Columns:**

| Column | Type | Notes |
|--------|------|-------|
| `report_id` | TEXT | **PK** NOT NULL |
| `delivery_id` | TEXT | NOT NULL |
| `metric` | TEXT | NOT NULL |
| `numerator` | INTEGER | |
| `denominator` | INTEGER | |
| `window_days` | INTEGER | NOT NULL |
| `reported_on` | TEXT | NOT NULL |
| `settles_on` | TEXT | |

**Primary key(s):** `report_id`

**Foreign keys (declared):** none

**Null / empty counts (non-zero only):**
- `numerator`: 77
- `settles_on`: 2116

**Distinct counts (ID-like columns):**
- `delivery_id`: 2096
- `report_id`: 2193

**Date / timestamp columns (min / max):**
- `reported_on`: min=`2025-02-21`, max=`2026-12-25`
- `window_days`: min=`2`, max=`8`

**Sample rows (1–2):**

Row 1:
```json
{
  "report_id": "secondary-report_01",
  "delivery_id": "delivery_01",
  "metric": "seven_day_uninstall_rate",
  "numerator": "3",
  "denominator": "25",
  "window_days": "7",
  "reported_on": "2026-06-03",
  "settles_on": "NULL"
}
```

Row 2:
```json
{
  "report_id": "secondary-report_02",
  "delivery_id": "delivery_02",
  "metric": "seven_day_uninstall_rate",
  "numerator": "1",
  "denominator": "25",
  "window_days": "7",
  "reported_on": "2026-06-03",
  "settles_on": "NULL"
}
```


## `ad_limits.sqlite`

### Table `ad_limits`

**Row count:** 792

**Columns:**

| Column | Type | Notes |
|--------|------|-------|
| `limit_id` | TEXT | **PK** NOT NULL |
| `scope_id` | TEXT | NOT NULL |
| `ad_id` | TEXT | NOT NULL |
| `max_spend_usd` | REAL | |
| `remaining_capacity` | INTEGER | |
| `effective_on` | TEXT | NOT NULL |
| `reported_on` | TEXT | NOT NULL |
| `reason` | TEXT | NOT NULL |

**Primary key(s):** `limit_id`

**Foreign keys (declared):** none

**Null / empty counts (non-zero only):**
- `remaining_capacity`: 774

**Distinct counts (ID-like columns):**
- `ad_id`: 94
- `limit_id`: 792
- `scope_id`: 324

**Date / timestamp columns (min / max):**
- `max_spend_usd`: min=`0.0`, max=`160.0`
- `reported_on`: min=`2026-01-08`, max=`2026-12-17`

**Sample rows (1–2):**

Row 1:
```json
{
  "limit_id": "ad-limit_01",
  "scope_id": "scope_110",
  "ad_id": "ad_12",
  "max_spend_usd": "55.0",
  "remaining_capacity": "12",
  "effective_on": "2026-06-05",
  "reported_on": "2026-06-05",
  "reason": "Boston operations cleared up to $55 of additional spend for this placement and variant."
}
```

Row 2:
```json
{
  "limit_id": "ad-limit_02",
  "scope_id": "scope_114",
  "ad_id": "ad_71",
  "max_spend_usd": "0.0",
  "remaining_capacity": "NULL",
  "effective_on": "2026-05-10",
  "reported_on": "2026-05-10",
  "reason": "The creative names the other market's parlour."
}
```


## `ab_tests.sqlite`

### Table `ab_tests`

**Row count:** 210

**Columns:**

| Column | Type | Notes |
|--------|------|-------|
| `comparison_id` | TEXT | **PK** NOT NULL |
| `arm_id` | TEXT | **PK** NOT NULL |
| `delivery_id` | TEXT | **PK** NOT NULL |
| `assignment_method` | TEXT | NOT NULL |
| `changed_element` | TEXT | NOT NULL |
| `held_fixed` | TEXT | NOT NULL |
| `reported_on` | TEXT | NOT NULL |

**Primary key(s):** `comparison_id`, `arm_id`, `delivery_id`

**Foreign keys (declared):** none

**Null / empty counts:** none

**Distinct counts (ID-like columns):**
- `arm_id`: 2
- `comparison_id`: 98
- `delivery_id`: 210

**Date / timestamp columns (min / max):**
- `reported_on`: min=`2025-07-28`, max=`2026-12-17`

**Sample rows (1–2):**

Row 1:
```json
{
  "comparison_id": "ab-test_01",
  "arm_id": "arm_01",
  "delivery_id": "delivery_01",
  "assignment_method": "Arm A drew its control group at random from \u201cnew eligible iPhone customers\u201d. Starbucks ran this ad in Boston on 2026-...",
  "changed_element": "This is the Starbucks control in Boston. The caption opens with \u201cOn a tight break? Order in the Starbucks app and cho...",
  "held_fixed": "Both arms shared copy, CTA label, offer, audience, placement, delivery dates, and total arm spend. The Starbucks cont...",
  "reported_on": "2026-06-03"
}
```

Row 2:
```json
{
  "comparison_id": "ab-test_01",
  "arm_id": "arm_02",
  "delivery_id": "delivery_02",
  "assignment_method": "Arm B received a randomized share of \u201cnew eligible iPhone customers\u201d. Starbucks ran this ad in Boston on 2026-05-26.",
  "changed_element": "This is the Starbucks treatment in Boston. The caption opens with \u201cOn a tight break? Order in the Starbucks app and c...",
  "held_fixed": "Both arms shared copy, CTA label, offer, audience, placement, delivery dates, and total arm spend. The Starbucks trea...",
  "reported_on": "2026-06-03"
}
```


## `video_segment_metrics.sqlite`

### Table `video_segment_metrics`

**Row count:** 594

**Columns:**

| Column | Type | Notes |
|--------|------|-------|
| `segment_report_id` | TEXT | **PK** NOT NULL |
| `delivery_id` | TEXT | NOT NULL |
| `segment_start_ms` | INTEGER | NOT NULL |
| `segment_end_ms` | INTEGER | NOT NULL |
| `playbacks_at_start` | INTEGER | NOT NULL |
| `playbacks_at_end` | INTEGER | NOT NULL |
| `cta_clicks` | INTEGER | |
| `reported_on` | TEXT | NOT NULL |

**Primary key(s):** `segment_report_id`

**Foreign keys (declared):** none

**Null / empty counts:** none

**Distinct counts (ID-like columns):**
- `delivery_id`: 270
- `segment_report_id`: 594

**Date / timestamp columns (min / max):**
- `playbacks_at_end`: min=`134`, max=`16305`
- `playbacks_at_start`: min=`243`, max=`18648`
- `reported_on`: min=`2026-02-05`, max=`2026-12-12`
- `segment_end_ms`: min=`550`, max=`35800`
- `segment_start_ms`: min=`0`, max=`34610`

**Sample rows (1–2):**

Row 1:
```json
{
  "segment_report_id": "video-segment_01",
  "delivery_id": "delivery_03",
  "segment_start_ms": "0",
  "segment_end_ms": "3000",
  "playbacks_at_start": "1180",
  "playbacks_at_end": "690",
  "cta_clicks": "14",
  "reported_on": "2026-05-28"
}
```

Row 2:
```json
{
  "segment_report_id": "video-segment_02",
  "delivery_id": "delivery_03",
  "segment_start_ms": "3000",
  "segment_end_ms": "4000",
  "playbacks_at_start": "690",
  "playbacks_at_end": "580",
  "cta_clicks": "36",
  "reported_on": "2026-05-28"
}
```

## Cross-database ID column catalog

Columns sharing names across tables (for join planning; **verify overlap** below).

### `ad_id`

- `ads.sqlite.ads` — distinct=221, rows=221, samples=['ad_01', 'ad_02', 'ad_03']
- `delivery_report.sqlite.delivery_report` — distinct=221, rows=2155, samples=['ad_01', 'ad_02', 'ad_03']
- `ad_limits.sqlite.ad_limits` — distinct=94, rows=792, samples=['ad_01', 'ad_05', 'ad_09']

### `arm_id`

- `ab_tests.sqlite.ab_tests` — distinct=2, rows=210, samples=['arm_01', 'arm_02']

### `campaign_id`

- `ads.sqlite.ads` — distinct=30, rows=221, samples=['campaign_01', 'campaign_02', 'campaign_03']

### `case_id`

- `case_scopes.sqlite.case_scopes` — distinct=537, rows=1239, samples=[None, 'case_01', 'case_02']

### `comparison_id`

- `ab_tests.sqlite.ab_tests` — distinct=98, rows=210, samples=['ab-test_01', 'ab-test_107', 'ab-test_112']

### `delivery_id`

- `delivery_report.sqlite.delivery_report` — distinct=2155, rows=2155, samples=['delivery_01', 'delivery_02', 'delivery_03']
- `outcome_reports.sqlite.outcome_reports` — distinct=2155, rows=4571, samples=['delivery_01', 'delivery_02', 'delivery_03']
- `secondary_reports.sqlite.secondary_reports` — distinct=2096, rows=2193, samples=['delivery_01', 'delivery_02', 'delivery_03']
- `ab_tests.sqlite.ab_tests` — distinct=210, rows=210, samples=['delivery_01', 'delivery_02', 'delivery_1531']
- `video_segment_metrics.sqlite.video_segment_metrics` — distinct=270, rows=594, samples=['delivery_03', 'delivery_103', 'delivery_104']

### `limit_id`

- `ad_limits.sqlite.ad_limits` — distinct=792, rows=792, samples=['ad-limit_01', 'ad-limit_02', 'ad-limit_03']

### `report_id`

- `outcome_reports.sqlite.outcome_reports` — distinct=4571, rows=4571, samples=['outcome-report_01', 'outcome-report_02', 'outcome-report_03']
- `secondary_reports.sqlite.secondary_reports` — distinct=2193, rows=2193, samples=['secondary-report_01', 'secondary-report_02', 'secondary-report_03']

### `scope_id`

- `case_scopes.sqlite.case_scopes` — distinct=1239, rows=1239, samples=['scope_01', 'scope_02', 'scope_03']
- `delivery_report.sqlite.delivery_report` — distinct=1236, rows=2155, samples=['scope_01', 'scope_02', 'scope_03']
- `ad_limits.sqlite.ad_limits` — distinct=324, rows=792, samples=['scope_1006', 'scope_1007', 'scope_1008']

### `segment_report_id`

- `video_segment_metrics.sqlite.video_segment_metrics` — distinct=594, rows=594, samples=['video-segment_01', 'video-segment_02', 'video-segment_03']

## Cross-database join probes (value overlap)

For each pair of tables sharing a column name: count of distinct values in both, only in left, only in right. `likely_join` means full subset match both ways (same ID universe in sample tables).

| Column | Left | Right | Overlap | Only left | Only right | Notes |
|--------|------|-------|---------|-----------|------------|-------|
| `ad_id` | `ads.sqlite.ads` | `ad_limits.sqlite.ad_limits` | 94 | 127 | 0 | partial overlap |
| `ad_id` | `ads.sqlite.ads` | `delivery_report.sqlite.delivery_report` | 221 | 0 | 0 | full overlap |
| `ad_id` | `delivery_report.sqlite.delivery_report` | `ad_limits.sqlite.ad_limits` | 94 | 127 | 0 | partial overlap |
| `delivery_id` | `ab_tests.sqlite.ab_tests` | `video_segment_metrics.sqlite.video_segment_metrics` | 40 | 170 | 230 | partial overlap |
| `delivery_id` | `delivery_report.sqlite.delivery_report` | `ab_tests.sqlite.ab_tests` | 210 | 1945 | 0 | partial overlap |
| `delivery_id` | `delivery_report.sqlite.delivery_report` | `outcome_reports.sqlite.outcome_reports` | 2155 | 0 | 0 | full overlap |
| `delivery_id` | `delivery_report.sqlite.delivery_report` | `secondary_reports.sqlite.secondary_reports` | 2096 | 59 | 0 | partial overlap |
| `delivery_id` | `delivery_report.sqlite.delivery_report` | `video_segment_metrics.sqlite.video_segment_metrics` | 270 | 1885 | 0 | partial overlap |
| `delivery_id` | `outcome_reports.sqlite.outcome_reports` | `ab_tests.sqlite.ab_tests` | 210 | 1945 | 0 | partial overlap |
| `delivery_id` | `outcome_reports.sqlite.outcome_reports` | `secondary_reports.sqlite.secondary_reports` | 2096 | 59 | 0 | partial overlap |
| `delivery_id` | `outcome_reports.sqlite.outcome_reports` | `video_segment_metrics.sqlite.video_segment_metrics` | 270 | 1885 | 0 | partial overlap |
| `delivery_id` | `secondary_reports.sqlite.secondary_reports` | `ab_tests.sqlite.ab_tests` | 210 | 1886 | 0 | partial overlap |
| `delivery_id` | `secondary_reports.sqlite.secondary_reports` | `video_segment_metrics.sqlite.video_segment_metrics` | 270 | 1826 | 0 | partial overlap |
| `report_id` | `outcome_reports.sqlite.outcome_reports` | `secondary_reports.sqlite.secondary_reports` | 0 | 4571 | 2193 | **no overlap — IDs not interchangeable** |
| `scope_id` | `case_scopes.sqlite.case_scopes` | `ad_limits.sqlite.ad_limits` | 324 | 915 | 0 | partial overlap |
| `scope_id` | `case_scopes.sqlite.case_scopes` | `delivery_report.sqlite.delivery_report` | 1236 | 3 | 0 | partial overlap |
| `scope_id` | `delivery_report.sqlite.delivery_report` | `ad_limits.sqlite.ad_limits` | 324 | 912 | 0 | partial overlap |

## Logical join keys (inferred)

No SQLite `FOREIGN KEY` constraints are declared in any database; joins are **logical** only. Verified overlap counts are in the probe table above.

### Star schema around `delivery_report`

`delivery_report` is the central fact table (2,155 rows; PK `delivery_id`).

| Join | Cardinality / overlap | Notes |
|------|------------------------|-------|
| `delivery_report.scope_id` → `case_scopes.scope_id` | 1,236 / 1,239 scopes in delivery; 3 scopes only in `case_scopes` | Tie case eligibility, channel, audience, `max_spend_usd` at scope level |
| `delivery_report.ad_id` → `ads.ad_id` | 221/221 full match | Creative copy, brand, `campaign_id`, media |
| `outcome_reports.delivery_id` → `delivery_report.delivery_id` | 2,155/2,155 full match | ~2.1 outcome rows per delivery (multiple `event`/`stage`) |
| `secondary_reports.delivery_id` → `delivery_report.delivery_id` | 2,096/2,155; **59** deliveries lack secondary rows | Rate metrics with `window_days`; prefix `secondary-report_*` |
| `ab_tests.delivery_id` → `delivery_report.delivery_id` | **210** deliveries (subset) | Composite PK `(comparison_id, arm_id, delivery_id)`; pairs arms via shared `comparison_id` |
| `video_segment_metrics.delivery_id` → `delivery_report.delivery_id` | **270** deliveries (subset) | Multiple segment rows per video delivery |
| `ad_limits.(scope_id, ad_id)` → delivery dimensions | 324 scopes, 94 ads (subsets) | Many-to-many caps on scope×ad; not every delivery has a limit row |

### Case-level grain

- `case_scopes.case_id` → groups many `scope_id` rows (537 distinct cases, 1,239 scopes).
- **45** rows have `case_id`, `eligible`, and related fields NULL (still have `scope_id`).
- Allocation logic should use `eligible`, `max_spend_usd`, and channel/geo columns on `case_scopes`.

### IDs that must **not** be conflated

| Column | Issue |
|--------|--------|
| `report_id` in `outcome_reports` vs `secondary_reports` | **Zero overlap** — namespaces `outcome-report_*` vs `secondary-report_*`; never join on `report_id` across these tables |
| `delivery_id` universes | Outcomes cover all deliveries; secondary (2,096), A/B (210), and video segments (270) are **strict subsets** |
| `campaign_id` | Only in `ads`; reach campaigns via `delivery_report` → `ads` |
| `comparison_id` | Only in `ab_tests`; links experiment arms, not scopes or cases directly |

### Suggested join path for scored requests

```mermaid
flowchart LR
  CS[case_scopes] -->|scope_id| DR[delivery_report]
  ADS[ads] -->|ad_id| DR
  DR -->|delivery_id| OR[outcome_reports]
  DR -->|delivery_id| SR[secondary_reports]
  DR -->|delivery_id| AB[ab_tests]
  DR -->|delivery_id| VS[video_segment_metrics]
  CS -->|scope_id| AL[ad_limits]
  ADS -->|ad_id| AL
```

### Time fields for `as_of` filtering

Use `reported_on` / `settles_on` on outcome and secondary reports, `delivery_date` on deliveries, `effective_on` on ad limits, and `reported_on` on A/B and video metrics. Ranges are tabulated per table above; apply cutoff before trusting unsettled or future-dated rows.


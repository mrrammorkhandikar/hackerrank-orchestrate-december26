# Token Usage and Cost Analysis — Final Submission Candidate

**Generated (UTC):** 2026-12-13T10:10:00Z  
**Corresponds to submitted predictions:** Phase 6D.1 semantic candidate promoted from `code/dev_outputs/phase6d1_semantic_candidate/output_candidate.csv`  
**Model (historical live run):** `gemini` / `gemini-3.5-flash-lite`

Cost estimation uses PRICING_CATALOG entries with an explicit source and date. If a model has no catalog entry and the provider did not report cost, cost is marked unknown and hard spending caps cannot be treated as reliable.

## Honest routing and provenance (do not double-count)

| Layer | Cases | Paid Gemini calls | Notes |
|-------|------:|------------------:|-------|
| Phase 6D hybrid `live_run_v2` (original) | 500 | **263** successful | 125 AI-assisted + 375 deterministic |
| Phase 6D.1 semantic corrections | 31 regenerated | **0** | Deterministic re-pipeline; financial fields locked from hybrid |
| Retained hybrid rows after 6D.1 | 469 | (historical only) | **Not** all AI-authored — see counts below |
| This evaluator pass | 500 | **0** | Independent checks only |

### Final submitted case mix

| Category | Count |
|----------|------:|
| Original AI-assisted cases | 125 |
| AI-assisted cases replaced during Phase 6D.1 | 31 |
| Retained AI-assisted cases (verbatim hybrid creative/rationale) | **94** |
| Original deterministic cases | 375 |
| Final deterministic cases (375 original + 31 regen) | **406** |
| Total scored cases | **500** |

Phase 6C development pilot spend (≈ $0.049) is **not** included and remains under `code/dev_outputs/phase6c_pilot/`.

## Agent — historical paid ledger (Phase 6D `live_run_v2`)

Sole paid-provider ledger for the submission. Phase 6D.1 added no new provider calls.

- **Request count:** 500
- **Model calls (fresh, non-cache):** 263
- **Input tokens:** 564524
- **Output tokens:** 100901
- **Total tokens:** 665425
- **Cached responses:** 390 (includes deterministic fallback cache hits + 15 Gemini cache hits)
- **Failed/retried events:** 0
- **Average tokens per request:** 1330.85
- **Estimated total cost (USD, pricing catalog):** 0.4216097
- **SpendGuard settled cost (USD):** 0.4038531
- **Estimated cost per request (USD):** 0.0008432194

### Per-model breakdown (historical)

| Provider:Model | Calls | In | Out | Total | Cache hits | Cost USD | Sources |
|----------------|-------|----|-----|-------|------------|----------|---------|
| deterministic_fallback:deterministic | 0 | 0 | 0 | 0 | 375 | None | none |
| gemini:gemini-3.5-flash-lite | 263 | 564524 | 100901 | 665425 | 15 | 0.4216097000000001 | none, provider_reported |

### Estimated vs SpendGuard reconciliation

| Measure | USD | Source |
|---------|----:|--------|
| Usage-report estimated expenditure | ≈ 0.4216 | Catalog rates × reported tokens (`PRICING_CATALOG`) |
| SpendGuard settled / reserved cost | ≈ 0.4039 | Runtime `spend_guard.json` (`cost_used_usd`) |
| Difference | ≈ 0.0178 | Not fully attributable to a single ledger line item |

Honest note: the catalog estimate and SpendGuard counter are computed on related but not identical paths (catalog post-hoc estimate vs runtime reservation/settlement bookkeeping). No evidence of double-counted paid calls. Treat **263** successful Gemini calls and the token totals above as authoritative for provider usage; treat the two USD figures as separately measured.

## Agent — Phase 6D.1 regeneration pass

- **Request count (regen):** 31 deterministic case re-runs + merge of 469 retained hybrid rows
- **Model calls (fresh, non-cache):** 0
- **Input / output / total tokens:** 0 / 0 / 0
- **Estimated total cost (USD):** 0.0
- **`MARKETING_AI_ALLOW_PAID`:** 0

## Evaluator — final candidate pass

- **Request count:** 500
- **Model calls (fresh, non-cache):** 0
- **Input / output / total tokens:** 0 / 0 / 0
- **Estimated total cost (USD):** 0.0

## Overall totals for submission accounting

- **Historical paid model calls (do not re-sum with zeros):** 263
- **Historical total tokens:** 665425
- **Historical estimated cost (USD):** ≈ 0.4216
- **Phase 6D.1 + evaluator incremental paid calls:** 0
- **Combined incremental cost after hybrid ledger:** 0.0

Preserved hybrid usage copy (when packaged): `evaluation/hybrid_preserved_usage_report.md`.

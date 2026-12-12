# Token Usage and Cost Analysis

**Generated (UTC):** 2026-12-12T18:45:23.671840+00:00

**Corresponds to submitted predictions:** root `output.csv` from Phase 6D targeted hybrid run `live_run_v2` (`gemini` / `gemini-3.5-flash-lite`, financial lock on).

Development pilot usage (Phase 6C 12-case pilot ≈ $0.049) is **not** included below and remains under `code/dev_outputs/phase6c_pilot/`.

Cost estimation uses PRICING_CATALOG entries with an explicit source and date. If a model has no catalog entry and the provider did not report cost, cost is marked unknown and hard spending caps cannot be treated as reliable.

## Agent — phase6d_hybrid_v2

- **Request count:** 500
- **Model calls (fresh, non-cache):** 263
- **Input tokens:** 564524
- **Output tokens:** 100901
- **Total tokens:** 665425
- **Cached responses:** 390
- **Failed/retried events:** 0
- **Average tokens per request:** 1330.85
- **Estimated total cost (USD):** 0.4216097
- **Estimated cost per request (USD):** 0.0008432194

### Per-model breakdown

| Provider:Model | Calls | In | Out | Total | Cache hits | Cost USD | Sources |
|----------------|-------|----|-----|-------|------------|----------|---------|
| deterministic_fallback:deterministic | 0 | 0 | 0 | 0 | 375 | None | none |
| gemini:gemini-3.5-flash-lite | 263 | 564524 | 100901 | 665425 | 15 | 0.4216097000000001 | none, provider_reported |

## Evaluator — phase6d_hybrid_v2-evaluator

- **Request count:** 500
- **Model calls (fresh, non-cache):** 0
- **Input tokens:** 0
- **Output tokens:** 0
- **Total tokens:** 0
- **Cached responses:** 0
- **Failed/retried events:** 0
- **Average tokens per request:** 0.0
- **Estimated total cost (USD):** 0.0
- **Estimated cost per request (USD):** 0.0

_No model events recorded (deterministic-only runs report zero model calls)._

## Overall totals

- **Combined model calls:** 263
- **Combined total tokens:** 665425
- **Combined estimated cost (USD):** 0.4216097


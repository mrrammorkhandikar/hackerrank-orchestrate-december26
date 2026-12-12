# Phase 6C — Live Pilot Report

**Status:** **STOPPED after authorized smoke attempt** — authorized model cannot generate for this API key.  
**12-case live pilot:** **NOT EXECUTED** (no silent model substitution).

---

## 1. Redacted security audit (re-verified before live run)

| Check | Result |
|-------|--------|
| `.env` ignored / untracked | Pass |
| `.env.example` empty placeholders | Pass (`GOOGLE_API_KEY` / `OPENAI_API_KEY` value length 0) |
| Local credentials present | Pass (presence only; values not printed) |
| `MARKETING_AI_ALLOW_PAID` on disk before run | `0` (process set `1` only for authorized runner) |
| Root `output.csv` vs baseline hash | Identical before and after (`1EC15E7B5B0706D1…`); **unchanged** |
| Old key from `7d0ddce` | User confirmed **revoked** |
| Historical exposure in git | Still in history at `7d0ddce` (no rewrite) |

---

## 2. Provider / model readiness

| Item | Result |
|------|--------|
| SDK | `google-genai` installed |
| `models.get(gemini-2.5-flash-lite)` | Returned success (`models/gemini-2.5-flash-lite`) |
| Actual `generate_content` with image | **404 NOT_FOUND** for new users |
| Provider message | Use **`models/gemini-3.5-flash-lite`** instead |
| Silent substitution | **Refused** (per authorization rules) |

### Pricing (catalog; official page 2026-12-12)

| Model | Input / 1M | Output / 1M | Enforceable cost cap? |
|-------|------------|-------------|------------------------|
| `gemini-2.5-flash-lite` (authorized) | $0.10 | $0.40 | Yes in catalog, but **not generatable** on this key |
| `gemini-3.5-flash-lite` (vendor recommendation) | $0.30 | $2.50 | Yes in catalog; **not authorized yet** |

Source: https://ai.google.dev/gemini-api/docs/pricing

---

## 3. Automated tests

```text
py -m unittest discover -s code/tests -q
Ran 168 tests in ~8.1s
OK
```

---

## 4. Smoke test (attempted under shared budget)

| Field | Value |
|-------|-------|
| Image | `ad_28` / `bring-your-phone-still-1448495016928983.jpg` (**31,201 bytes** read locally) |
| Model requested | `gemini-2.5-flash-lite` |
| Result | **FAIL** — 404 model not available to new users |
| Live structured JSON | Not obtained |
| Provider token usage | Not obtained (call failed) |
| SpendGuard after attempt | `model_calls_used=1`, `cost_used_usd=0.0` (failed attempt counted toward call budget; no billable tokens) |
| Shared limits remaining | 79 calls / $5.00 |

Raw artifact: `code/dev_outputs/phase6c_pilot/live_run/smoke_report.json`

---

## 5–10. Pilot execution, baseline comparison, visual review

**Not run.** Stopped immediately after smoke authentication/availability failure for the authorized model.

No AI-enhanced plans were produced. No fabricated observations or usage stats.

---

## 11. Financial / packaging safeguards observed

- Root `output.csv` **not** overwritten  
- Deterministic baseline under `code/dev_outputs/phase6c_baseline_deterministic/` **unchanged**  
- No final submission archives / no HackerRank upload / no git commit  

---

## 12. Estimated 500-case hybrid cost (provisional)

Cannot be grounded in successful live usage yet. Using catalog rates only:

If later authorized for `gemini-3.5-flash-lite` with similar per-case call shape (~interpret + synthesize + multimodal assets, with caching):

- Rough call band: ~150–400 live calls depending on unique media + cache hits  
- Rough spend band at $0.30/$2.50 per 1M tokens: **well under $5 for a targeted hybrid**, but **re-estimate after a successful 12-case pilot**

This section must be revised with measured tokens after a successful pilot.

---

## 13. Recommended next configuration

**Do not proceed with `gemini-2.5-flash-lite` on this key.**

Request explicit re-authorization for:

- Provider: `gemini`  
- Model: **`gemini-3.5-flash-lite`** (vendor-required replacement for new users)  
- Max calls: **79 remaining** of the original 80 (or reset to 80 if you prefer a fresh budget)  
- Max estimated spend: **$5 USD**  
- Concurrency: 1; retries: 2  

Optional cheaper alternative already in catalog (also requires authorization): `gemini-3.1-flash-lite` ($0.25 / $1.50) — only if you prefer it over Google’s stated replacement.

---

## Stop reason (for ChatGPT review)

Authorized model `gemini-2.5-flash-lite` is listed by `models.get` but **rejected at generation** with:

> This model … is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite …

Pilot aborted; no model substitution; baseline and root outputs preserved.

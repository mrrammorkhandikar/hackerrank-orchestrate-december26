# Phase 6C — Live Pilot Report

**Status:** Live smoke + 12-case pilot **executed** on `gemini-3.5-flash-lite` (authorized).  
**First-pass pilot:** 11/12 succeeded (`case_300` failed once).  
**`case_300` retry under remaining shared budget:** succeeded.  
**Complete merged pilot CSV:** `code/dev_outputs/phase6c_pilot/live_run/output_pilot_complete.csv`

---

## 1. Redacted security audit

| Check | Result |
|-------|--------|
| `.env` ignored / untracked | Pass |
| `.env.example` empty API key placeholders | Pass |
| Credentials present locally | Pass (values not printed) |
| `MARKETING_AI_ALLOW_PAID` on disk | `0` (process override only for authorized runner) |
| Trace secret-pattern scan (`AIza…` / `sk-…`) | **0 hits** across pilot traces |
| Root `output.csv` vs pre-run hash | **Unchanged** |
| Deterministic baseline hash | **Unchanged** |
| Historical key from `7d0ddce` | User confirmed revoked |

---

## 2. Selected provider / model / pricing

| Item | Value |
|------|-------|
| Provider | `gemini` |
| Model | **`gemini-3.5-flash-lite`** (no silent substitution) |
| `models.get` | Available (`models/gemini-3.5-flash-lite`) |
| Pricing source | https://ai.google.dev/gemini-api/docs/pricing |
| Pricing as-of | 2026-12-12 |
| Paid rates used | **$0.30 / 1M input**, **$2.50 / 1M output** |
| Conservative pre-request reserve | 48,000 input + 1,024 output tokens / call |
| Output bound | `max_output_tokens=1024` |

Prior authorized attempt on `gemini-2.5-flash-lite` failed for new users (404). This run used the authorized replacement only.

---

## 3. Pilot case IDs

`case_85`, `case_88`, `case_121`, `case_192`, `case_297`, `case_300`, `case_407`, `case_477`, `case_520`, `case_539`, `case_553`, `case_640`

---

## 4. Smoke test (genuine multimodal)

| Field | Result |
|-------|--------|
| Image | `ad_28` → `dataset/media/att/bring-your-phone-still-1448495016928983.jpg` |
| Local bytes read | **31,201** |
| Bytes supplied to Gemini | Yes (`Part.from_bytes`) |
| Mode | **live** / provider `gemini` / model `gemini-3.5-flash-lite` |
| Structured JSON | Yes |
| Provider tokens | input/output reported (`usage_source=provider_reported`) |
| Estimated cost | **$0.001261** |
| Elapsed | ~2.46 s |
| Cache | Forced off for smoke (genuine call) |

### Visual verification (smoke image vs model JSON)

Independent inspection of the supplied AT&T creative confirms:

- Verified: AT&T branding; “unlimited starting at $25 mo per line for 4 lines”; four hands holding differently colored phones; disclaimer about network slowing / taxes & fees.
- Appropriately uncertain: phone model guess (“Pixel”) kept under `uncertain_interpretations` (not treated as hard fact).

Artifact: `live_run/smoke_structured.json`

---

## 5. 12-case live pilot execution

| Metric | Value |
|--------|-------|
| Shared SpendGuard | Smoke + pilot + retries (single authorized budget) |
| Caps | 80 calls / $5 / concurrency 1 / retries 2 |
| First-pass successes | **11 / 12** |
| First-pass failure | `case_300` (error not persisted in batch summary; **not** auth/model-unavailable) |
| `case_300` retry | **Success** under remaining budget (+3 successful calls, +~$0.0036) |
| Trace redaction issues | None |
| Provider fallback to deterministic | None (`provider_mode_note=null`) |
| Pilot wall time (first pass) | ~88.5 s |
| `case_300` retry wall time | ~6.8 s |

### Measured usage (actual)

| Scope | Successful model calls | Input tokens | Output tokens | Est. cost USD | SpendGuard call slots |
|-------|------------------------|--------------|---------------|---------------|------------------------|
| Through first-pass (incl. smoke; cumulative to `case_640`) | 34 | 63,579 | 10,609 | **0.045596** | 49 |
| + `case_300` retry | +3 | +4,841 | +876 | +0.003642 | +3 |
| **Total authorized run** | **37** | **68,420** | **11,485** | **≈0.04924** | **52** |

Notes:

- SpendGuard call slots (52) exceed successful calls (37) because failed/retry attempts consume the call budget.
- Per-case trace token fields are **cumulative** on the shared tracker; do not sum trace files. Use final cumulative + retry deltas above.
- Actual spend ≪ $5; actual successful calls ≪ 80.
- Observed live input sizes (~1–9k tokens/call) stayed well under the 48k conservative reserve.

Outputs:

- `live_run/output_pilot.csv` (11 rows from first pass)
- `live_run/output_case_300_retry.csv`
- `live_run/output_pilot_complete.csv` (**12 rows**, merged for evaluation)
- Traces under `live_run/traces/` (12 after retry)

---

## 6. Deterministic baseline vs AI-enhanced (12 cases)

Baseline: `code/dev_outputs/phase6c_baseline_deterministic/output.csv`

| Dimension | Result |
|-----------|--------|
| Allocations (`ad_id`, `scope_id`, `allocation_usd`) | **Identical on all 12** |
| `unallocated_budget_usd` | **Identical on all 12** |
| `decision_metrics_json` | **Identical on all 12** |
| Rationale text | Changed on **all 12** (AI synthesis) |
| Creative recommendations | Changed on **5** (`case_192`, `case_300`, `case_407`, `case_553`, `case_640`) |
| Comparisons JSON | Changed on **7** (mostly added `proposed` tests or expanded narrative; analyzed arm economics retained where present) |

### Independent financial / eligibility checks

Using `evaluation/independent_checks.py` + `EvidenceStore`:

| Check | Result |
|-------|--------|
| Budget identity | **0 hard errors / 12** |
| Scope/ad eligibility | **0 hard errors / 12** |
| Metrics hard mismatches | **0 / 12** |
| Metrics soft notes | Some “missing agent metric row …@” soft notes (empty scope key edge in checker input); not treated as allocation failures |

**Conclusion:** Live AI did **not** change scored financial allocations vs the deterministic baseline on this pilot set. Improvements are concentrated in rationale / creative wording / proposed-test completeness.

---

## 7. Visual / creative findings

- Smoke multimodal path verified with real image bytes and accurate structured observations.
- Pilot traces mark creative inspection `method=multimodal` with asset cache hits across cases.
- No heuristic “definitely / proves / I see” unsupported claim patterns in creative reasons.
- Phone-model speculation in smoke stayed in `uncertain_interpretations` (correct handling).
- Video-heavy scoring improvements were **not** demonstrated as allocation changes; OpenCV frame path remains available (FFmpeg unavailable in this environment).

---

## 8. Hallucinations / failures

| Issue | Detail |
|-------|--------|
| `case_300` first-pass failure | Transient (succeeded on retry). Exact first error string was not stored by the batch summary writer — **process gap** to fix later (persist `CaseRunResult.error`). |
| Over-redaction bug in orchestration dump | Early `_redact()` incorrectly masked `*_tokens` keys; fixed in runner. Recovered tokens from traces / retry JSON. |
| Comparison JSON additions | Some cases gained `status=proposed` entries where baseline was `[]`. Useful for question coverage; not a financial mutation. |
| Fabricated live success | None — mode=`live`, provider-reported tokens present. |

---

## 9. Financial constraint violations

**None detected** on the 12 completed plans (budget identity + eligibility hard checks clean; allocations match baseline).

---

## 10. Automated tests

```text
py -m unittest discover -s code/tests -q
Ran 168 tests in ~7.5s
OK
```

---

## 11. Estimated cost of a targeted 500-case hybrid run

Grounded in this pilot’s measured averages (≈37 successful calls / 12 cases ≈ **3.1 calls/case**; ≈ **$0.0041/case**):

| Estimate | Low (more cache) | Mid (like pilot) | High (less cache / more media) |
|----------|------------------|------------------|--------------------------------|
| Successful model calls | ~1,200 | ~1,550 | ~2,500 |
| Estimated API $ (`gemini-3.5-flash-lite`) | ~$1.5 | ~$2.1 | ~$4–6 |
| Wall time @ concurrency 1 | ~1–2 h | ~2–3 h | ~4+ h |

Caveats: pilot campaigns ≠ full 500 mix; video-heavy cases can raise tokens; SpendGuard retries add call slots beyond successful calls. **Do not run full 500 live yet** without a separate authorization and a hardened error-persistence pass.

---

## 12. Recommended final configuration

Based on **demonstrated** results (not wishful scoring):

1. **Keep deterministic allocation/metrics engine as source of truth** for scored money fields (AI did not beat it on this pilot).
2. Use live Gemini **optionally** for:
   - creative observation notes
   - rationale clarity
   - proposed-test completeness  
   with locked financial fields (already enforced by synthesis locks).
3. Production live settings if authorized later:
   - Model: **`gemini-3.5-flash-lite`**
   - Concurrency: **1–2**
   - Retries: **2**
   - Hard caps: SpendGuard + catalog pricing (refuse unknown-price models)
   - Multimodal: on for image/video stills; cache timeless observations
4. For HackerRank scored submission under uncertainty: prefer the **validated deterministic 500-case baseline** unless a future hybrid run shows allocation-quality gains on a larger sample.

---

## 13. Remaining limitations

- Shared usage tracker makes per-case trace totals cumulative (reporting footgun).
- First failure errors not always persisted to disk.
- FFmpeg unavailable → video relies on OpenCV stills (no audio claims).
- Soft metric-check notes need cleaner funded-key construction.
- Pilot N=12 is too small to claim broad quality gains beyond rationale/creative text.
- No full 500-case live hybrid executed.

---

## Artifacts index

| Path | Role |
|------|------|
| `code/dev_outputs/phase6c_pilot/live_run/smoke_structured.json` | Smoke structured vision JSON |
| `code/dev_outputs/phase6c_pilot/live_run/live_pilot_orchestration.json` | Smoke+pilot orchestration summary |
| `code/dev_outputs/phase6c_pilot/live_run/output_pilot_complete.csv` | 12-case AI plans |
| `code/dev_outputs/phase6c_pilot/live_run/compare_vs_baseline_complete.json` | Baseline diff flags |
| `code/dev_outputs/phase6c_pilot/live_run/independent_finance_checks.json` | Independent checks |
| `code/dev_outputs/phase6c_pilot/live_run/quality_review.json` | Creative/rationale review |
| `code/dev_outputs/phase6c_baseline_deterministic/` | Untouched baseline |

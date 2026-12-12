# Phase 6D — Final Targeted Hybrid Execution Report

**Status:** Complete — hybrid candidate **selected** after independent validation.  
**Stop point:** Final execution/validation ready for ChatGPT review before Phase 6E packaging.  
**No ZIP archives created. No HackerRank upload.**

---

## 1. Preflight results

| Check | Result |
|-------|--------|
| Deterministic baseline preserved | Pass — `code/dev_outputs/phase6c_baseline_deterministic/` unchanged (`output.csv` SHA256 `1ec15e7b…acc6`, 500 traces) |
| Root vs baseline before hybrid | Match |
| Automated tests | **182** OK |
| Sample allocation regression | **37/37** semantic matches |
| Provider readiness | Credentials present; `gemini-3.5-flash-lite` `models.get` OK |
| Pricing catalog | Paid rates $0.30 / 1M input, $2.50 / 1M output (as-of 2026-12-12) |
| Credential security | `.env` ignored; `.env.example` empty key placeholders; ALLOW_PAID disk default `0` |
| Routing estimate | **125 AI / 375 deterministic**; est. ~$0.51; fits $10 / 3000 caps |
| Live smoke (v1 attempt) | Pass (counted toward authorized budget) |

Authorized limits honored: provider `gemini`, model **`gemini-3.5-flash-lite`** (no silent substitution), max $10, max 3000 attempts, concurrency capped at **1** for Free-Tier RPM, retries 2, window ≪ 4h.

---

## 2. Runtime accounting fixes

Implemented before final selected run:

1. Per-case usage attribution via thread-local `case_id` stamping (`marketing/ai/usage.py`)
2. Concurrent cases cannot steal tokens/calls across case IDs
3. Failed attempts persisted (redacted) in usage events + `usage_ledger.json`
4. Retry history stored on checkpoints
5. Checkpoint resume restores ledger history; completed cases not double-counted
6. SpendGuard counters persist to `spend_guard.json` across interruption/resume
7. Resumed successes skip re-pipeline and do not re-append ledger events
8. Failed requests consume SpendGuard call slots
9. `usage_source` distinguishes `provider_reported` vs `estimated` vs `none`
10. Conservative 48k/1k token pre-request reservation retained

**Regression:** `code/tests/test_phase6d_accounting_and_routing.py`

**Bug fixed mid-phase:** treating provider `RESOURCE_EXHAUSTED` (rate limit) as a global SpendGuard kill via substring `"exhausted"`. Fixed to only disable live on true spend-cap errors; added 4.5s live pacing + extended 429 backoff.

---

## 3. Final routing strategy

- Module: `marketing/routing.py` (`phase6d-targeted-v1`)
- Feature-based (question + asset signals); **no hardcoded case IDs**
- AI for: image, video opening/playback, creative redesign, language, peer creative, experiment design, complex NL constraints, evidence-grounded synthesis
- Deterministic for straightforward financial allocation
- Financial lock: AI interpretation recorded but **not applied** to allocations/metrics

**Actual counts (selected run):**

| Path | Cases |
|------|------:|
| AI-routed | 125 |
| Deterministic | 375 |
| Live AI effective | **125 / 125** |
| Error/budget fallbacks | **0** |

---

## 4. Selected run measurements (`live_run_v2`)

| Metric | Value |
|--------|------:|
| Successful model calls | **263** |
| Total attempted calls (SpendGuard slots) | **263** |
| Failed attempts | **0** |
| Input tokens | **564,524** |
| Output tokens | **100,901** |
| Total tokens | **665,425** |
| Estimated expenditure (USD) | **≈ 0.4216** |
| SpendGuard settled cost (USD) | ≈ 0.4039 |
| Cache hits (tracker) | 390 (includes deterministic fallback cache + 15 Gemini cache hits) |
| Wall runtime | **1181.5 s (~19.7 min)** |
| Concurrency | 1 |
| Min live interval | 4.5 s |

Pilot (Phase 6C) spend ≈ $0.049 is **separate** and not mixed into the submission usage report.

---

## 5. Baseline vs hybrid comparison

Preserved baseline SHA256: `1ec15e7b5b0706d1509755c973dce121a0482e88f4de6ddc63869ef68cd1acc6`  
Selected hybrid SHA256: `cfc14948a7e6c4d4bf6195a89c7a36b6eb370fddf36d152dcfe530772c2bd8a8`

| Field | Changed cases |
|-------|--------------:|
| Allocations | **0** |
| Unallocated budget | **0** |
| Decision metrics | **0** |
| Rationale | **124** |
| Creative recommendations | **56** |
| Comparisons | **0** |
| Eligibility / secondary hard violations | **0** |

---

## 6. Independent evaluation results

Evaluator: `code/evaluation/main.py` on hybrid candidate.

| Dimension | Distribution |
|-----------|--------------|
| Overall | **500 PASS / 0 FAIL** |
| Evidence | 500 PASS |
| Reasoning | 500 PASS |
| Decision | 500 PASS |
| Hard financial violations | **0** |

Evaluator limitations corrected: empty/malformed funded keys are hard failures; missing required metrics hard-fail; independent metric checker no longer emits hollow `@` soft notes.

---

## 7. Detailed quality audit

`quality_audit_30plus.json` — **30** diverse cases (image/video/peer/experiment/language/deterministic/creative-changed).

| Check | Result |
|-------|--------|
| Allocations locked vs baseline | Pass (30/30) |
| Metrics locked vs baseline | Pass (30/30) |
| Media paths existence sampled | Recorded per case |
| Live AI on AI-routed audited cases | Present where routed |
| Longer text ≠ automatic quality | Qualitative review focused on grounding + financial lock |

---

## 8. Final selected configuration

**Selected:** Phase 6D targeted hybrid `live_run_v2`

- Provider/model: `gemini` / `gemini-3.5-flash-lite`
- Routing: `targeted` + financial lock
- Multimodal: enabled on AI-routed vision cases
- Deterministic engine: authoritative for money fields
- Fallback: none required on selected run (0 error fallbacks)

**Rejected:** `live_run` v1 (rate-limit false global kill → only 8 live AI cases; one financial mutation before lock).

Preserved deterministic baseline retained as rollback artifact (not overwritten).

---

## 9. Remaining limitations

- Free-tier RPM required concurrency 1 + pacing; paid tier would allow higher concurrency within authorized caps.
- FFmpeg unavailable → OpenCV stills only; no audio claims.
- Gemini creative/rationale text is nondeterministic across reruns.
- AI interpretation overlays remain locked off for funding (missed-constraint discovery requires explicit validated unlock).
- Packaging ZIP / HackerRank upload deferred to Phase 6E.

---

## 10. Artifact hashes

See also `code/dev_outputs/phase6d_hybrid_candidate/ARTIFACT_HASHES.json`.

| Artifact | SHA256 |
|----------|--------|
| `output.csv` | `cfc14948a7e6c4d4bf6195a89c7a36b6eb370fddf36d152dcfe530772c2bd8a8` |
| Baseline `output.csv` (preserved) | `1ec15e7b5b0706d1509755c973dce121a0482e88f4de6ddc63869ef68cd1acc6` |
| `code/evaluation/evaluation.md` | `378d924c3dd95387f84e237fa76e897f03b8bc049d851ad6febdb6f0e15ef826` |
| `code/evaluation/usage_report.md` | `61d2f3c2078b08f14d0512f464e15742a638c33f6e1b3b62d2f05be746d0c6a3` |
| Candidate usage ledger | `5ee4bc42e66fb7562fd3013251ad2843929407dca6581d29aae4ffe2f3cb54cc` |

Traces: **500** under `code/caches/traces/scored/` matching submitted `output.csv`.

---

## 11. Exact reproduction commands

```bash
# Hybrid (authorized live)
set MARKETING_AI_ALLOW_PAID=1
set MARKETING_AI_PROVIDER=gemini
set MARKETING_AI_MODEL=gemini-3.5-flash-lite
python code/tools/run_phase6d_hybrid.py --i-authorize-phase6d-live --run-name live_run_v2 --resume

# Independent evaluation
python code/evaluation/main.py --input output.csv --scored --trace-dir code/caches/traces/scored --report code/evaluation/evaluation.md --usage-report code/evaluation/usage_report.md --run-label phase6d_hybrid_v2

# Tests / sample
python -m unittest discover -s code/tests -q
```

Reset `MARKETING_AI_ALLOW_PAID=0` after execution (done).

---

## 12. Security / packaging readiness

| Check | Result |
|-------|--------|
| `.env` gitignored / untracked | Pass |
| `.env.example` empty credentials | Pass |
| Credential patterns in traces/reports | **0 hits** |
| Packaging allowlist | Unchanged; ready for Phase 6E |
| 500 matching scored traces | Pass |
| Evaluation/usage match hybrid `output.csv` | Pass |
| ZIP archives | **Not created** (per Phase 6D stop) |

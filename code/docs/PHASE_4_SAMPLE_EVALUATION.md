# Phase 4 · Sample Evaluation Report

**Challenge:** HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*  
**Phase:** 4 — AI Reasoning, Creative Intelligence, and A/B Comparison Engine  
**Evaluation date:** 2026-12-12  
**Fixture:** `dataset/sample_marketing_requests.csv` (37) vs `dataset/sample_output.csv` (evaluation only)  
**Rule:** Sample outputs were never used as runtime decision inputs.

---

## Commands reproduced

```text
python -m unittest discover -s code/tests -q
python code/tools/phase4_sample_eval.py --mode deterministic --json-out code/caches/phase4_sample_eval_deterministic.json
```

Windows launcher used in this environment: `py`.

---

## Automated test results

| Suite | Result |
|-------|--------|
| Full unittest discover (`code/tests`) | **Ran 115 tests — OK** |
| Phase 2 + Phase 3 preserved | 78 tests still present and passing |
| Phase 4 added | 37 tests across `test_phase4_provider.py`, `test_phase4_constraints_and_audit.py`, `test_phase4_creative_and_ab.py`, `test_phase4_pipeline.py` |

Test classes covered: provider abstraction, mock/fallback, invalid JSON, retries, cache, constraint validation, shared-cap audit fixes, capacity unit handling, creative path/order, image inspection labeling, video timestamp validation, completed/proposed A/B reconstruction, peer notes, token tracking, full output schema.

**Paid API calls were not required and were not executed for automated tests.**

---

## 37-sample Phase 4 pipeline evaluation

### Execution mode

| Setting | Value |
|---------|-------|
| Pipeline mode | `deterministic_fallback` (no live LLM) |
| Multimodal image/video LLM calls | **Not executed** |
| FFmpeg / ffprobe available | **No** |
| API provider credentials configured | **No** |
| `MARKETING_AI_ALLOW_PAID` | unset / false |
| Real multimodal inference executed | **No** |

### Headline results

| Metric | Count |
|--------|-------|
| Sample cases attempted | **37** |
| Successful executions | **37** |
| Runtime failures | **0** |
| Exact allocation matches vs sample gold | **37 / 37** |
| Creative recommendation coverage (presence when gold has any) | **37 / 37** |
| Comparison coverage (presence when gold has any) | **37 / 37** |
| Allocation regressions vs Phase 3 | **0** |

Exact allocation match case IDs: all 37 sample IDs (`case_01` … `case_35`, `case_636`, `case_637`).

### What was evaluated (separately)

| Dimension | Notes |
|-----------|-------|
| Allocation correctness | Exact set match of ad/scope/USD + unallocated vs gold |
| Metric reconstruction | Phase 3 decision metrics retained; replay also flags missing required gold entries |
| Creative recommendation coverage | Non-empty when gold has creative entries |
| Creative grounding | Text excerpts / segment timestamps / inspected asset metadata; **not** live visual LLM claims |
| Completed comparison accuracy | `ab-test_*` analyzed objects rebuilt from `ab_tests.sqlite` + deliveries at `as_of` |
| Proposed comparison quality | `status=proposed`, `comparison_id=null`, decision_rule present; cost/deadline fields when request supplies inputs |
| Test cost accuracy | Checked by unit tests (`$25`/arm → estimated 50; fits_budget vs remaining) |
| Evidence reference correctness | Unknown/invented IDs filtered via validation |
| Rationale completeness | Case-specific synthesis covering funded/rejected/secondary/unallocated/next evidence |
| JSON schema validity | Eight official columns; array JSON fields |

### Real vs mocked vs deterministic

| Kind | Used in this report |
|------|---------------------|
| Deterministic allocation engine | Yes (authority) |
| Deterministic AI fallback | Yes (interpretation empty/conservative; labeled non-LLM) |
| Mock provider unit tests | Yes (automated suite only) |
| Live OpenAI / Gemini | **Blocked** — no credentials / paid flag |

**Do not treat deterministic or mock creative observations as verified live visual analysis.**

---

## Allocation regressions

None. Phase 4 pipeline allocations matched Phase 3 / sample gold for all 37 cases.

---

## Creative and comparison coverage notes

Coverage means the pipeline emitted at least one recommendation/comparison when the gold plan did. Exact wording is **not** required to match worked samples.

Examples exercised:

- `case_01` — analyzed Boston A/B + proposed opening test + video-segment grounded recommendation
- `case_32` — multi-factor analyzed still test (no single-element attribution) + proposed isolation follow-up
- `case_636` / `case_637` — proposed copy tests with cost/budget feasibility fields

---

## Remaining failures

None for the deterministic sample pass (allocations, coverage, runtime).

Narrative/text parity with gold creative/comparison prose is intentionally not scored as failure.

---

## Blockers for real multimodal verification

1. **No API credentials** (`OPENAI_API_KEY` / `GOOGLE_API_KEY`) in the evaluation environment.
2. **Paid calls disabled** by default (`MARKETING_AI_ALLOW_PAID` not set).
3. **FFmpeg/ffprobe missing** — video frame extraction cannot run until installed.
4. Explicit user authorization required before any paid live inference.

Blocked real-provider checks:

- Live image object/text/CTA multimodal descriptions
- Live video frame multimodal descriptions
- Provider-reported token/cost accounting from production APIs

---

## Recommended next actions (Phase 5+)

1. Install FFmpeg and re-run video frame extraction smoke tests.
2. With explicit authorization, configure one provider + `MARKETING_AI_MODEL` + `MARKETING_AI_ALLOW_PAID=1` for a small multimodal subset (not the full scored set).
3. Build the official evaluator and usage report packaging.
4. Only then generate the scored 500-row root `output.csv`.

---

## Honesty check

- Dataset files under `dataset/` were not modified.
- Sample gold CSV was evaluation-only.
- No paid API requests were executed.
- No fabricated token usage or fabricated visual observations were reported as live LLM results.
- Final scored `output.csv` was not generated.

# Phase 5 · Evaluation Report

**Challenge:** HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*  
**Phase:** 5 — End-to-End Agent, Independent Evaluator, Batch Execution  
**Date:** 2026-12-12  
**Mode:** Deterministic fallback (no live LLM; no paid calls; FFmpeg unavailable)

> Development artifacts live under `code/dev_outputs/`. They are **not** the final 500-case `code/evaluation/evaluation.md`.

---

## 1. Automated tests

| Suite | Result |
|-------|--------|
| `python -m unittest discover -s code/tests -q` | **Ran 137 tests — OK** |
| Prior Phases 2–4 | 115 preserved and passing |
| Phase 5 added | Entry/batch/CSV/checkpoint/evaluator/adversarial tests |

---

## 2. Full sample evaluation (37)

### Commands

```text
python code/main.py --sample --all --output code/dev_outputs/phase5_sample/sample_output_pred.csv --trace-dir code/dev_outputs/phase5_sample/traces --checkpoint-dir code/dev_outputs/phase5_sample/checkpoints --max-concurrency 1
```

Independent evaluation written to `code/dev_outputs/phase5_sample/evaluation.md`.

### Results

| Metric | Value |
|--------|-------|
| Runtime success | **37 / 37** |
| Exact allocation matches vs sample gold | **37 / 37** |
| Creative presence when gold nonempty | **7 / 7** |
| Comparison presence when gold nonempty | **7 / 7** |
| Independent overall PASS | **37 / 37** |
| Independent FAIL | **0** |
| Budget / eligibility hard violations | **0** |
| Agent wall time | ~0.8–1.0 s |
| Eval wall time | ~1.5 s |
| Model calls / tokens | **0 / 0** |
| Estimated API cost | **$0** (deterministic) |

Gold outputs were used for evaluation only, never as runtime inputs.

### Notes

- Creative/comparison “coverage” counts presence when gold has nonempty arrays (honest denominator = 7, not 37).
- After fixing `$N-per-arm` pricing extraction and tightening the evaluator’s pricing heuristic, sample independent verdicts are all PASS.
- Visual semantic claims remain unverified without live multimodal + FFmpeg; the sample run did not assert live visual understanding.

---

## 3. Scored pilot (~20)

### Selection method

`code/tools/select_pilot_cases.py` — stable SHA-256 salt `phase5-pilot-v1` with coverage for:

- All three objectives
- Both secondary operators
- Pending / video / peer / A/B / pricing / creative question signals
- Multiple campaigns  
Then sorted back into scored-file order.

**Case IDs:**  
`case_58, case_59, case_81, case_111, case_143, case_165, case_166, case_210, case_219, case_224, case_234, case_272, case_380, case_429, case_433, case_442, case_516, case_520, case_559, case_610`

| Coverage | Count |
|----------|-------|
| cost_per_outcome | 12 |
| max_confirmed_outcomes | 4 |
| net_value | 4 |
| secondary `<=` | 18 |
| secondary `>=` | 2 |
| Distinct campaigns | 13 |

### Results

| Metric | Value |
|--------|-------|
| Runtime success | **20 / 20** |
| Runtime failures | **0** |
| Independent overall PASS | **20 / 20** |
| Hard violations | **0** |
| Agent wall time | ~0.29 s |
| Estimated full 500 agent time (deterministic linear) | **~7–10 s** |
| Model calls / tokens / cost | **0 / 0 / $0** |

**Do not claim pilot accuracy against hidden ground truth.** No sample gold was used for scored decisions.

Pilot outputs: `code/dev_outputs/phase5_pilot/` (gitignored development directory).

---

## 4. Defect fixed during Phase 5

| Issue | Fix |
|-------|-----|
| Proposed tests missed `$25-per-arm` style prices | Extended `extract_test_pricing_from_question` |
| Evaluator flagged PARTIAL whenever `$` appeared in the question | Require explicit per-arm/setup pricing via the same extractor |

---

## 5. Remaining blockers before final submission

1. Optional: install FFmpeg and re-run video frame smoke tests if video timestamp claims must be visually grounded.
2. Optional: authorize paid multimodal provider if semantic creative judging is required beyond deterministic text/segments.
3. Run full scored 500 via `code/main.py --scored --all --output output.csv` (not done in Phase 5).
4. Write official `code/evaluation/evaluation.md` (500 verdicts) and `usage_report.md` for that exact run.
5. Export real Cursor/ChatGPT coding sessions into `agent-trace.zip`; package `chat_transcript.zip` and `code.zip` per SUBMISSION.md.
6. Upload via HackerRank browser or Orchestrate MCP (not performed here).

---

## 6. Usage honesty

Deterministic Phase 5 sample and pilot runs recorded fallback/cache events with `usage_source=none` and **zero** counted model calls. Development/mock calls are not reported as production usage for a future paid full run.

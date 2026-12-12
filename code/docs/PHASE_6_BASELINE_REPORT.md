# Phase 6 · Full Scored Baseline Report

**Challenge:** HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*  
**Phase:** 6A / 6B — Full scored execution, quality audit, generalization improvements  
**Date:** 2026-12-12  
**Mode:** Deterministic fallback (no live LLM; no paid calls; FFmpeg unavailable; OpenCV available for metadata/frames)

> Final packaging / HackerRank upload was **not** performed. Waiting for ChatGPT review.

---

## 1. Initial baseline execution (v1)

| Metric | Value |
|--------|-------|
| Command | `py code/main.py --scored --all --deterministic --output output.csv --trace-dir code/caches/traces/scored --checkpoint-dir code/caches/checkpoints_scored --json-summary code/caches/scored_batch_summary.json` |
| Cases attempted / success / failed | **500 / 500 / 0** |
| Agent elapsed | **~8.93 s** |
| Provider | `deterministic_fallback` |
| Deterministic / allow_paid | **true / false** |
| Model calls / tokens | **0 / 0** |
| Estimated API cost | **$0.00** |
| Traces | **500** under `code/caches/traces/scored/` |
| Output size | **2,032,442 bytes** |
| Dataset hash (run) | `00bcfbb237037678b0c9f43003568507` |
| Independent evaluator | **500 PASS / 0 PARTIAL / 0 FAIL / 0 UNVERIFIED**; hard violations **0** |
| Eval elapsed | **~12.2 s** |

Preserved under `code/dev_outputs/phase6_baseline_v1/` (gitignored).

---

## 2. Final baseline execution (v2)

After generalization fixes (exclusive fixed booking packages, evaluator independence, OpenCV video fallback, creative specificity, packaging trace staging):

| Metric | Value |
|--------|-------|
| Cases attempted / success / failed | **500 / 500 / 0** |
| Agent elapsed | **~8.01 s** |
| Model calls / tokens / cost | **0 / 0 / $0.00** |
| Traces | **500** (fresh; not mixed with v1) |
| Output size | **2,035,989 bytes** |
| Independent evaluator | **500 PASS / 0 PARTIAL / 0 FAIL / 0 UNVERIFIED**; hard violations **0** |
| Eval elapsed | **~12.25 s** |
| Usage report | `code/evaluation/usage_report.md` matches this run |

Preserved under `code/dev_outputs/phase6_baseline_v2/`.

Root artifacts for submission prep:

- `output.csv` (500 records)
- `code/evaluation/evaluation.md` (500 verdicts)
- `code/evaluation/usage_report.md`
- `code/caches/traces/scored/*.json` (500)

---

## 3. Automated tests

| Suite | Result |
|-------|--------|
| Initial Phase 6 kickoff | **137 OK** |
| After independence + OpenCV + adversarial tests | **146 OK** |
| After exclusive-package + packaging fixes | **150 OK** |

```text
py -m unittest discover -s code/tests -q
```

---

## 4. Sample regression

| Metric | v1 / v2 |
|--------|---------|
| Exact allocation matches vs `dataset/sample_output.csv` | **37 / 37** |
| Independent sample eval (Phase 5 retained) | **37 / 37 PASS** historically |

```text
py code/main.py --sample --all --deterministic --output code/dev_outputs/phase6_sample/sample_output_pred.csv ...
```

---

## 5. Evaluator verdict counts (final 500)

| Dimension | PASS | PARTIAL | FAIL | UNVERIFIED |
|-----------|------|---------|------|------------|
| Overall | 500 | 0 | 0 | 0 |
| Evidence | 500 | 0 | 0 | 0 |
| Reasoning | 500 | 0 | 0 | 0 |
| Decision | 500 | 0 | 0 | 0 |

Hard constraint violations: **0**

---

## 6. Aggregate allocation statistics (final)

| Statistic | Value |
|-----------|------:|
| Total requested budget (USD) | 70,136.00 |
| Total allocated budget (USD) | 61,432.00 |
| Total unallocated budget (USD) | 8,704.00 |
| Fully funded cases | 360 |
| Partially funded cases | 123 |
| Completely unallocated cases | 17 |
| Pending-evidence metric signals | 11 |
| Failed secondary constraint signals (metric rows) | 66 |
| Creative recommendation cases | 127 |
| Completed comparison cases | 96 |
| Proposed experiment cases | 174 |
| Peer-question cases | 19 |
| Test-pricing question cases | 6 |
| Video-dependent question cases | 47 |
| Image-dependent question cases | 38 |
| Language-comparison question cases | 4 |
| Unresolved NL constraint signals | **0** (was 2 in v1) |

Objectives (approx.): see `code/dev_outputs/phase6_audit_summary.json`.

High unallocated budget is largely justified by eligibility, secondary failures, pending evidence, caps, and exclusive package selection (not treating unallocated as a defect).

---

## 7. Detailed review findings (≥30 cases)

Selected 32 diverse scored IDs (pilot set + diversity fill). Independent DB recomputation for funded placements; question-coverage heuristics; creative/comparison checks.

| Finding | Detail |
|---------|--------|
| Hard budget / eligibility defects in review set | None detected |
| Fixed booking packages | `case_293` / `case_442` corrected in v2 (bundle selected; Seattle-only rejected on projected secondary) |
| False-positive “missing comparison” heuristic | `case_513` is an image/inventory question; not an A/B ask |
| Generic image advice | Softened: quote exact headline / product-card language when present |
| Visual semantics | Not independently verified (no live multimodal) |

Machine-readable review: `code/dev_outputs/phase6_difficult_case_review.json`.

---

## 8. Defects identified and fixed

1. **Evaluator independence** — Added `evaluation/independent_checks.py` with direct DB recomputation for spend, outcomes, secondary, CPA/net fields, eligibility, shared caps, A/B arms, and test pricing. `decide_for_context` is informational cross-check only.
2. **Adversarial evaluator tests** — Peer funding, scope-cap breach, future evidence refs, pending secondary invention.
3. **OpenCV video fallback** — When FFmpeg missing, OpenCV supplies duration/dimensions/frame stills; explicitly **not** semantic understanding.
4. **Exclusive fixed booking packages** — Parsed mutually exclusive projected media-plan options; select best package under secondary + caps (`case_293`/`case_442`).
5. **Creative specificity** — Image recommendations quote exact creative lines / product-card language when available.
6. **Packaging** — `prepare_submission.py stage` copies selected scored traces from gitignored `code/caches/traces/scored` into staged `traces/scored/`.

---

## 9. Before-and-after comparison

| Item | v1 | v2 |
|------|----|----|
| Tests | 137→146 during work | **150 OK** |
| Sample exact | 37/37 | **37/37** |
| Scored PASS | 500 | **500** |
| Unresolved NL signals | 2 | **0** |
| `case_293` allocation | $62+$58 (historical greedy) | **$42+$58 bundle**; $20 unallocated |
| `case_442` allocation | $62+$58 | **$42+$58 bundle**; $20 unallocated |
| Total allocated | 61,472 | **61,432** |
| Total unallocated | 8,664 | **8,704** |

---

## 10. Remaining evaluator limitations

Documented in `evaluation.independent_checks.INDEPENDENT_CHECK_LIMITATIONS` and evaluation.md:

- Allocation **optimality** is not independently proven; feasibility + metric recomputation + eligibility are.
- Net-value unit economics may differ if brief-only fields are used outside request columns.
- Creative **visual semantics** are not independently verified without multimodal inspection.
- `decide_for_context` remains a non-authoritative cross-check.

---

## 11. Creative verification limitations

- FFmpeg/ffprobe: **unavailable**
- OpenCV: **available** — metadata + frame extraction only
- No live multimodal inference; no fabricated visual observations
- Filename-based content inference: **forbidden / not used**
- Segment engagement ≠ qualifying outcomes (enforced in decision path)

---

## 12. Actual model usage and cost

| Role | Model calls | Tokens | Est. cost |
|------|------------:|-------:|----------:|
| Agent (scored-500) | 0 | 0 | $0.00 |
| Evaluator | 0 | 0 | $0.00 |

No unauthorized paid API calls. `MARKETING_AI_ALLOW_PAID` unset.

---

## 13. Runtime trace completeness

- **500 / 500** scored traces present for the final generation run
- Trace dir: `code/caches/traces/scored/`
- Packaging copies them into `traces/scored/` on stage
- Do not mix v1 and v2 traces/checkpoints/usage

---

## 14. Recommended AI enhancement strategy (next phase; not executed)

Without inventing prices or free-tier claims:

| Need | Approx. volume |
|------|----------------|
| Image understanding cases | ~60 questions; ~78 unique still assets |
| Video understanding cases | ~52 questions; ~28 unique videos |
| Complex NL / long briefs | ~24–107 signals |
| Suggested live pilot | **12 representative cases** (mix image, video-opening, peer, language, pricing, fixed-package) |
| Est. model calls if authorized | ~12–36 (text + optional 1 frame/image each) |
| Token/cost | **Unknown** until provider + model + catalog verified |

Pilot should reuse creative observation cache; label multimodal mode honestly; keep deterministic decision engine authoritative for allocations.

**Do not run the pilot without explicit user authorization and working credentials.**

---

## 15. Submission readiness checklist

| Artifact | Status |
|----------|--------|
| Root `output.csv` (500) | Present (v2) |
| `code/evaluation/evaluation.md` (500 verdicts) | Present |
| `code/evaluation/usage_report.md` | Present; matches scored-500 |
| Scored runtime traces (500) | Present |
| `code/README.md` | Present |
| Runnable agent + evaluator | Present |
| `requirements.txt` + `.env.example` | Present |
| `log.txt` | Present (append-only) |
| Packaging stages scored traces | Implemented |
| Final `code.zip` | **Not built** |
| HackerRank upload | **Not performed** |

Official dataset fingerprint (key files bundle): `4b2c48e22c7e39cae77843f78072dab2` (unchanged).

---

## 16. Exact reproduction commands

```text
# Tests
py -m unittest discover -s code/tests -q

# Sample regression
py code/main.py --sample --all --deterministic --output code/dev_outputs/phase6_sample/sample_output_pred.csv --trace-dir code/dev_outputs/phase6_sample/traces --checkpoint-dir code/dev_outputs/phase6_sample/checkpoints

# Full scored (fresh checkpoints)
py code/main.py --scored --all --deterministic --output output.csv --trace-dir code/caches/traces/scored --checkpoint-dir code/caches/checkpoints_scored --json-summary code/caches/scored_batch_summary.json

# Evaluator
py code/evaluation/main.py --input output.csv --scored --report code/evaluation/evaluation.md --usage-report code/evaluation/usage_report.md --usage-json code/caches/scored_batch_summary.json --run-label scored-500 --trace-dir code/caches/traces/scored --json-out code/dev_outputs/phase6_evaluations.json

# Audit helpers
py code/docs/_phase6_validate_and_audit.py
py code/docs/_phase6_difficult_review.py

# Package prepare only (no finalize)
py code/tools/prepare_submission.py checklist
py code/tools/prepare_submission.py stage --stage-dir submission-stage
```

---

## Environment notes

- Python 3.13.5
- Pillow OK; OpenCV OK; `openai` package present; `google.genai` missing
- FFmpeg / ffprobe unavailable (documented install only; not auto-installed)

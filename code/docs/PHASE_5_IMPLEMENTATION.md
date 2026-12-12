# Phase 5 · Implementation Report

**Challenge:** HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*  
**Status:** Phase 5 complete for agent/evaluator/batch infrastructure  
**Date:** 2026-12-12  
**Solution version:** `phase5.1.0`

---

## 1. What was built

| Component | Path |
|-----------|------|
| Official agent entry | `code/main.py` |
| Solution API | `code/marketing/solution.py` |
| Batch + checkpoints + resume | `code/marketing/batch.py` |
| Strict CSV serializer | `code/marketing/csv_serialize.py` |
| Independent evaluator | `code/evaluation/` (`main.py`, `evaluate_case.py`, `verdicts.py`, `report.py`, `usage_report.py`) |
| Submission tooling | `code/tools/prepare_submission.py` |
| Pilot selector | `code/tools/select_pilot_cases.py` |
| Env smoke | `code/tools/_phase5_env_smoke.py` |
| Solution README | `code/README.md` |

Also improved: rationale synthesis, runtime traces, proposed-test `$N-per-arm` pricing extraction, injected-provider usage tracker sharing.

---

## 2. Environment readiness (this machine)

| Check | Result |
|-------|--------|
| Python | 3.13.5 |
| Pillow | Present; JPG decode OK |
| OpenCV / numpy | Present |
| FFmpeg / ffprobe | **Unavailable** |
| `.env` / API credentials | **Absent** |
| `MARKETING_AI_ALLOW_PAID` | unset / false |
| Live multimodal | **Not executed** |
| Paid API calls | **Not authorized / not made** |

### Commands to resolve missing FFmpeg (manual)

```text
Windows: winget install Gyan.FFmpeg
macOS:   brew install ffmpeg
Linux:   sudo apt-get install ffmpeg
```

Then verify: `where ffmpeg` / `where ffprobe` (or `which` on Unix).

Image dimensions and (when available) frame extraction are **not** semantic visual understanding.

---

## 3. Agent CLI syntax (implemented)

```text
python code/main.py --sample --all
python code/main.py --sample --case case_01
python code/main.py --scored --limit 20
python code/main.py --scored --all --output output.csv
python code/main.py --scored --all --resume --checkpoint-dir <dir> --output output.csv
```

Flags: `--provider`, `--model`, `--deterministic`/`--no-deterministic`, `--multimodal`, `--ai-interpretation`/`--no-ai-interpretation`, `--trace-dir`, `--checkpoint-dir`, `--resume`, `--max-concurrency`, `--max-retries`, `--dry-run`, `--max-model-calls`, `--max-estimated-cost`, `--allow-paid`, `--json-summary`.

Default: safe deterministic non-paid execution.

---

## 4. Batch / CSV / checkpoints

- Original request ordering preserved in CSV.
- Bounded concurrency; thread-local read-only SQLite stores.
- Atomic per-case checkpoints tied to dataset hash + config fingerprint + solution/prompt versions.
- Stale/incompatible checkpoints rejected.
- Resume skips re-accounting usage for checkpointed successes.
- Refuses to write a “final” CSV when any requested case failed (no fabricated successes).
- UTF-8, LF, exact header, compact JSON arrays of objects; atomic write + read-back validation.

---

## 5. Independent evaluator

Per case: Evidence / Reasoning / Decision → Overall (`PASS` | `PARTIAL` | `FAIL` | `UNVERIFIED`).

Hard budget/eligibility/historical-evidence violations ⇒ overall **FAIL**.  
Required unverified visual claims ⇒ no unconditional reasoning PASS.

Reports for development:

- Sample: `code/dev_outputs/phase5_sample/evaluation.md`
- Pilot: `code/dev_outputs/phase5_pilot/evaluation.md`

Official `code/evaluation/evaluation.md` is reserved for the final 500-case scored run (not written in Phase 5).

---

## 6. Automated tests

```text
python -m unittest discover -s code/tests -q
```

**Result:** Ran **137** tests — **OK** (preserved prior 115; added Phase 5 suite).

Coverage includes entry point, batch/ordering, CSV UTF-8/LF, checkpoints/resume/stale rejection, incomplete-output refusal, usage non-duplication on resume, independent evaluator, adversarial corruptions (budget, eligibility, fabricated comparison, unsupported creative claims), verdict aggregation, usage reporting.

---

## 7. Explicit non-goals for Phase 5

- No final root `output.csv` (500 scored rows).
- No finalized `code.zip` / `chat_transcript.zip`.
- No HackerRank upload.
- No unauthorized paid API calls.
- Official dataset and challenge docs untouched.

---

## 8. Reproduction commands

```text
python -m unittest discover -s code/tests -q
python code/tools/_phase5_env_smoke.py
python code/main.py --sample --all --output code/dev_outputs/phase5_sample/sample_output_pred.csv --trace-dir code/dev_outputs/phase5_sample/traces --checkpoint-dir code/dev_outputs/phase5_sample/checkpoints --max-concurrency 1
python code/tools/select_pilot_cases.py --target 20 --json-out code/dev_outputs/phase5_pilot/pilot_selection.json
python code/evaluation/main.py --input code/dev_outputs/phase5_sample/sample_output_pred.csv --prefer-sample --compare-gold --report code/dev_outputs/phase5_sample/evaluation_cli.md --run-label phase5-sample-37 --trace-dir code/dev_outputs/phase5_sample/traces
```

# Campaign allocation agent

HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*

Targeted hybrid agent: deterministic financial engine + selective Gemini semantic assistance, with an independent evaluator, batch checkpoints, usage ledger, and SpendGuard.

## Final architecture

```text
marketing_requests.csv
    → CaseContext + EvidenceStore (as_of cutoff)
    → Targeted AI router (request/evidence features; no hardcoded case IDs)
        • deterministic path: financial-only / straightforward requests
        • AI path: image/video/creative/language/peer/experiment/complex NL
    → Optional live Gemini interpretation (recorded; financial overlays locked off)
    → Deterministic decide_for_context (authoritative allocations + metrics)
    → Creative inspection (text / image / video frames; multimodal on AI path)
    → Optional Gemini plan synthesis (rationale/creative notes only)
    → Completed A/B analysis + proposed tests (feasibility checked independently)
    → PlanRecord → atomic UTF-8/LF output.csv
    → Independent evaluator (evidence / reasoning / decision)
```

**Financial lock:** AI never mutates validated allocation amounts, unallocated budget, or decision metrics for the submission path. If a live call fails or SpendGuard caps trip, the case completes via the validated deterministic fallback and records that status explicitly.

Entry points:

| Path | Role |
|------|------|
| `code/main.py` | Official agent CLI / solution API runner |
| `code/evaluation/main.py` | Independent evaluator CLI |
| `code/marketing/` | Library (pipeline, batch, routing, decision, creative, AI) |
| `code/tools/run_phase6d_hybrid.py` | Authorized hybrid runner (candidate dir only) |
| `code/tools/prepare_submission.py` | Staging / checklist (does not finalize by default) |

## Setup

Python **3.13+** recommended (developed on 3.13.5).

```bash
# from repository root
python -m pip install -r code/requirements.txt
```

Optional packages in `requirements.txt`: `openai`, `google-genai`, `Pillow`, `opencv-python-headless`.

### FFmpeg / OpenCV (video frames)

```text
where ffmpeg
where ffprobe
py -c "import cv2; print(cv2.__version__)"
```

When FFmpeg is unavailable, OpenCV provides metadata and still-frame extraction only. Frame stills are **not** semantic video understanding; audio is not inspected unless a documented audio path is used.

### AI provider configuration

See `.env.example`. Important variables:

| Variable | Meaning |
|----------|---------|
| `MARKETING_AI_PROVIDER` | `auto` / `fallback` / `mock` / `openai` / `gemini` / `none` |
| `MARKETING_AI_MODEL` | Model id for live calls (submission used `gemini-3.5-flash-lite`) |
| `MARKETING_AI_ALLOW_PAID` | Must be `1` for paid live calls (keep `0` on disk by default) |
| `OPENAI_API_KEY` / `GOOGLE_API_KEY` | Credentials (never commit) |
| `MARKETING_AI_MAX_RETRIES` / `MARKETING_AI_RETRY_BACKOFF_SECONDS` | Provider retry policy |

**Safe default:** deterministic, non-paid execution. Live mode requires explicit `--allow-paid` **and** credentials **and** `MARKETING_AI_ALLOW_PAID=1`.

## AI routing strategy

`--ai-routing targeted` classifies each request from generalizable question/evidence signals:

- Image-specific, video opening/playback, creative redesign, language, peer creative, experiment design, complex NL constraints, evidence-grounded synthesis
- Straightforward financial allocation → deterministic path (no live calls)

Routing decisions and reasons are written into each case trace (`routing` field).

## Commands

### Agent

```bash
python code/main.py --sample --all
python code/main.py --scored --all --deterministic --output output.csv
python code/main.py --scored --all --resume --checkpoint-dir code/caches/checkpoints_scored --output output.csv
```

Useful flags: `--deterministic` / `--no-deterministic`, `--multimodal`, `--ai-routing {off,targeted,always}`, `--provider`, `--model`, `--trace-dir`, `--checkpoint-dir`, `--resume`, `--max-concurrency`, `--max-retries`, `--max-model-calls`, `--max-estimated-cost`, `--allow-paid`.

### Exact reproduction of the selected hybrid submission

Requires credentials + explicit paid authorization (do not leave `MARKETING_AI_ALLOW_PAID=1` persisted):

```bash
# process-local authorization example
set MARKETING_AI_ALLOW_PAID=1
set MARKETING_AI_PROVIDER=gemini
set MARKETING_AI_MODEL=gemini-3.5-flash-lite

python code/tools/run_phase6d_hybrid.py --i-authorize-phase6d-live --run-name live_run_v2 --resume
```

Candidate artifacts are written under `code/dev_outputs/phase6d_hybrid_candidate/` (gitignored) until validated. After selection, promote the API-produced candidate CSV/traces/reports to root `output.csv`, `code/evaluation/`, and `code/caches/traces/scored/`.

### Phase 6D.1 semantic corrections (no paid AI)

After the hybrid financial lock, apply generalizable creative/semantic fixes and regenerate only affected cases into a separate candidate (does **not** overwrite root `output.csv`):

```bash
# Preserve hybrid fingerprint first (optional helper)
python code/docs/_phase6d1_preserve_fingerprint.py

# Deterministic creative re-export + financial merge (0 new paid calls)
set MARKETING_AI_ALLOW_PAID=0
python code/tools/run_phase6d1_semantic_corrections.py

# Validate
python code/docs/_phase6d1_validate_candidate.py
python code/evaluation/main.py --input code/dev_outputs/phase6d1_semantic_candidate/output_candidate.csv --scored --trace-dir code/dev_outputs/phase6d1_semantic_candidate/traces/scored --report code/dev_outputs/phase6d1_semantic_candidate/evaluation/evaluation.md --usage-report code/dev_outputs/phase6d1_semantic_candidate/evaluation/usage_report.md --run-label phase6d1-semantic-500
```

See `code/docs/PHASE_6D1_SEMANTIC_CORRECTIONS.md` and `code/docs/PHASE_6E_SUBMISSION_REPORT.md`.

### Reproducing the submitted corrected algorithm (no paid calls)

The submitted `output.csv` is the Phase 6D hybrid financial lock plus Phase 6D.1 deterministic semantic corrections (31 cases). **No paid reproduction calls are authorized** for packaging checks.

```bash
set MARKETING_AI_ALLOW_PAID=0
python code/tools/run_phase6d1_semantic_corrections.py
# then promote validated candidate → root output.csv / evaluation / traces (Phase 6E)
```

Generalizable offline deterministic replay from the original `dataset/` (does **not** replay historical Gemini prose):

```bash
set MARKETING_AI_ALLOW_PAID=0
python main.py --scored --all --deterministic --output ../smoke_output.csv --trace-dir traces/smoke --repo-root <path-to-challenge-checkout-with-dataset>
```

**Nondeterminism note:** Re-running the authorized hybrid live path would call Gemini again and will **not** bitwise-reproduce the 94 retained AI-authored rationales/creatives. Financial fields remain deterministic under the financial lock. Prefer the Phase 6D.1 merge workflow (or the submitted CSV) when validating the packaged solution without paid calls.

Do not hand-edit `output.csv`. If validation fails, fix the solution and rerun through the API.

### Evaluator

```bash
python code/evaluation/main.py --input output.csv --scored --report code/evaluation/evaluation.md --usage-report code/evaluation/usage_report.md --run-label scored-500 --trace-dir code/caches/traces/scored
```

### Tests

```bash
python -m unittest discover -s code/tests -q
```

### Submission packaging (prepare only)

```bash
python code/tools/prepare_submission.py checklist
python code/tools/prepare_submission.py stage --stage-dir submission-stage --fresh
python code/tools/prepare_submission.py validate-stage --stage-dir submission-stage
# Final ZIP requires --force and complete scored artifacts; do not finalize until Phase 6E.
```

### Extracted `code.zip` layout

```text
main.py
README.md
requirements.txt
marketing/
evaluation/
tools/
traces/scored/
.env.example
```

Dataset path discovery walks upward looking for `AGENTS.md` + `dataset/`. If you extract the archive outside the challenge checkout, pass `--repo-root` pointing at the original repository that still contains `dataset/`.

## Traces

| Kind | Location | Upload |
|------|----------|--------|
| Runtime agent traces | `code/caches/traces/scored/` (500 JSON files) | Inside `code.zip` |
| Development transcript | `log.txt` at repo root | Inside `chat_transcript.zip` |
| Coding-session exports | `agent-trace/` → `agent-trace.zip` | Inside `chat_transcript.zip` |

Runtime traces include case id, routing decision, request, brief ref, evidence ids, tool calls, constraints, classifications, optimization, creative inspection method, comparisons, validation, **per-case** usage, and fallbacks. Credentials are excluded.

## Cost, nondeterminism, and fallback limitations

- Selected live model: **`gemini` / `gemini-3.5-flash-lite`** (catalog priced; SpendGuard enforced).
- Deterministic-only runs report **zero** paid model calls.
- Estimated costs use a documented pricing catalog; unknown prices refuse hard dollar caps.
- Per-case usage is case-id attributed; do **not** sum cumulative shared-tracker dumps from older pilots.
- Cached provider responses are not counted as fresh paid calls; failed attempts count toward call caps.
- Live LLM text is nondeterministic; allocations/metrics remain deterministic under financial lock.
- Rate-limit (429) retries use extended backoff + pacing; cases may fall back deterministically without silently claiming live success.
- FFmpeg absence limits video evidence to OpenCV stills; no fabricated audio/motion claims.
- Phase 6C development pilot spend is separate from the submitted hybrid usage report.

## Evaluation methodology

The independent evaluator reconstructs briefs, scopes, metrics, eligibility, budget identity, A/B arm economics, and proposed-test feasibility from the dataset. Empty/malformed funded keys are hard failures. Required but unverified visual claims cannot receive unconditional reasoning PASS. Final scored report: `code/evaluation/evaluation.md`.

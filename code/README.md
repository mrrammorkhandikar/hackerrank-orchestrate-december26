# Campaign allocation agent

HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*

Deterministic evidence → decision → creative/comparison synthesis agent with an independent evaluator, batch execution, checkpoints, and usage reporting.

## Architecture

```text
marketing_requests.csv
    → CaseContext + EvidenceStore (as_of cutoff)
    → Optional AI constraint interpretation (validated; default deterministic fallback)
    → Deterministic decide_for_context (authoritative allocations + metrics)
    → Creative inspection (text / image / video via FFmpeg or OpenCV fallback)
    → Optional AI plan synthesis (rationale/notes only; financial fields locked)
    → Completed A/B analysis + proposed tests
    → PlanRecord → atomic UTF-8/LF output.csv
    → Independent evaluator (evidence / reasoning / decision)
```

Entry points:

| Path | Role |
|------|------|
| `code/main.py` | Official agent CLI / solution API runner |
| `code/evaluation/main.py` | Independent evaluator CLI |
| `code/marketing/` | Library (pipeline, batch, CSV, decision, creative, AI) |
| `code/tools/prepare_submission.py` | Staging / checklist (does not finalize by default) |

## Setup

Python **3.13+** recommended (developed on 3.13.5).

```bash
# from repository root
python -m pip install -r code/requirements.txt
```

Optional packages in `requirements.txt`: `openai`, `google-genai`, `Pillow`, `opencv-python-headless`.

Stdlib-only execution works with deterministic fallback (no live providers). Install declared extras before enabling multimodal or OpenCV video fallback.

### FFmpeg / OpenCV (video frames)

```text
where ffmpeg
where ffprobe
py -c "import cv2; print(cv2.__version__)"
```

Install FFmpeg (manual; do not auto-install without approval):

```text
Windows: winget install Gyan.FFmpeg
macOS:   brew install ffmpeg
Linux:   sudo apt-get install ffmpeg
```

When FFmpeg is unavailable, OpenCV provides metadata and still-frame extraction only. Frame stills are **not** semantic video understanding; audio is not inspected unless a documented audio path is used.

### AI provider configuration

See `.env.example`. Important variables:

| Variable | Meaning |
|----------|---------|
| `MARKETING_AI_PROVIDER` | `auto` / `fallback` / `mock` / `openai` / `gemini` / `none` |
| `MARKETING_AI_MODEL` | Model id for live calls |
| `MARKETING_AI_ALLOW_PAID` | Must be `1` for paid live calls |
| `OPENAI_API_KEY` / `GOOGLE_API_KEY` | Credentials (never commit) |

**Safe default:** deterministic, non-paid execution. Live mode requires explicit `--allow-paid` (or env) **and** credentials. The agent never silently switches from a requested live model to fallback without reporting the change.

## Commands

### Agent

```bash
python code/main.py --sample --all
python code/main.py --sample --case case_01
python code/main.py --scored --limit 20
python code/main.py --scored --all --output output.csv
python code/main.py --scored --all --resume --checkpoint-dir code/caches/checkpoints_scored --output output.csv
```

Useful flags: `--deterministic` / `--no-deterministic`, `--multimodal`, `--provider`, `--model`, `--trace-dir`, `--checkpoint-dir`, `--resume`, `--max-concurrency`, `--max-retries`, `--dry-run`, `--max-model-calls`, `--max-estimated-cost`, `--allow-paid`.

### One command to reproduce final output (after authorization)

```bash
python code/main.py --scored --all --deterministic --output output.csv --trace-dir code/caches/traces/scored --checkpoint-dir code/caches/checkpoints_scored --json-summary code/caches/scored_batch_summary.json
```

Do not hand-edit `output.csv`. If validation fails, fix the solution and rerun.

### Evaluator

```bash
python code/evaluation/main.py --input output.csv --scored --report code/evaluation/evaluation.md --usage-report code/evaluation/usage_report.md --usage-json code/caches/scored_batch_summary.json --run-label scored-500 --trace-dir code/caches/traces/scored
```

Sample / pilot development reports are kept under `code/dev_outputs/` so they cannot be mistaken for the final 500-case report.

### Tests

```bash
python -m unittest discover -s code/tests -q
```

### Submission packaging (prepare only)

```bash
python code/tools/prepare_submission.py checklist
python code/tools/prepare_submission.py stage --stage-dir submission-stage --fresh
python code/tools/prepare_submission.py validate-stage --stage-dir submission-stage
# Final ZIP requires --force and complete scored artifacts; do not finalize until ready.
```

### Extracted `code.zip` layout

The archive places solution files at the ZIP root (no enclosing `code/` directory):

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
| Runtime agent traces | `code/caches/traces/` (or `--trace-dir`) | Inside `code.zip` |
| Development transcript | `log.txt` at repo root | Inside `chat_transcript.zip` |
| Coding-session exports | `agent-trace/` → `agent-trace.zip` | Inside `chat_transcript.zip` |

Runtime traces include case id, request, brief ref, evidence ids, tool calls, constraints, classifications, optimization, creative inspection method, comparisons, validation, usage, and fallbacks. Credentials are excluded.

## Cost and reproducibility limitations

- Deterministic-only runs report **zero** model calls and **zero** model tokens.
- Estimated costs use a documented pricing catalog; if pricing is unavailable, cost is marked **unknown** (never invented).
- Cached provider responses are not counted as fresh paid calls.
- Evaluator model usage is reported separately from agent-generation usage.
- Multimodal / live LLM paths are nondeterministic unless pinned; allocations remain governed by the deterministic engine.
- FFmpeg absence limits video frame evidence; claims stay honest.

## Comparisons and evaluation stance

Completed A/B rows are reconstructed from `ab_tests.sqlite` joined to deliveries at `as_of`. Proposed tests include cost/deadline fields only when the request supplies them. The independent evaluator reconstructs briefs, scopes, metrics, and feasibility from the dataset rather than trusting the agent’s own validation flags.

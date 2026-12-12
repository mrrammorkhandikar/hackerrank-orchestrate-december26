# Phase 4 · AI Reasoning, Creative Intelligence, and A/B Comparison Engine

**Challenge:** HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*  
**Status:** Complete (Phase 4 pipeline + sample evaluation; no scored `output.csv`, no final evaluator)  
**Date:** 2026-12-12

---

## 1. Updated architecture

```text
Request + as_of
    → CaseContext / EvidenceStore (Phase 2)
    → Optional AI constraint interpretation (validated excerpts)
    → Deterministic decide_for_context (Phase 3 authority)
    → Creative inspection (text / image / video / carousel)
    → Completed A/B analysis + proposed experiment design
    → Peer comparability (inspiration vs benchmark)
    → Evidence-grounded recommendations + rationale synthesis
    → Claim validation + per-case runtime trace + usage accounting
    → PlanRecord (all eight official output columns)
```

The Phase 3 allocation engine remains the **only** authority for booked USD amounts, budget identity, eligibility, and secondary-limit gates. AI layers may interpret, explain, and recommend; they must not rewrite validated allocations or calculated metrics.

---

## 2. New modules

| Path | Role |
|------|------|
| `code/marketing/ai/` | Provider abstraction, config, cache, usage, mock/fallback/OpenAI/Gemini |
| `code/marketing/ai_interpret.py` | Structured NL interpretation + excerpt validation + conservative merge |
| `code/marketing/creative/` | Text / image / video / carousel inspection + observation cache |
| `code/marketing/comparisons.py` | Completed A/B reconstruction and findings |
| `code/marketing/propose.py` | Proposed experiment designer (cost / deadline when supplied) |
| `code/marketing/peers.py` | Peer comparability and inspiration-only recommendations |
| `code/marketing/recommendations.py` | Creative recommendation builder |
| `code/marketing/validate_claims.py` | Hallucination prevention / schema / math checks |
| `code/marketing/trace.py` | Per-case runtime traces |
| `code/marketing/pipeline.py` | End-to-end Phase 4 synthesis |
| `code/tools/phase4_sample_eval.py` | 37-sample evaluation harness |
| `code/tests/test_phase4_*.py` | Phase 4 automated tests |
| `.env.example` | Provider env placeholders only |

### Phase 3 audit fixes (same decision engine)

- Shared caps enforced in greedy **and** enumerate paths
- Unresolved funding-like constraints conservatively hold spend
- Bounded enumeration notes incomplete amount grids
- Net-value scoring skips non-positive contribution and prefers less spend on ties
- Positive fulfillment `remaining_capacity` without USD conversion → `requires_interpretation`
- Sample metric replay detects **missing required** gold metric entries (not only overlaps)

---

## 3. Provider configuration

Environment variables (see `.env.example`):

| Variable | Purpose |
|----------|---------|
| `MARKETING_AI_PROVIDER` | `auto` / `mock` / `fallback` / `openai` / `gemini` / `none` |
| `MARKETING_AI_MODEL` | Explicit model id for live calls (required when paid) |
| `MARKETING_AI_ALLOW_PAID` | Must be `1` to execute paid live calls |
| `OPENAI_API_KEY` / `OPENAI_BASE_URL` | OpenAI credentials |
| `GOOGLE_API_KEY` / `GEMINI_API_KEY` | Gemini credentials |
| `MARKETING_AI_TIMEOUT_SECONDS` | Request timeout |
| `MARKETING_AI_MAX_RETRIES` | Bounded retries |
| `MARKETING_AI_ENABLE_CACHE` | Response cache on/off |
| `MARKETING_AI_CACHE_DIR` | Cache directory (default `code/caches/ai`) |

**Rules**

- No hardcoded outdated model names.
- Paid calls are refused unless `MARKETING_AI_ALLOW_PAID=1` **and** credentials exist.
- Mock responses are labeled `mode="mock"`.
- Deterministic fallback is labeled `mode="deterministic_fallback"` and must never be described as an LLM response.
- Default without credentials: deterministic fallback.

### Dependency installation

```text
pip install -r code/requirements.txt
```

Optional packages: `openai`, `google-genai`, `Pillow`. The stdlib path works without them (fallback + limited image sniffing).

Python target: **3.13**.

### FFmpeg requirements

Video metadata and frame extraction require `ffmpeg` and `ffprobe` on `PATH`.

```text
# detect
where ffmpeg
where ffprobe
```

If unavailable, video frame inspection is blocked and reported honestly; the rest of the pipeline continues.

---

## 4. Creative inspection strategy

1. Always inspect catalog **text** (copy, CTA, language guess, audience language, placement context) with exact excerpts.
2. Split newline-separated carousel `media_path` values and preserve order.
3. Images: existence, format/dimensions (Pillow when installed), content hash; optional multimodal via provider.
4. Videos: ffprobe duration/codec; validate timestamps from original start; extract frames; optional multimodal on frames; never claim audio was inspected unless it was.
5. Cache timeless observations by media hash + model + prompt version + inspection params under `code/caches/creative/`.
6. Do **not** send every asset to an LLM on every request; only focus ads (funded / comparison-relevant / opening-test targets).
7. Never infer visual contents from filenames.
8. Never reuse another case’s performance evidence across `as_of` cutoffs.

---

## 5. Comparison analysis strategy

### Completed (`status=analyzed`)

- Expand full arm membership for comparisons touching case deliveries
- Respect `as_of` (exclude future)
- Reconstruct spend, outcomes, primary/secondary, meets_limit per arm
- Pool multi-delivery arms only when measurement definitions are compatible
- Attribute a single creative element only when `varied` isolates one factor
- Language comparisons can cross-check creative text when ads are available

### Proposed (`status=proposed`)

- `comparison_id: null`
- arms / varied / held_fixed / decision_rule required
- When request supplies prices: `estimated_cost_usd`, `available_for_test_usd`, `fits_budget`
- When request supplies result deadline + durations: `fits_deadline`
- Proposed test costs **never** reduce `unallocated_budget_usd`

---

## 6. Cache design

| Cache | Key | Contents |
|-------|-----|----------|
| AI response | provider + model + operation + prompt_version + payload hash | text/json + usage snapshot |
| Creative observation | media hashes + model + prompt_version + inspection params | timeless asset observations |

Both live under `code/caches/` (gitignored).

---

## 7. Token tracking

`UsageTracker` records per-call:

- provider, model, operation
- input/output/total tokens
- `usage_source`: `provider_reported` | `estimated` | `none`
- cache hits and errors

Deterministic fallback records **zero model calls** (usage source `none`). Mock usage is `estimated` and never claimed as provider-reported. Live costs are not fabricated.

---

## 8. Runtime trace design

Per-case JSON under a caller-supplied `trace_dir` (sample eval uses `code/caches/traces_phase4_samples/`):

- case_id, provider, model, mode
- evidence IDs
- tool names/arguments/result summaries
- model call counts, tokens, cache hits, estimated cost
- validation outcomes, errors/retries
- final structured result summary

Credentials are never recorded. Compatible in spirit with `agent_trace_instructions.md` (full coding-session export remains a submission packaging step).

---

## 9. Test commands

```text
# Full automated suite (Phase 2 + 3 + 4)
python -m unittest discover -s code/tests -v

# Phase 4 sample evaluation (deterministic; no paid calls)
python code/tools/phase4_sample_eval.py --mode deterministic --json-out code/caches/phase4_sample_eval_deterministic.json

# Mock-provider sample pass
python code/tools/phase4_sample_eval.py --mode mock --json-out code/caches/phase4_sample_eval_mock.json

# Single-case Phase 3 replay still available
python code/tools/replay_samples.py --all --json-summary
```

On Windows, `py` may replace `python`.

---

## 10. Known limitations

- No live multimodal inference was executed in the default Phase 4 completion run (no API credentials / `MARKETING_AI_ALLOW_PAID=0`).
- FFmpeg was not available on the completion host; frame extraction remains implemented but blocked until installed.
- Creative/comparison **narratives** are evidence-grounded heuristics (+ optional AI); they are not required to match sample wording verbatim.
- Scored 500-row `output.csv` and the full official evaluator are deferred to later phases.
- Optional SDKs (`openai`, `google-genai`, `Pillow`) improve live/multimodal paths but are not required for automated tests.

---

## 11. Integration

```python
from marketing import run_case_pipeline, decide_case

plan = run_case_pipeline("case_01", prefer_sample=True, use_multimodal=False)
row = plan.as_csv_row()  # eight official columns
# Allocations still match decide_case(...).allocations_json()
```

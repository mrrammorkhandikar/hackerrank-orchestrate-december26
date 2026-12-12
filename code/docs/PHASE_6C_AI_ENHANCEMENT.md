# Phase 6C — Real AI Enhancement, Multimodal Intelligence and Submission Hardening

**Challenge:** HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*  
**Mode for this document:** Preparation complete; **live AI pilot not executed** (awaiting explicit user authorization).

---

## 1. Baseline preservation

| Item | Value |
|------|-------|
| Location | `code/dev_outputs/phase6c_baseline_deterministic/` |
| Git commit | `e6f391a5479bbabafdd856be2482645c4db2ab6d` |
| Contents | `output.csv`, `evaluation/evaluation.md`, `evaluation/usage_report.md`, 500 traces, `scored_batch_summary.json`, `BASELINE_MANIFEST.json`, `RESTORE.md` |
| Root `output.csv` | **Not overwritten** during Phase 6C preparation |

Restore using `RESTORE.md` in that directory. Do not mix baseline artifacts with pilot outputs under `code/dev_outputs/phase6c_pilot/`.

---

## 2. AI execution path review (Task 2)

### What already contributed to decisions

- `interpret_request_with_ai` → validated constraints → `decide_for_context(external_constraints=...)`.
- Under default deterministic/fallback providers, interpretation returns `deterministic_fallback` and the regex/column constraint parser remains authoritative.
- Creative inspection observations **do** feed `build_creative_recommendations` (text, segments, peer assessments).

### What did **not** previously change recommendations via live AI

- Multimodal inspection defaulted to **off** (`use_multimodal=False`).
- Rationale was always the deterministic `_synthesize_rationale` string (no live synthesis).
- Therefore live providers, when unauthorized, generated **zero** model calls and did not alter financial outputs.

### Phase 6C changes

- Added `marketing/ai_synthesize.py` — AI may rewrite **rationale / creative note text only**; locked fields cannot be changed by the model.
- Structured multimodal image prompts + asset-level observation cache.
- Packaging allowlist + fresh staging + mandatory 500-trace coherence checks.

---

## 3. Provider readiness

| Check | Status |
|-------|--------|
| `google-genai` SDK | Installed |
| `openai` SDK | Installed |
| Pillow / OpenCV | Installed (OpenCV available; FFmpeg unavailable) |
| Credentials present | Yes (local `.env`; never printed) |
| `MARKETING_AI_ALLOW_PAID` | **0** (live blocked) |
| Model configured | `gemini-2.0-flash` (example; not assumed free) |
| Structured JSON | Supported via `generate_json` |
| Multimodal inputs | Gemini/OpenAI image path parts |
| Usage / retries / timeouts | Configured via env |

### PowerShell configuration (placeholders only)

```powershell
Copy-Item .env.example .env
# Edit .env locally:
# MARKETING_AI_PROVIDER=gemini
# MARKETING_AI_MODEL=<your-model-id>
# MARKETING_AI_ALLOW_PAID=0
# GOOGLE_API_KEY=<your-key>
# OPENAI_API_KEY=<your-key>

$env:MARKETING_AI_PROVIDER = "gemini"
$env:MARKETING_AI_MODEL = "<your-model-id>"
$env:MARKETING_AI_ALLOW_PAID = "0"
$env:GOOGLE_API_KEY = "<your-key>"

py code/tools/provider_readiness.py
```

Do **not** set `MARKETING_AI_ALLOW_PAID=1` or pass `--allow-paid` until explicitly authorized.

---

## 4. Creative inspection strategy

1. Classify assets: text-only / single image / carousel / video / peer.
2. Cache timeless observations by **content hash + provider + model + prompt version + inspection params**.
3. Never cache case-specific performance conclusions for reuse across cases.
4. Images: send actual bytes (or path) to a capable model; structured JSON observations; mark `image_bytes_provided_to_model`.
5. Videos: FFmpeg preferred; **OpenCV fallback** for metadata + still frames; associate observations with timestamps; no audio claims without audio inspection; no motion claims from a single frame.
6. Filenames are never treated as visual evidence.

---

## 5. Pilot selection (12 cases)

Reproducible method: `stable_sha256_phase6c-pilot-v1` with diversity buckets.

```powershell
py code/tools/select_pilot_cases.py --target 12 --json-out code/dev_outputs/phase6c_pilot/pilot_cases.json
py code/tools/prepare_phase6c_pilot.py
```

Outputs land under `code/dev_outputs/phase6c_pilot/` (gitignored). See `pilot_plan.json` and `RUN_PILOT.ps1`.

### Cost / usage controls (planned)

| Control | Proposed value |
|---------|----------------|
| Max model calls | 80 |
| Max estimated cost | $5.00 (hard stop; pricing may still be unknown) |
| Concurrency | 1–2 |
| Retries | 2 with backoff |
| Estimated cost | **Unknown** until provider pricing is verified |

Live pilot command is prepared in `RUN_PILOT.ps1` but must not run without authorization.

---

## 6. Pilot evaluation design

Compare deterministic baseline rows vs AI-enhanced pilot rows for the same 12 case IDs:

| Dimension | Method |
|-----------|--------|
| Allocation / metrics / budget | Exact equality vs deterministic engine |
| Creative semantics | Manual/heuristic: only credit verified inspections |
| Specificity / completeness | Rubric; longer ≠ better |
| Hallucinations | Count unsupported claims |
| Runtime / tokens / cost | From traces + usage tracker |
| Unresolved visual checks | Report separately; never unconditional PASS without verification |

Final provider choice must be based on demonstrated improvement, not merely successful API calls.

---

## 7. Packaging fixes

`code/tools/prepare_submission.py` now:

- Uses an **allowlist** of solution files/dirs
- Requires **fresh** staging (deletes stale stage dir)
- Requires evaluation reports + exactly **500** scored traces with case-ID coherence
- Rejects nested ZIPs, dataset files, credentials, caches, checkpoints, `dev_outputs`
- Scrubs machine-specific absolute paths from staged JSON
- Refuses `build-code-zip` when validation fails

```powershell
py code/tools/prepare_submission.py stage --stage-dir submission-stage --fresh
py code/tools/prepare_submission.py validate-stage --stage-dir submission-stage
# Do not finalize code.zip until authorized:
# py code/tools/prepare_submission.py build-code-zip --force
```

---

## 8. Clean-environment reproducibility

Extracted `code.zip` layout (no enclosing `code/` folder):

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

Dataset discovery still walks upward for `AGENTS.md` + `dataset/`. When running an extracted archive alone, pass `--repo-root` to the original challenge checkout that contains `dataset/`.

Dependencies declared in `requirements.txt` include `opencv-python-headless` when video OpenCV fallback is required.

---

## 9. Development transcript

- Append-only `log.txt` at repo root (gitignored)
- Stage real exports under `agent-trace/cursor/` and `agent-trace/chatgpt/`
- Cursor transcripts typically live under the project `agent-transcripts/` folder after sessions close
- Do not fabricate conversation history

---

## 10. Test results

| Suite | Result |
|-------|--------|
| `py -m unittest discover -s code/tests -q` | **163 OK** |
| Sample allocation regression | **37 / 37** semantic (amounts+placements); **36 / 37** exact JSON string (`case_01` list order only) |
| Packaging stage validate (`phase6c_stage_smoke`) | **ok** |
| Root `output.csv` vs baseline hash | **unchanged / match** |
| Live AI pilot | **not executed** |

---

## 11. Remaining blockers / required user actions

1. **Authorize** live AI pilot (provider, model, max cost, max calls).
2. Optionally install FFmpeg for richer video tooling (OpenCV fallback already works).
3. Export Cursor / ChatGPT coding sessions into `agent-trace/` (do not fabricate).
4. After a successful AI-enhanced full run (if authorized), regenerate evaluation reports and package submission.
5. Verify live model pricing before raising cost caps.

**Stop condition:** Phase 6C preparation complete; waiting for explicit authorization before any live API pilot.

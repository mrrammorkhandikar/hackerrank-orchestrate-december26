# Phase 6C — Live Pilot Report

**Status:** Security audit + provider readiness + cost-control fixes complete.  
**Live smoke / 12-case pilot:** **NOT EXECUTED** — waiting for explicit user authorization and confirmation that the historically exposed key was revoked.

---

## 1. Redacted security audit

### Findings

| Finding | Path / identifier | Category | Notes |
|--------|-------------------|----------|-------|
| Non-empty `GOOGLE_API_KEY` introduced in `.env.example` | commit `7d0ddce7f79eaa4a3284a287d0b11010191edd1e` | Google API key (long opaque secret, len=53) | Subsequently cleared in `9fa100dd841270720ab506d94a132e6ed2895c4a` |
| Same historical secret still reachable in git history | `origin/main` ancestor includes `7d0ddce` | Google API key in VCS history | **Do not rewrite history / force-push** per instructions; revoke the key instead |
| Local copy of historical value in staged smoke artifact | `code/dev_outputs/phase6c_stage_smoke/.env.example` (gitignored) | Google API key | Fingerprint matched history blob; **scrubbed to empty** during this audit |
| Current working `.env` | `.env` (gitignored, untracked) | Google API key present locally | Fingerprint **differs** from historical exposure (suggests rotation); value never printed |
| HEAD `.env.example` | `.env.example` | placeholders | `GOOGLE_API_KEY=` and `OPENAI_API_KEY=` empty |
| Tracked tree secret-pattern scan | all tracked files | AIza / sk- / Bearer / PEM | **No matches** |

### Verification checklist

| Check | Result |
|-------|--------|
| `.env` ignored (`git check-ignore`) | Pass |
| `.env` untracked | Pass |
| `.env.example` empty / safe placeholders at HEAD | Pass |
| Staging/packaging rejects `.env` | Pass (`prepare_submission.py`) |
| Staging rejects non-empty API key lines in `.env.example` | Pass (added this phase) |
| `code.zip` allowlist excludes credentials, caches, `dev_outputs` | Pass (by design; no final archive built) |
| `chat_transcript.zip` contents are only `log.txt` + `agent-trace.zip` | Pass (by SUBMISSION contract; no archive built) |
| Runtime traces omit credential-like tool args (`key`/`token` filtered) | Pass (`marketing/trace.py`) |
| Old exposed key revoked by user | **PENDING USER CONFIRMATION** |

### Not done (by restriction)

- No `git filter-repo` / history rewrite  
- No force-push  
- No final `code.zip` / `chat_transcript.zip`  
- No HackerRank upload  

---

## 2. Selected provider and model

| Item | Value |
|------|-------|
| Provider | Google Gemini (`google-genai` 3.9.0 installed) |
| Selected model | **`gemini-2.5-flash-lite`** |
| Fallback if unavailable | `gemini-3.1-flash-lite` (requires re-authorization if used) |
| Rejected | `gemini-2.0-flash` — shut down **2026-06-01** (Google deprecations docs) |
| Multimodal | Yes (image bytes via `Part.from_bytes`) |
| Structured JSON | Yes (`generate_json` + parse) |
| Local credential presence | Yes (redacted) |
| `MARKETING_AI_ALLOW_PAID` | **0** (live blocked until authorization) |

### Pricing source and date

- Source: https://ai.google.dev/gemini-api/docs/pricing  
- Retrieved: **2026-12-12**  
- `gemini-2.5-flash-lite` paid tier: **$0.10 / 1M input** (text/image/video), **$0.40 / 1M output** (incl. thinking)

### Quotas / rate limits (public docs; not account-specific)

- Free vs paid tiers differ; account-specific RPM/RPD were **not** queried (would be a live API/console call).  
- Pilot configured for **concurrency=1**, **max_retries=2**, stop on repeated quota errors.

---

## 3. Pilot cost controls (verified enforceable)

| Control | Proposed | Enforcement |
|---------|----------|-------------|
| Max model calls | 80 | `SpendGuard.authorize_live_call()` **before** each live request **including retries** |
| Max estimated API spend | $5 USD | Pre-request conservative reserve using catalog rates; refuses start if pricing unknown |
| Concurrency | 1 | `RUN_PILOT.ps1` / CLI `--max-concurrency 1` |
| Max retries | 2 | CLI + provider retry loop (each attempt counts toward call budget) |
| Output bound | 1024 tokens | `MAX_OUTPUT_TOKENS` on Gemini `GenerateContentConfig` |

Conservative upper bound for ≤54 planned calls @ catalog rates: **~$0.15** (well under $5).  
Unknown-cost models are **not** treated as a reliable hard cap — batch start raises if `--max-estimated-cost` is set without catalog pricing.

Shared budget across all 12 cases: single `main.py --cases …` process (not per-case resets).

---

## 4. Pilot case IDs (prepared)

`case_85`, `case_88`, `case_121`, `case_192`, `case_297`, `case_300`, `case_407`, `case_477`, `case_520`, `case_539`, `case_553`, `case_640`

Artifacts: `code/dev_outputs/phase6c_pilot/pilot_plan.json`, `RUN_PILOT.ps1`, `pilot_case_ids.txt`  
Baseline preserved at: `code/dev_outputs/phase6c_baseline_deterministic/` (root `output.csv` not overwritten)

---

## 5. Actual execution results

**Blocked — not run.**

Awaiting:

1. Explicit confirmation that the key exposed in commit `7d0ddce` has been **revoked** in Google AI Studio / Cloud.  
2. Explicit authorization of: provider=`gemini`, model=`gemini-2.5-flash-lite`, max spend=`$5`, max calls=`80`.

---

## 6–12. Deferred until after live pilot

- Model calls / token usage / estimated expenditure  
- Deterministic vs AI-enhanced comparison  
- Visual inspection findings  
- Hallucinations / financial violations  
- Recommended final configuration  
- Estimated cost of targeted 500-case hybrid run  
- Remaining limitations from live evidence  

---

## Automated tests (this phase)

```text
py -m unittest discover -s code/tests -q
→ 168 tests OK (after SpendGuard / packaging tests; prior full run)
```

Re-run after `--cases` addition completed successfully for a 2-case deterministic smoke (`case_85,case_88`) with provider fallback (no paid calls).

---

## Recommended next step

Reply with authorization in this form (example):

> I confirm the historically exposed Google API key from commit 7d0ddce is revoked.  
> I authorize a live Gemini pilot using `gemini-2.5-flash-lite`, max 80 model calls, max $5 USD estimated spend, concurrency 1.

Then the agent will: one multimodal smoke test → verify image bytes / structured output / usage / redaction / cost tracking → run `RUN_PILOT.ps1` → compare to baseline → finalize this report.

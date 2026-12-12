# Phase 6D.1 — Final Semantic Corrections and Regression Validation

**Status:** Corrected candidate validated — **GO for Phase 6E packaging** (after operator promotion).  
**Stop point:** Report + candidate ready; **no commit / push / ZIP / HackerRank upload**.  
**Date:** 2026-12-13 (UTC session 2026-12-12T19:xxZ)

---

## Verdict

| Check | Result |
|-------|--------|
| Hybrid `live_run_v2` preserved (root `output.csv` untouched) | Pass — SHA256 `cfc14948…bd8a8` |
| Financial field fingerprint unchanged | Pass — `b91c059a…20f85` |
| Independent evaluator on corrected 500-case candidate | **500 PASS / 0 FAIL** |
| Unit tests | **192 OK** |
| Sample allocation regression | **37/37 exact** |
| Semantic audit defects (27 material + 4 partial) | Resolved |
| New paid API calls | **0** |
| Phase 6E | **GO** |

---

## 1. Preserved hybrid baseline

| Artifact | Location / value |
|----------|------------------|
| Selected hybrid CSV | `code/dev_outputs/phase6d_hybrid_candidate/live_run_v2/output_candidate.csv` |
| Root `output.csv` (unchanged) | SHA256 `cfc14948a7e6c4d4bf6195a89c7a36b6eb370fddf36d152dcfe530772c2bd8a8` |
| Preserved copy + fingerprint | `code/dev_outputs/phase6d1_preserved_hybrid/` |
| Financial fingerprint | `b91c059ab81002101049f62e708842ac6160ec3f37731ef97b77d65dce320f85` |
| Hybrid traces | `code/caches/traces/scored/` (source for retained rows) |
| Semantic audit commit | `c55687293444796f6ce3732767e18a69da4b154d` |

Root `output.csv` was **not** overwritten. Corrected artifacts live only under the gitignored candidate directory.

---

## 2. Root causes

| Defect | Root cause |
|--------|------------|
| **A. Cup/flavor still template** | `recommendations_from_still_or_image` matched `\bstill\b`, so “spend **still** makes sense” triggered a CHAGEE-style cup/flavor recommendation on unrelated creatives. |
| **B. case_236 empty video opening** | Segment/opening fallback ran only when **no** funded ads existed. Funded `ad_12` has empty `media_path` / 0 segments; usable clip + segments are on other campaign ads (e.g. `ad_13`). |
| **C. 19 peer null references** | Peer catalog ads rarely appear in delivery-grouped `decision.candidates`, so `peer_assessments` was empty; peer borrow emitted a generic incentive line with `reference: null`. Peer catalog CTA/copy was never inspected on the deterministic path. |
| **D. case_642/643 language partial** | Language alignment triggered only on `language\|translation\|locale`, missing English/Spanish arm wording; Latin script was previously labeled generically without an explicit audience-setting comparison. |
| **E. case_282/518 change-evidence partial** | Unallocated rationales explained rejections but used a generic “pending secondary / A/B” closer instead of conditions grounded in the actual missing confirmations, eligibility, and net-value gaps. |

---

## 3. Modified files

| File | Change |
|------|--------|
| `code/marketing/recommendations.py` | Visual-still matcher; evidence-grounded image recs; peer citation/disclosure; language alignment; segment ads + stats-vs-visual distinction |
| `code/marketing/peers.py` | Assess `ctx.peer_ads` catalog peers; always extract CTA/copy observations |
| `code/marketing/pipeline.py` | Opening fallback when funded ads lack segments; peer catalog wiring; grounded unallocated change-evidence |
| `code/marketing/creative/text.py` | Language guess no longer equates Latin script with English |
| `code/tests/test_phase6d1_semantic_corrections.py` | Positive/negative regressions for A–E |
| `code/tools/run_phase6d1_semantic_corrections.py` | Reproducible deterministic regen + financial merge |
| `code/docs/_phase6d1_preserve_fingerprint.py` | Hybrid fingerprint preservation helper |
| `code/docs/_phase6d1_validate_candidate.py` | Post-regen semantic spotcheck |
| `code/README.md` | Phase 6D.1 reproduction commands |

Dataset / sample expected outputs / evaluator hard checks: **unchanged**.

---

## 4. Tests added

`code/tests/test_phase6d1_semantic_corrections.py` (10 tests):

- Spend-still **not** visual; shoe-still **is** visual without cup template; explicit cup path retained  
- Peer citation required or honest disclosure; catalog peers yield observations  
- Latin script ≠ English; language alignment compares audience setting (`case_642`)  
- Video opening from campaign segment ads when funded lacks media (`case_236`)  
- Full unallocated states explicit change condition (`case_282`)  
- Peer case grounded reference + no cup FP (`case_68`)

Case IDs appear **only** in tests / audit / regen selection — not in production decision logic.

---

## 5. Before / after examples

### A — case_68 (still FP + peer)

**Before:** cup-count/flavor still template + peer row `reference: null` (“bundled peer incentive”).  
**After:** no cup template; peer `reference: peer:ad_95 | CTA=Get Directions` with client-owned adaptation language; do not fund peer.

### B — case_236

**Before:** `creative_recommendations_json=[]`; rationale admitted visuals/segments not inspected.  
**After:** `video opening` with `reference: 00:03–00:04` from segment report on a campaign ad with media; financial allocation still `ad_12@$130`.

### C — peer family (19)

**Before:** generic null-reference incentive.  
**After:** cited peer CTA/offer/copy (or explicit unavailability disclosure). Never funded.

### D — case_642 / case_643

**Before:** video-opening only.  
**After:** `language alignment` comparing creative signal vs `audience=es-US`, stating Latin script is not proof of English, plus retained segment opening.

### E — case_282 / case_518

**Before:** weak generic change sentence.  
**After:** “Additional evidence that would change the plan: confirmed primary …; eligible approved scope …; reconstructed positive net contribution …”.

---

## 6. Per-case resolution table

Status after candidate validation:

| case_id | Defect class | Resolution |
|---------|--------------|------------|
| case_236 | Video opening / question completeness | PASS — timestamped opening from segment evidence |
| case_68, 72, 106, 131, 160, 170, 176, 190, 193, 229, 283, 300, 331, 359, 371, 377, 384, 494, 601 | Peer inspiration + still FP | PASS — grounded peer citation; cup template removed |
| case_78, 107, 188, 275, 588, 596, 610 | Still FP only | PASS — cup template removed / inventory still when appropriate |
| case_642, 643 | Language partial | PASS — explicit creative vs audience language alignment |
| case_282, 518 | Unallocated change-evidence partial | PASS — rejection-grounded change conditions |

Full-scored cup-template scan: **0** false cup/flavor rows remaining.

---

## 7. Regeneration workflow

```bash
set MARKETING_AI_ALLOW_PAID=0
python code/tools/run_phase6d1_semantic_corrections.py
```

Behavior:

1. Load preserved hybrid CSV (financial authority).  
2. Select affected cases via audit sets + feature detectors (cup FP / peer null / listed partials).  
3. Re-run `run_case_pipeline(..., force_deterministic_provider=True, ai_routing="off")` — **no paid AI**.  
4. Merge: lock `allocations_json`, `unallocated_budget_usd`, `decision_metrics_json`, `comparisons_json` from hybrid; take creative / rationale / evidence_refs from deterministic regen.  
5. Retain 469 hybrid rows (including genuine Gemini rationale/creative) unchanged.  
6. Write 500 matching traces under the candidate dir.

| Metric | Value |
|--------|------:|
| Regenerated deterministically | **31** |
| Retained hybrid AI outputs | **469** |
| New paid calls | **0** |

---

## 8. Financial fingerprint comparison

| Field | Hybrid | Phase 6D.1 candidate |
|-------|--------|----------------------|
| Output SHA256 | `cfc14948…bd8a8` | `e9a84806…90b7` (creative/rationale changed) |
| Financial fingerprint | `b91c059a…20f85` | `b91c059a…20f85` **identical** |
| Allocations / unallocated / decision_metrics changed | — | **0** |
| Comparisons locked from hybrid | — | Yes |

---

## 9. Full validation results

| Gate | Result |
|------|--------|
| Unit tests (`python -m unittest discover -s code/tests -q`) | **192 OK** |
| Sample replay (`replay_samples.py --all`) | **37/37 exact** allocations; 0 budget/eligibility/secondary violations |
| Independent evaluator | **500 PASS / 0 FAIL** (`evaluation/evaluation.md`) |
| Unique scored requests | 500 |
| CSV schema / JSON fields | Valid |
| Eligibility / cap / cutoff / secondary hard violations | 0 |
| Matching runtime traces | **500** |
| Semantic spotcheck (`_phase6d1_validate_candidate.py`) | 0 fails |

---

## 10. AI usage accounting

- Phase 6D hybrid paid ledger remains authoritative for the **469** retained AI-authored rows (**263** successful Gemini calls ≈ **$0.42**).  
- Phase 6D.1 added **0** paid calls / **0** tokens.  
- Candidate `evaluation/usage_report.md` records the regen/evaluator zeros and points at the preserved hybrid ledger — **no double-counting**.

---

## 11. Candidate artifact locations (gitignored)

```text
code/dev_outputs/phase6d1_preserved_hybrid/
  hybrid_fingerprint.json
  output_selected_hybrid.csv
  sample_failing_cases_before.json

code/dev_outputs/phase6d1_semantic_candidate/
  output_candidate.csv
  regen_manifest.json
  validation_spotcheck.json
  independent_evaluation_summary.json   # if written
  traces/scored/*.json                  # 500
  evaluation/evaluation.md
  evaluation/evaluations.json
  evaluation/usage_report.md
```

Promote to root `output.csv` / `code/caches/traces/scored/` / `code/evaluation/` only in Phase 6E.

---

## 12. Remaining limitations

- Regenerated rationales for the 31 cases are **deterministic** (hybrid Gemini prose for those IDs was replaced for internal consistency with corrected creatives).  
- Segment recommendations cite **performance windows**, not invented frame/audio details.  
- Language detection remains heuristic (markers / script); uncertainty is disclosed when undetermined.  
- Peer numerical benchmarks remain refused unless comparability triad holds (unchanged discipline).  
- FFmpeg absence still limits true video semantics to OpenCV stills where used.

---

## 13. GO / NO-GO for Phase 6E

**GO for Phase 6E packaging**, contingent on operator promotion of  
`code/dev_outputs/phase6d1_semantic_candidate/` → root submission artifacts, then archive/upload steps in `SUBMISSION.md`.

Do **not** commit, push, or upload from this phase alone.

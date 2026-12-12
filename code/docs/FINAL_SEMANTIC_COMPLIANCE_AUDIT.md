# Final Semantic Compliance Audit — Phase 6D `live_run_v2`

**Audit mode:** read-only (no paid AI, no `output.csv` / dataset / evaluator edits, no commit/push/package)  
**Selected artifacts:** root `output.csv` (= `code/dev_outputs/phase6d_hybrid_candidate/live_run_v2/output_candidate.csv`)  
**SHA256:** `cfc14948a7e6c4d4bf6195a89c7a36b6eb370fddf36d152dcfe530772c2bd8a8`  
**Matching traces:** `code/caches/traces/scored/` (500 JSON)  
**Contracts:** `problem_statement.md`, `dataset/output_json.md`  
**Date:** 2026-12-12

---

## Verdict

**Do not proceed directly to Phase 6E.** Material **observed output** failures exist on creative/semantic deliverables (allocations and financial metrics remain locked and clean).

| Area | Observed result |
|------|-----------------|
| Allocations / unallocated identity / secondary limits | No material failures in this audit (consistent with Phase 6D independent eval: 500 PASS financial) |
| Completed A/B (`status=analyzed`) | **96/96** structured with arms, varied, held_fixed, and both-metric findings |
| Proposed tests with request pricing | **14/14** have `estimated_cost_usd`, `available_for_test_usd`, `fits_budget`, decision rules; costs = 2×per-arm + fee |
| Peer numerical benchmarks | Correctly **not** used as numerical targets when incomparable |
| Video / peer creative citation quality | **Material failures** (below) |

**Smallest generalizable fixes (then re-export creative fields; paid AI not required for these):**

1. Tighten still/image matcher (`\bstill\b` → visual-still phrasing) — fixes mismatched “framing/cup count / flavor” copy.  
2. When opening/segment guidance is requested, use campaign ads that actually have media/segments (not only the funded ad with empty `media_path`).  
3. Peer-inspiration recs must cite a real peer observation in `reference` / `proposed_change` (fail closed if peer media not inspected).

---

## Method

1. Confirmed selected `live_run_v2` hash match between root `output.csv` and candidate `output_candidate.csv`.  
2. Classified scored requests by question signals (peer, language, video, completed A/B, proposed test + pricing, multi-variant, unallocated).  
3. Inspected **real** `output.csv` JSON cells + matching scored traces (not merely code-path existence).  
4. Separated **implementation-level concerns** from **observed output failures**.  
5. Reclassified first-pass false positives (e.g. “recommend an A/B test” ≠ completed comparison).

Supporting scratch: `code/docs/_final_semantic_audit_readonly.py`, `_final_semantic_audit_findings.json`, `_final_semantic_audit_deep.py`, `_final_semantic_audit_deep.json`.

### Applicability counts (scored set)

| Dimension | Applicable cases |
|-----------|-----------------:|
| Peer (engagement-target / peer creative) | 19 |
| Language | 6 |
| Video / opening / playback / segment | 38 (31 strict timestamp/portion asks) |
| Completed A/B in output (`analyzed`) | 96 |
| Proposed test with extractable pricing | 14 |
| Multi-variant (named `ad_*` ≥2 or explicit multi) | 26 |
| Unallocated > 0 (emphasized asks / large remainder) | 83 sampled for explanation quality |

---

## Implementation-level vs observed output

| Concern | Layer | Notes |
|---------|-------|-------|
| `\bstill\b` matches “spend **still** makes sense” | **Implementation → observed** | Emits CHAGEE-style “cup count / flavor” template on non-cup campaigns. Present in baseline and hybrid. |
| `ad_12` empty `media_path`; segments on `ad_13` only | **Implementation → observed** | Opening/segment advice skipped for funded ad; `case_236` creative stays `[]`. |
| Peer borrow template without observations | **Implementation → observed** | All 19 peer asks: peer-inspired row has `reference: null` and generic “bundled peer incentive”. |
| Financial lock / AI rationale nondeterminism | Implementation only | Not treated as output failure here; money fields unchanged vs baseline. |
| FFmpeg missing / OpenCV stills only | Implementation limitation | **No positive unsupported audio claims** found in audited video outputs. |
| Evaluator 500 PASS | Complementary | Does not substitute for creative-citation / timestamp semantic checks in this audit. |

---

## Dimension summaries

### 1. Peer numerical benchmark comparability

**Contract:** Use peer performance as a benchmark only when goal, audience, and measurement window are comparable.

**Observation:** All 19 peer engagement-target questions **refuse** setting a peer numerical target (PASS on benchmark misuse). No case claims a fair peer CPA/benchmark without the triad.

**Related output failure:** Same cases still fail the *inspiration citation* deliverable (see table) and often carry the false “cup count” still template.

### 2. Creative language vs audience language

**Contract:** Check both ad-copy language and audience language setting.

| case_id | Status | Notes |
|---------|--------|-------|
| case_388, case_455, case_640, case_641 | PASS | `language alignment` with `creative=…; audience=…` |
| case_642, case_643 | PARTIAL | Spanish/English arms + routing audit answered; creative row is video-opening only (audience language setting not paired) |

### 3. Completed A/B comparisons

**Contract:** Isolation via `varied` / `held_fixed`; both-arm metrics in findings.

**Observation:** **96/96** `analyzed` objects pass structural + both-metric checks.  
First-pass “FAIL” on case_91/113/374/490/592/598 were **false positives** (questions ask to *recommend* an A/B; outputs correctly emit `proposed` only).

### 4. Video details

**Contract:** Real frame/segment evidence, timestamps/windows from video start; no unsupported audio.

| Status | Cases |
|--------|-------|
| PASS (timestamp present, no bad audio) | Most strict video/portion asks (e.g. case_71, 86, 126, 127, 216, 246, 249, 268, 376, 379, 391, 394, 397, 435, 456, 536, 612, 627, 642, 643) |
| FAIL | **case_236** — asks clip + video segment report for opening of later test; `creative_recommendations_json=[]`; rationale: “Visual details of the clip and video segment report were not actually inspected.”; proposed opening test lacks timestamp |
| N/A / not timestamp-required | Image/thumbnail/handoff matches (e.g. case_78, 93, 241, 305, 409, 454, 455, 579, 588) |

### 5. Multi-variant coverage

**26/26** questions naming ≥2 `ad_*` IDs cover those IDs in metrics/creative/rationale/comparisons. **PASS.**

### 6. Proposed tests (costs, fees, timing, remaining budget, decision rules)

All **14** pricing-extractable requests:

| case_id | per-arm / fee | estimated | available (= unallocated) | fits_budget |
|---------|---------------|-----------|---------------------------|-------------|
| case_91 | 24 / — | 48 | 27 | false |
| case_113 | 24 / — | 48 | 65 | true |
| case_121 | 27 / 6 | 60 | 62 | true |
| case_122 | 27 / — | 54 | 37 | false |
| case_153 | 24 / 12 | 60 | 43 | false |
| case_182 | 24 / 12 | 60 | 63 | true |
| case_233 | 32 / — | 64 | 44 | false |
| case_352 | 32 / — | 64 | 71 | true |
| case_374 | 20 / 16 | 56 | 37 | false |
| case_414 | 27 / 6 | 60 | 41 | false |
| case_446 | 27 / — | 54 | 54 | true |
| case_490 | 28 / — | 56 | 41 | false |
| case_592 | 28 / — | 56 | 57 | true |
| case_598 | 20 / 16 | 56 | 65 | true |

Decision rules include primary + secondary limit language; `unallocated_budget_usd` not reduced by test media cost. **PASS** for this dimension.

### 7. Client question completeness

Most applicable cases answer funding + constraints. Material gaps:

- **case_236:** opening recommendation from clip/segment missing.  
- **19 peer asks:** “cite the detail that inspired it” not satisfied (`reference: null`, generic incentive line).

### 8. Unsupported / unallocated spending

Unallocated remainders generally explained (caps, ineligible, pending, no positive contribution).  
**PARTIAL:** case_282, case_518 — explain *why* fully unallocated but weak on *what additional evidence would change the plan* despite ask language.

---

## Per-case audit table (material + notable)

Status legend: **PASS** / **PARTIAL** / **FAIL**. Severity: none / low / medium / high / critical.

| case_id | requirement | evidence | output observation | status | severity | recommended correction |
|---------|-------------|----------|-------------------|--------|----------|------------------------|
| case_236 | Video timestamps / segment windows / frame observations | Q: use clip + video segment report for opening of later test; `problem_statement` creative citation rules | `creative_recommendations_json=[]`; rationale admits visuals not inspected; proposed opening test has no `reference` timestamp; trace: funded `ad_12` media empty, 0 segments (segments exist on `ad_13`) | FAIL | high | When opening/segment asked, inspect ads with media/segments in campaign; emit timestamped creative rec |
| case_236 | Client question completeness | Same deliverable | Booking answered; opening-from-clip deliverable unanswered | FAIL | high | Same as above |
| case_68 | Peer numerical benchmark comparability | Q: use New Balance for engagement target? | Refuses peer numerical target (no NB data / not comparable) | PASS | none | None |
| case_68 | Peer creative inspiration + citation | Q: suggest idea from peer creative and cite detail | Peer row: generic bundled incentive, `reference: null`; also false “cup count/flavor” still template | FAIL | high | Cite inspected peer detail; stop `\bstill\b` FP template |
| case_72 | Peer inspiration + citation | Same pattern | Same: null peer reference + cup template | FAIL | high | Same generalizable fixes |
| case_106 | Peer inspiration + citation | Same pattern | Same | FAIL | high | Same |
| case_131 | Peer inspiration + citation | Best Buy peer ask | Same | FAIL | high | Same |
| case_160 | Peer inspiration + citation | Lindt peer ask | Same | FAIL | high | Same |
| case_170 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_176 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_190 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_193 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_229 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_283 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_300 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_331 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_359 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_371 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_377 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_384 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_494 | Peer inspiration + citation | Same family | Same | FAIL | high | Same |
| case_601 | Peer inspiration + citation | Dunkin’ peer ask | Refuses Dunkin’ target (PASS on benchmark); peer cite still null + cup template | FAIL | high | Same |
| case_78 | Creative language vs mismatched still template | Q contains “still makes sense” / inventory still match | Emits framing/cup count template inappropriate to shoe creative | FAIL | medium | Tighten still/image trigger regex |
| case_107 | Mismatched still template | `\bstill\b` FP | Cup/flavor template in creative_recommendations | FAIL | medium | Same |
| case_188 | Mismatched still template | `\bstill\b` FP | Cup/flavor template | FAIL | medium | Same |
| case_275 | Mismatched still template | `\bstill\b` FP | Cup/flavor template | FAIL | medium | Same |
| case_588 | Mismatched still template | `\bstill\b` FP | Cup/flavor template (image/handoff case) | FAIL | medium | Same |
| case_596 | Mismatched still template | `\bstill\b` FP | Cup/flavor template | FAIL | medium | Same |
| case_610 | Mismatched still template | `\bstill\b` FP | Cup/flavor template | FAIL | medium | Same |
| case_388 | Creative vs audience language | Language/caption comparison | `creative=latin_script; audience=en-IN` | PASS | none | None |
| case_455 | Creative vs audience language | Same | Same pattern | PASS | none | None |
| case_640 | Creative vs audience language | Telugu/English | `audience=te-IN` with language alignment | PASS | none | None |
| case_641 | Creative vs audience language | Telugu/English | Same | PASS | none | None |
| case_642 | Creative vs audience language | English/Spanish same video + Spanish routing audit | Spanish audit answered; creative is video opening `00:00–00:06.2` without audience-language pair | PARTIAL | low | Optionally add audience language setting alongside Spanish arm note |
| case_643 | Creative vs audience language | Same | Same | PARTIAL | low | Same |
| case_41 | Completed A/B isolation + both-arm metrics | `ab-test_41` in output | arms, varied, held_fixed, finding with both metrics | PASS | none | None |
| *(+95 other analyzed)* | Completed A/B | `comparisons_json` analyzed | All pass structure + both-metric finding checks | PASS | none | None |
| case_91 | Proposed test pricing / decision rule | ≥$24/arm; rollout then test slot | proposed with est=48, avail=27, fits=false, decision_rule primary+secondary | PASS | none | None |
| case_374 | Proposed test + setup fee | $20/arm + $16 fee | est=56, avail=37, fits=false | PASS | none | None |
| case_598 | Proposed test + setup fee | Same pricing family | est=56, avail=65, fits=true | PASS | none | None |
| case_249 | Video timestamp / opening | Seattle cuts + comparison | Timestamped creative / segment-grounded content present | PASS | none | None |
| case_71 | Video / clip framing | California clips | Timestamp present; no audio invention | PASS | none | None |
| *(multi-variant named ads)* | Coverage of requested variants | 26 cases with ≥2 `ad_*` in Q | 26/26 covered in output | PASS | none | None |
| case_282 | Unallocated explanation | Full budget unallocated; ask language | Explains no eligible confirmed placement; weak on “what evidence would change” | PARTIAL | medium | Add explicit next-evidence sentence |
| case_518 | Unallocated explanation | Full budget unallocated | Explains ineligible/unconfirmed; weak change-the-plan sentence | PARTIAL | medium | Same |
| case_91 *(reclass)* | Completed A/B required? | Q recommends text-only A/B | Only `proposed` present — correct | PASS | none | N/A (not a completed-test ask) |

**False-positive FAIL reclass (not defects):** case_91, case_113, case_374, case_490, case_592, case_598 — “A/B test” language is propose-forward; outputs correctly omit `analyzed`.

---

## Smallest generalizable fixes

| Fix | Touchpoint | Affected case IDs | Paid AI needed? |
|-----|------------|-------------------|-----------------|
| **A.** Replace `\bstill\b` still/image trigger with visual-still patterns (`the still`, `product still`, `matched still`, `image still`, etc.); keep `\bcup\b` / framing only for true framing asks | `code/marketing/recommendations.py` → `recommendations_from_still_or_image` | **26** cup-template FPs: case_68, 72, 78, 106, 107, 131, 160, 170, 176, 188, 190, 193, 229, 275, 283, 300, 331, 359, 371, 377, 384, 494, 588, 596, 601, 610 (includes the 19 peer set) | No — deterministic re-export |
| **B.** For opening/timestamp/segment questions: if funded ad lacks media/segments, fall back to other campaign client ads with video segments/media; always emit timestamp/`reference` when segments exist | `build_creative_recommendations` (+ segment lookup) | **case_236** (primary); hardens other opening asks | No |
| **C.** Peer inspiration: require peer observation text in `reference`; if missing, run/inspect peer media or state that peer creative was unavailable — never generic null-reference incentive line when Q asks to cite detail | `recommendations_from_peer_borrow` / peer inspect path | **19** peer asks: case_68, 72, 106, 131, 160, 170, 176, 190, 193, 229, 283, 300, 331, 359, 371, 377, 384, 494, 601 | No if peer catalog text/CTA already inspectable without live multimodal |

After fixes: regenerate creative (± rationale) for affected IDs into a new candidate; keep financial lock; re-spot-check this audit table; then Phase 6E packaging.

---

## What is already submission-strong

- Budget identity and secondary-limit decisions (Phase 6D eval + this audit).  
- Completed comparison reconstruction quality (96 analyzed).  
- Proposed-test cost/feasibility fields vs `output_json.md`.  
- Multi-variant named-ad coverage.  
- No invented audio claims in video cases reviewed.  
- Peer **numerical** benchmark discipline (do not fund peers; do not set engagement targets from incomparable peers).

---

## Go / no-go for Phase 6E

**NO-GO for immediate Phase 6E packaging.**

Material semantic gaps are concentrated, generalizable, and fixable without paid AI. After fixes A–C and a deterministic creative re-export + short re-audit of the case IDs above, Phase 6E is appropriate.

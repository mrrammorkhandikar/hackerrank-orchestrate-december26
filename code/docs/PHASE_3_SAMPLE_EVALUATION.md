# Phase 3 · Sample Evaluation Report

**Challenge:** HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*  
**Phase:** 3 — Campaign Decision Engine and Budget Optimization  
**Evaluation date:** 2026-12-12  
**Fixture:** `dataset/sample_marketing_requests.csv` (37) vs `dataset/sample_output.csv`  
**Rule:** Sample outputs used for evaluation only — never as decision-engine inputs.

---

## Commands

```text
python -m unittest discover -s code/tests -v
python code/tools/replay_samples.py --all --json-summary
python code/tools/replay_samples.py --case case_01 --compare --verbose
```

---

## Automated tests

| Suite | Result |
|-------|--------|
| Phase 2 + Phase 3 unittest | **Ran 78 tests — OK** |
| Phase 2 preserved | 53 tests still present and passing |
| Phase 3 added | 25 tests in `code/tests/test_phase3_decision.py` |

---

## Sample replay summary

| Metric | Count / IDs |
|--------|-------------|
| Total sample cases processed | **37** |
| Successful executions | **37** |
| Runtime failures | **0** (`[]`) |
| Exact allocation matches | **37** (all case IDs) |
| Alternative allocations with demonstrated validity | **0** |
| Incorrect allocations | **0** |
| Budget violations | **0** |
| Eligibility violations | **0** |
| Secondary constraint violations | **0** |
| Metric reconstruction mismatches (confirmed value/status deltas > 0.05) | **0** |
| Unresolved request constraints | **0** after parser tightening (see notes) |

Exact match case IDs:

```text
case_01, case_02, case_03, case_04, case_05, case_06, case_07, case_08,
case_09, case_10, case_11, case_12, case_13, case_14, case_15, case_16,
case_17, case_18, case_19, case_20, case_21, case_22, case_23, case_24,
case_25, case_26, case_27, case_28, case_29, case_30, case_31, case_32,
case_33, case_34, case_35, case_636, case_637
```

Remaining failures by case_id: **none**.

---

## What was compared

For each sample case the harness compared:

- Eligibility / peer exclusion (via candidate classification + feasibility checks)
- Selected ad × scope combinations and allocated USD amounts
- `unallocated_budget_usd` identity vs request budget
- Primary / secondary metric values and statuses on overlapping decision-metric keys
- Secondary `meets_limit`
- Evidence cutoff behavior (pending/future not funded)
- Objective-consistent ranked funding under caps
- Request-constraint structuring (hold, net-value positivity, optional NL parses)

Rationale wording was **not** required to match worked plans.

---

## Notes on unresolved / LLM-bound work

Phase 3 does **not** synthesize creative recommendations or A/B comparison narratives (Phase 4). Several sample questions ask for stress-tests, copy quotes, or proposed opening-shot tests; those narrative fields remain empty arrays in the Phase 3 decision record by design.

Natural-language constraint parsing is conservative:

- Reliable column-derived rules (zero budget, `net_value` positivity) are applied.
- Ambiguous spend language is left unresolved rather than invented.
- No `case_id` hardcoding is used.

If future scored requests need free-form fixed bookings or multi-way discrete menus that cannot be recovered from scopes/limits alone, supply them through `RequestConstraints.from_external` / `decide_case(..., external_constraints=...)`.

---

## Honesty check

- Dataset files under `dataset/` were not modified.
- Sample gold outputs were not fed into the optimizer.
- Exact 37/37 allocation matches were reproduced with the ranked-greedy + evidence filters described in `PHASE_3_IMPLEMENTATION.md`.
- This does **not** claim scored-set (500) performance; scored evaluation is out of Phase 3 scope.

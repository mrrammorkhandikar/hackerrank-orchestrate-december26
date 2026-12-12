# Phase 3 · Campaign Decision Engine and Budget Optimization

**Challenge:** HackerRank Orchestrate December 2026 — *Are the Campaigns Working?*  
**Status:** Complete (decision engine + sample replay; no full LLM agent, evaluator, or scored `output.csv`)  
**Date:** 2026-12-12

---

## 1. Updated architecture

```text
Request + as_of
    → CaseContext (Phase 2)
    → EvidenceStore retrieval (Phase 2)
    → AdScopeEvidence aggregation (aggregate.py)
    → Metric resolution (metric_resolve.py)
    → RequestConstraints (constraints.py)
    → Candidate classification
    → optimize_budget (optimize.py)
    → DecisionResult (decision.py)
    → Optional sample replay (replay.py / tools/replay_samples.py)
```

Phase 2 modules remain the read-only evidence foundation. Phase 3 adds decision-ready summaries, constraint structuring, candidate gating, and budget optimization. Creative recommendations and comparison synthesis are intentionally deferred to Phase 4.

---

## 2. Files created or modified

### Created

| Path | Role |
|------|------|
| `code/marketing/aggregate.py` | Ad × scope evidence summaries + classification |
| `code/marketing/metric_resolve.py` | Secondary metric name resolution |
| `code/marketing/constraints.py` | Structured request constraints + NL/column parse |
| `code/marketing/optimize.py` | Decimal budget optimizer (greedy + bounded enumerate) |
| `code/marketing/decision.py` | DecisionResult + `decide_case` / `decide_for_context` |
| `code/marketing/replay.py` | Sample gold comparison harness helpers |
| `code/tools/replay_samples.py` | CLI for one/all sample replays |
| `code/tests/test_phase3_decision.py` | Phase 3 unit + sample smoke tests |
| `code/docs/PHASE_3_IMPLEMENTATION.md` | This document |
| `code/docs/PHASE_3_SAMPLE_EVALUATION.md` | Honest 37-case evaluation report |

### Modified

| Path | Change |
|------|--------|
| `code/marketing/__init__.py` | Export Phase 3 public APIs |

### Unchanged (by design)

- Official `dataset/` inputs
- Official challenge markdown
- Phase 2 evidence/cutoff/validate behavior (still covered by original 53 tests)

---

## 3. Evidence aggregation strategy

`collect_case_evidence` builds one `AdScopeEvidence` per `(ad_id, scope_id)` with deliveries visible at `as_of`.

For each pair it reconstructs:

- Identifiers, campaign ownership, eligibility, delivery IDs
- Historical spend + engagement totals
- Qualifying outcomes for `success_event`
- Primary metric (by objective) + status
- Secondary metric value/status, numerator/denominator, operator/limit, `meets_limit`
- Scope/ad caps, remaining capacity, limit IDs
- Supporting evidence IDs and uncertainty/exclusion reasons

**Deduping:** successive snapshots of the same delivery keep the latest **confirmed** report; otherwise the latest pending row is retained for explanation only.

**Pooling:** spend and counts are summed across deliveries only when measurement definitions are compatible. Rates/CPAs are computed from pooled numerators and denominators — individual rates are never averaged.

Ineligible, peer, pending, and failed-secondary candidates are retained for explanations but classified so they cannot be funded.

---

## 4. Metric reconstruction rules

### Secondary name resolution

Order of preference:

1. Exact `secondary_reports.metric` match
2. Explicit conservative aliases (e.g. kit request/eligibility rejection)
3. Unique strong token-overlap inference
4. Otherwise `unavailable` / `ambiguous` with explanation

Generic subset names that match multiple specific DB metrics (e.g. `return_rate` ⊂ several `*_return_rate`) are treated as **ambiguous**, not substituted.

### Status handling

| Status | Meaning in Phase 3 |
|--------|--------------------|
| `confirmed` | Settled by cutoff; usable for funding gates |
| `pending` | Visible but unsettled / incomplete; not funded |
| `unavailable` | Missing/unusable value |
| `partial_window` | Not funded unless request permits |
| `projected` | Not funded unless request permits |

Measured zero is distinct from missing (`0` vs `null`). Future `reported_on` rows stay excluded by Phase 2 cutoff filters.

### Objectives

1. **`cost_per_outcome`** — `spend / qualifying_outcomes` (Decimal, quantized)
2. **`max_confirmed_outcomes`** — historical confirmed counts; allocation ranks by outcomes-per-USD
3. **`net_value`** — `outcomes * outcome_value_usd - outcomes * incentive_cost_usd - spend` using request economics (no universal formula beyond the request fields)

---

## 5. Request constraint representation

`RequestConstraints` captures:

- Hold / no-funding
- Min/max spend, increments, fixed bookings
- Shared caps, ad economics, incentives
- Fulfillment capacity (via evidence limits)
- Positive contribution requirements
- Measurement-window / stress-test notes
- Partial-window / projected permissions
- Unresolved items

Sources:

- Structured CSV columns (budget, objective, economics)
- Conservative regex NL parsing of `question`
- Optional external payload via `RequestConstraints.from_external` for a future LLM interpreter

Unresolved constraints are exposed explicitly; they are not silently ignored when constraint-like language is detected but unstructured.

---

## 6. Candidate selection logic

| Class | Typical cause |
|-------|----------------|
| `supported` | Eligible campaign ad, confirmed primary+secondary, limit pass, capacity left |
| `ineligible` | Scope not bookable / wrong campaign |
| `peer_ad` | `ad_source=peer` |
| `secondary_limit_failed` | Confirmed secondary fails operator/limit |
| `pending_evidence` | Pending primary/secondary |
| `insufficient_evidence` | Unavailable / ambiguous metrics |
| `capacity_exhausted` | `remaining_capacity <= 0` |
| `spending_cap_exhausted` | Scope/ad `max_spend_usd <= 0` |
| `requires_interpretation` | Ambiguous metric mapping |
| `hold` | Request-level funding hold |

Peer ads never become rollout allocations. Pending/uncertain cases are not auto-funded unless the request explicitly permits partial/projected analysis.

---

## 7. Optimization algorithm and justification

**Default:** ranked greedy fill with `Decimal` money math.

1. Filter `supported` candidates (and positive net contribution when required)
2. Rank by objective:
   - `cost_per_outcome` → ascending CPA
   - `max_confirmed_outcomes` → descending outcomes-per-USD
   - `net_value` → descending contribution-per-historical-dollar
3. Allocate `min(scope_remaining, ad_cap, budget_remaining)` (optional increment quantization)
4. Shared scope caps decrease as ads in that scope are funded
5. Stop when budget or caps are exhausted; **do not** force full spend

**Why greedy is appropriate here:** for independent continuous allocations with approximately constant marginal performance (historical CPA / contribution rates) under nested linear caps, ranking by marginal efficiency and filling caps is optimal.

**Bounded enumeration:** used when fixed bookings, increments, or explicit shared-cap payloads require discrete search (`strategy="enumerate"` / `auto` with those constraints). Enumeration scores prefer funding supported capacity; empty plans do not beat funded plans on cost objectives.

**Never** reduce `unallocated_budget_usd` by proposed A/B test media costs (Phase 4 concern).

No new third-party dependencies. Compatible with Python 3.13 stdlib only.

---

## 8. Allocation validation

`DecisionResult.validation_results` runs internal feasibility checks (caps, eligibility, peer, budget).  
`validate_decision_against_request` reuses Phase 2 `validate_allocation_record` for output-shaped records.

Budget identity:

```text
sum(allocation_usd) + unallocated_budget_usd = request.budget_usd
```

---

## 9. Sample replay commands

```text
# Single case with gold comparison
python code/tools/replay_samples.py --case case_01 --compare --verbose

# Decision dump without gold comparison
python code/tools/replay_samples.py --case case_01

# All 37 samples + JSON summary
python code/tools/replay_samples.py --all --json-summary
```

---

## 10. Automated test commands and results

```text
python -m unittest discover -s code/tests -v
```

**Result (Phase 3 completion):** `Ran 78 tests in ~0.56s` — **OK**

Coverage includes Phase 2 regressions plus Phase 3 cases for snapshots, pooling, metric resolution, pending/unavailable/partial, zero outcomes, eligibility/peers, shared/ad caps, capacity, operators, net contribution, Decimal reconciliation, holds, determinism, future leakage, unresolved constraints, and synthetic optima.

---

## 11. Sample evaluation summary

See `PHASE_3_SAMPLE_EVALUATION.md`.

Headline: **37/37 exact allocation matches**, 0 runtime failures, 0 budget/eligibility/secondary violations on the official sample fixture.

---

## 12. Known limitations

- No creative recommendations / multimodal inspection (Phase 4)
- No analyzed/proposed A/B JSON synthesis (Phase 4)
- NL constraint parsing is intentionally conservative; complex free-form menus may need `external_constraints`
- `remaining_capacity` is treated as a hard block at `<= 0`; unit conversion to dollars is not fully modeled when only capacity (not `max_spend_usd`) is present
- Scored 500-request run and official evaluator are out of scope for Phase 3
- Decision metric list includes all ad×scope summaries with deliveries (useful for audit); Phase 4 may trim to the scored output style per request

---

## 13. Integration interfaces for Phase 4

```python
from marketing import (
    decide_case,
    decide_for_context,
    collect_case_evidence,
    interpret_request_constraints,
    RequestConstraints,
    DecisionResult,
)

decision = decide_case("case_01")
record = decision.as_output_record()  # allocations / metrics / refs / rationale
# Phase 4 can fill creative_recommendations_json + comparisons_json
# and optionally pass LLM-structured constraints:
decision = decide_case(
    "case_xyz",
    prefer_sample=False,
    external_constraints=RequestConstraints.from_external(payload).as_dict(),
)
```

Suggested Phase 4 hooks:

1. Consume `DecisionResult.candidates` + A/B evidence for `comparisons_json`
2. Attach creative viewers / segment timestamps to `creative_recommendations_json`
3. Keep Phase 3 allocation engine as the deterministic booking core
4. Write root `output.csv` only after full agent path is approved

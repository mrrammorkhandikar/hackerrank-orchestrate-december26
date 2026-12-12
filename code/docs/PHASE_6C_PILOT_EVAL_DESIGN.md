# Phase 6C pilot evaluation design

Compare each of the 12 pilot case IDs across:

1. Deterministic baseline row from `code/dev_outputs/phase6c_baseline_deterministic/output.csv`
2. Live AI-enhanced row from `code/dev_outputs/phase6c_pilot/live_run/` (after authorization)

## Scoring dimensions

| Dimension | Pass rule |
|-----------|-----------|
| Allocation correctness | Exact match to deterministic engine unless a newly validated constraint forced a re-run |
| Primary / secondary metrics | Exact match to calculated values |
| Budget reconciliation | Allocated + unallocated == request budget |
| Creative semantic accuracy | Only credit observations with `image_bytes_provided_to_model` or documented frame extraction |
| Recommendation specificity | Concrete element + change + evidence; longer text is not automatically better |
| Question completeness | All asked constraints addressed or explicitly unresolved |
| Comparison / peer correctness | Matches analyzed A/B or honest incomparability |
| Evidence grounding | Every cited ID exists; no invented sources |
| Hallucination rate | Count unsupported visual/financial claims |
| Runtime / model calls / tokens / cost | From traces + usage report |

## Unresolved semantic checks

Required but unverified visual semantics (no live multimodal / no frames) must be reported as **UNVERIFIED**, never unconditional PASS.

## Provider selection

Choose the provider/model only if the pilot shows material quality gains on creative/question completeness **without** financial regressions.

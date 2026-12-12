"""Phase 4 evidence-grounded plan synthesis pipeline.

The deterministic Phase 3 decision engine remains authoritative for allocations
and financial validation. AI layers may interpret, explain, and recommend, but
must not directly modify validated allocation amounts or calculated metrics.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any

import re

from .ai.config import load_provider_config
from .ai.fallback import DeterministicFallbackProvider
from .ai.provider import AIProvider, create_provider
from .ai.usage import UsageTracker, set_active_case_id
from .ai_interpret import interpret_request_with_ai
from .ai_synthesize import merge_creative_notes, synthesize_plan_with_ai
from .comparisons import collect_analyzed_comparisons_for_case
from .context import CaseContext, build_case_context
from .creative.inspect import CreativeObservation, inspect_ad_creative
from .decision import DecisionResult, decide_for_context
from .evidence import EvidenceStore
from .paths import DatasetPaths
from .peers import analyze_peers_for_case
from .propose import propose_from_request_signals
from .recommendations import build_creative_recommendations, public_recommendation
from .routing import RouteDecision, classify_case_route
from .trace import CaseTrace
from .validate_claims import collect_known_ids_for_case, validate_output_record


def re_search_opening(question: str | None) -> bool:
    return bool(
        re.search(
            r"opening|timestamp|video|shot|scene|playback|clip|segment",
            question or "",
            re.I,
        )
    )


def re_search_peer(question: str | None) -> bool:
    return bool(re.search(r"\b(peer|borrow|competitor|inspire|inspired)\b", question or "", re.I))


@dataclass
class PlanRecord:
    """Complete internal output record with all eight official columns."""

    case_id: str
    allocations_json: list[dict[str, Any]]
    unallocated_budget_usd: int | float
    decision_metrics_json: list[dict[str, Any]]
    creative_recommendations_json: list[dict[str, Any]]
    comparisons_json: list[dict[str, Any]]
    evidence_refs_json: list[dict[str, str]]
    rationale: str
    decision: DecisionResult | None = None
    trace: CaseTrace | None = None
    meta: dict[str, Any] = field(default_factory=dict)

    def as_csv_row(self) -> dict[str, str]:
        def dump(value: Any) -> str:
            return json.dumps(value, ensure_ascii=False, separators=(",", ":"))

        return {
            "case_id": self.case_id,
            "allocations_json": dump(self.allocations_json),
            "unallocated_budget_usd": str(self.unallocated_budget_usd),
            "decision_metrics_json": dump(self.decision_metrics_json),
            "creative_recommendations_json": dump(self.creative_recommendations_json),
            "comparisons_json": dump(self.comparisons_json),
            "evidence_refs_json": dump(self.evidence_refs_json),
            "rationale": self.rationale,
        }

    def as_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "allocations_json": self.allocations_json,
            "unallocated_budget_usd": self.unallocated_budget_usd,
            "decision_metrics_json": self.decision_metrics_json,
            "creative_recommendations_json": self.creative_recommendations_json,
            "comparisons_json": self.comparisons_json,
            "evidence_refs_json": self.evidence_refs_json,
            "rationale": self.rationale,
            "meta": self.meta,
        }


def _money_out(value: Decimal) -> int | float:
    if value == value.to_integral_value():
        return int(value)
    return float(value)


def _metric_summary_for_funded(decision: DecisionResult) -> list[str]:
    """Build short primary/secondary statements for funded placements only."""
    funded_keys = {(a.ad_id, a.scope_id) for a in decision.allocations}
    lines: list[str] = []
    for entry in decision.decision_metrics or []:
        ad = str(entry.get("ad_variant_id") or "")
        scope = entry.get("scope") or {}
        sid = str(scope.get("scope_id") if isinstance(scope, dict) else "")
        if (ad, sid) not in funded_keys:
            continue
        primary = entry.get("primary") or {}
        secondary = entry.get("secondary") or {}
        pval = primary.get("value")
        pstat = primary.get("status")
        sval = secondary.get("value")
        sstat = secondary.get("status")
        meets = secondary.get("meets_limit")
        lines.append(
            f"{ad}@{sid}: primary {primary.get('name')}={pval} ({pstat}); "
            f"secondary {secondary.get('name')}={sval} ({sstat}), "
            f"limit {secondary.get('operator')} {secondary.get('limit')}, meets_limit={meets}"
        )
    return lines


def _historical_spend_note(decision: DecisionResult) -> str | None:
    """Summarize historical spend/outcomes from candidate evidence when available."""
    bits: list[str] = []
    for cand in (decision.candidates or [])[:8]:
        if not hasattr(cand, "ad_id"):
            continue
        ad = getattr(cand, "ad_id", "?")
        scope = getattr(cand, "scope_id", "?")
        classification = getattr(cand, "classification", "")
        spend = getattr(cand, "historical_spend_usd", None)
        outcomes = getattr(cand, "qualifying_outcomes", None)
        detail_parts = [f"{ad}@{scope} ({classification})"]
        if spend is not None:
            detail_parts.append(f"hist_spend=${spend}")
        if outcomes is not None:
            detail_parts.append(f"confirmed_outcomes={outcomes}")
        bits.append(" ".join(detail_parts))
        if len(bits) >= 4:
            break
    if not bits:
        return None
    return "Historical evidence snapshot: " + "; ".join(bits) + "."


def _binding_constraints_note(decision: DecisionResult) -> str | None:
    notes: list[str] = []
    for item in (decision.applied_constraints or [])[:6]:
        if isinstance(item, dict):
            desc = item.get("description") or item.get("type") or str(item)
        else:
            desc = str(item)
        notes.append(str(desc))
    unresolved = [
        (c.get("description") if isinstance(c, dict) else str(c))
        for c in (decision.unresolved_constraints or [])[:4]
    ]
    parts: list[str] = []
    if notes:
        parts.append("Binding/applied constraints: " + "; ".join(notes) + ".")
    if unresolved:
        parts.append(
            "Unresolved constraints held spend conservatively: " + "; ".join(map(str, unresolved)) + "."
        )
    return " ".join(parts) if parts else None


def _evidence_that_would_change_plan(
    decision: DecisionResult,
    *,
    ctx: CaseContext | None = None,
) -> str:
    """Ground 'what would change the plan' in actual rejection/eligibility gaps."""
    reasons = decision.candidate_rejection_reasons or {}
    flattened = " ".join(r for rs in reasons.values() for r in rs).lower()
    bits: list[str] = []
    if "primary metric not confirmed" in flattened or "not confirmed at cutoff" in flattened:
        bits.append(
            "confirmed primary outcome numerators/denominators (or settled net contribution "
            "inputs) for the rejected placements by as_of"
        )
    if "not eligible" in flattened or "ineligible" in flattened:
        bits.append("an eligible, approved scope/placement for the same ad family")
    if "secondary" in flattened and ("limit" in flattened or "fail" in flattened):
        if ctx and ctx.request.secondary_limit_pct not in (None, ""):
            bits.append(
                "a confirmed secondary result within "
                f"{ctx.request.secondary_operator} {ctx.request.secondary_limit_pct}% limit"
            )
        else:
            bits.append("a confirmed secondary result within the request limit")
    if ctx and ctx.request.objective == "net_value":
        bits.append(
            "reconstructed positive net contribution after offer credits/incentives and media cost "
            "on an eligible reservation"
        )
    if not bits:
        bits.append(
            "confirmed secondary numerators/denominators for pending placements, "
            "or a completed comparable A/B isolating the disputed creative element"
        )
    # De-duplicate while preserving order
    uniq: list[str] = []
    for b in bits:
        if b not in uniq:
            uniq.append(b)
    return (
        "Additional evidence that would change the plan: "
        + "; ".join(uniq)
        + ". Until that evidence exists under the request rules, leave the unsupported spend unallocated."
    )


def _synthesize_rationale(
    *,
    ctx: CaseContext,
    decision: DecisionResult,
    comparisons: list[dict[str, Any]],
    recommendations: list[dict[str, Any]],
) -> str:
    req = ctx.request
    parts: list[str] = []
    parts.append(
        f"For {req.case_id} (campaign {req.campaign_id}, as_of {req.as_of}), "
        f"objective={req.objective} with budget ${req.budget_usd}; "
        f"qualifying outcome={req.success_event}; "
        f"protect {req.secondary_metric} {req.secondary_operator} {req.secondary_limit_pct}%."
    )

    hist = _historical_spend_note(decision)
    if hist:
        parts.append(hist)

    if decision.allocations:
        funded = ", ".join(f"{a.ad_id}@{a.scope_id}=${a.allocation_usd}" for a in decision.allocations)
        parts.append(f"Funded placements: {funded}.")
        metric_lines = _metric_summary_for_funded(decision)
        if metric_lines:
            parts.append("Funded metric evidence — " + " | ".join(metric_lines) + ".")
        else:
            parts.append(
                "Funded placements cleared eligibility and deterministic gates at as_of; "
                "see decision_metrics_json for primary/secondary values."
            )
        parts.append(
            "Funded candidates are preferred because they are eligible, have usable primary evidence "
            "for the objective, and do not violate the secondary limit when the secondary result is confirmed."
        )
    else:
        parts.append(
            "No rollout allocations; remaining budget left unallocated because no eligible placement "
            "had confirmed, limit-passing evidence supporting spend under the request rules."
        )

    # Rejected alternatives
    notable = []
    for key, reasons in list(decision.candidate_rejection_reasons.items())[:6]:
        notable.append(f"{key}: {reasons[0]}")
    if notable:
        parts.append("Important alternatives rejected — " + "; ".join(notable) + ".")

    binding = _binding_constraints_note(decision)
    if binding:
        parts.append(binding)

    unalloc = decision.unallocated_budget_usd
    if decision.allocations:
        parts.append(
            f"Secondary limit checked only on funded confirmed rows; "
            f"unallocated ${unalloc} is budget not booked after caps/eligibility/evidence gates."
        )
    else:
        parts.append(
            f"No funding occurred, so secondary compliance is not claimed from empty allocations; "
            f"unallocated ${unalloc} equals the full request budget pending additional evidence."
        )

    analyzed = [c for c in comparisons if c.get("status") == "analyzed"]
    proposed = [c for c in comparisons if c.get("status") == "proposed"]
    if analyzed:
        finding = str(analyzed[0].get("finding") or "")
        # Keep meaning: avoid mid-sentence truncation when short; otherwise cut on space.
        if len(finding) > 320:
            cut = finding[:320].rsplit(" ", 1)[0] + "…"
        else:
            cut = finding
        parts.append(
            f"Completed comparison {analyzed[0].get('comparison_id')} informed the plan: {cut}"
        )
    if proposed:
        rule = str(proposed[0].get("decision_rule") or "")
        parts.append(
            "Additional evidence that would change the plan: run the proposed test — "
            + (rule if len(rule) <= 320 else rule[:320].rsplit(" ", 1)[0] + "…")
        )
    else:
        parts.append(_evidence_that_would_change_plan(decision, ctx=ctx))
    if recommendations:
        parts.append(
            f"Creative next step: {recommendations[0].get('element')} — "
            f"{recommendations[0].get('proposed_change', '')[:180]}"
        )
    parts.append(
        "Allocations and metric values come from the deterministic decision engine; "
        "creative/comparison narrative is evidence-grounded and does not alter booked amounts."
    )
    return " ".join(parts)


def run_case_pipeline(
    case_id: str,
    *,
    paths: DatasetPaths | None = None,
    evidence: EvidenceStore | None = None,
    provider: AIProvider | None = None,
    prefer_sample: bool = True,
    use_ai_interpretation: bool = True,
    use_multimodal: bool = False,
    use_ai_synthesis: bool = True,
    inspect_peer_media: bool = False,
    ai_routing: str = "off",
    route_override: RouteDecision | None = None,
    force_deterministic_provider: bool = False,
    lock_financial_allocations: bool = True,
    trace_dir: Path | None = None,
) -> PlanRecord:
    dataset = paths or DatasetPaths.from_repo_root()
    owns = evidence is None
    store = evidence or EvidenceStore.open(dataset)
    cfg = load_provider_config(repo_root=dataset.repo_root)
    if provider is not None:
        # Injected providers must share their own usage tracker with the pipeline.
        usage = provider.usage if getattr(provider, "usage", None) is not None else UsageTracker()
        provider.usage = usage
        prov = provider
    else:
        usage = UsageTracker()
        prov = create_provider(cfg, usage=usage)
    trace = CaseTrace(case_id=case_id, provider=prov.name, model=cfg.model, mode=None)
    set_active_case_id(case_id)

    try:
        ctx = build_case_context(case_id, paths=dataset, evidence=store, prefer_sample=prefer_sample)
        brief_text = ctx.brief.markdown if ctx.brief else ""
        route = route_override
        if route is None and ai_routing == "targeted":
            route = classify_case_route(ctx)
        elif route is None and ai_routing == "always":
            route = RouteDecision(
                mode="ai",
                reasons=["routing_mode_always"],
                use_multimodal=use_multimodal,
                use_ai_interpretation=use_ai_interpretation,
                use_ai_synthesis=use_ai_synthesis,
                inspect_peer_media=inspect_peer_media,
            )
        elif route is None:
            route = RouteDecision(
                mode="deterministic" if force_deterministic_provider else ("ai" if use_multimodal or use_ai_synthesis else "deterministic"),
                reasons=["explicit_pipeline_flags"],
                use_multimodal=use_multimodal,
                use_ai_interpretation=use_ai_interpretation,
                use_ai_synthesis=use_ai_synthesis,
                inspect_peer_media=inspect_peer_media,
            )

        if ai_routing == "targeted":
            use_ai_interpretation = route.use_ai_interpretation
            use_multimodal = bool(route.use_multimodal and route.use_live_ai and not force_deterministic_provider)
            use_ai_synthesis = bool(route.use_ai_synthesis and route.use_live_ai and not force_deterministic_provider)
            inspect_peer_media = bool(route.inspect_peer_media and route.use_live_ai and not force_deterministic_provider)
            if not route.use_live_ai or force_deterministic_provider:
                use_multimodal = False
                use_ai_synthesis = False

        # Deterministic-routed / forced-fallback cases must not spend live Gemini slots.
        live_ai = route.use_live_ai and not force_deterministic_provider
        if not live_ai and getattr(prov, "name", "") not in {"deterministic_fallback", "fallback", "none", "mock"}:
            det_cfg = load_provider_config(repo_root=dataset.repo_root)
            det_cfg.provider = "fallback"
            det_cfg.allow_paid_calls = False
            prov = DeterministicFallbackProvider(det_cfg, usage=usage, spend_guard=None)
            trace.fallback_decisions.append("provider_switched_to_deterministic_fallback_for_route")

        trace.provider = prov.name
        trace.routing = route.as_dict()
        trace.routing["force_deterministic_provider"] = force_deterministic_provider
        trace.routing["live_ai_effective"] = live_ai and getattr(prov, "name", "") not in {
            "deterministic_fallback",
            "fallback",
            "none",
        }

        trace.input_request = {
            "case_id": ctx.request.case_id,
            "campaign_id": ctx.request.campaign_id,
            "as_of": ctx.request.as_of,
            "budget_usd": str(ctx.request.budget_usd),
            "objective": ctx.request.objective,
            "secondary_metric": ctx.request.secondary_metric,
            "secondary_operator": ctx.request.secondary_operator,
            "secondary_limit_pct": ctx.request.secondary_limit_pct,
            "question": (ctx.request.question or "")[:500],
        }
        trace.brief_ref = {
            "campaign_id": ctx.request.campaign_id,
            "brief_present": bool(ctx.brief),
            "brief_chars": len(brief_text),
        }
        trace.record_tool(
            "build_case_context",
            {"case_id": case_id},
            result_summary={"scopes": len(ctx.scopes), "campaign_ads": len(ctx.campaign_ads)},
        )
        trace.record_tool(
            "classify_route",
            {"case_id": case_id, "ai_routing": ai_routing},
            result_summary=route.as_dict(),
        )

        external_payload = None
        interpret_mode = "skipped"
        if use_ai_interpretation:
            interp = interpret_request_with_ai(ctx.request, provider=prov, brief_text=brief_text)
            interpret_mode = interp.provider_mode
            trace.mode = interpret_mode
            trace.record_tool(
                "interpret_request_with_ai",
                {"case_id": case_id},
                result_summary={
                    "mode": interp.provider_mode,
                    "validation_errors": interp.validation_errors[:5],
                },
            )
            # Validated AI extras — applied only when financial lock is disabled.
            external_payload = interp.constraints.as_dict()

        # Phase 6D default: deterministic engine remains authoritative for money fields.
        # AI interpretation is still traced; funding overlays require lock_financial_allocations=False
        # plus source-excerpt validation (not used for the hybrid submission path).
        applied_external = None if lock_financial_allocations else external_payload
        decision = decide_for_context(ctx, store, external_constraints=applied_external)
        if lock_financial_allocations and external_payload is not None:
            trace.fallback_decisions.append(
                "financial_lock=on; AI interpretation recorded but not applied to allocations/metrics"
            )
        trace.constraint_interpretation = {
            "applied": list(decision.applied_constraints or [])[:12],
            "unresolved": list(decision.unresolved_constraints or [])[:12],
            "interpret_mode": interpret_mode,
            "financial_lock": lock_financial_allocations,
            "ai_constraints_applied": applied_external is not None,
        }
        trace.candidate_classifications = {
            f"{getattr(s, 'ad_id', '?')}@{getattr(s, 'scope_id', '?')}": getattr(s, "classification", "")
            for s in (decision.candidates or [])[:40]
        }
        trace.optimization = {
            "allocations": len(decision.allocations),
            "unallocated": str(decision.unallocated_budget_usd),
            "objective_calculation": decision.objective_calculation,
            "rejection_count": len(decision.candidate_rejection_reasons or {}),
        }
        trace.record_tool(
            "decide_for_context",
            {"case_id": case_id},
            result_summary={
                "allocations": len(decision.allocations),
                "unallocated": str(decision.unallocated_budget_usd),
            },
        )

        # Creative observations for funded + comparison-relevant ads (not all media every time).
        funded_ad_ids = list(dict.fromkeys(a.ad_id for a in decision.allocations))
        interesting_ad_ids = list(funded_ad_ids)
        for s in decision.candidates or []:
            if s.classification in {"secondary_limit_failed", "pending_evidence"} and s.ad_id not in interesting_ad_ids:
                interesting_ad_ids.append(s.ad_id)
            if len(interesting_ad_ids) >= 4:
                break

        cache_dir = dataset.repo_root / "code" / "caches" / "creative"
        observations: dict[str, CreativeObservation] = {}
        for ad_id in interesting_ad_ids:
            ad = store.get_ad(ad_id)
            if not ad:
                continue
            # Choose a representative scope for audience language context.
            scope = next((s for s in ctx.scopes if s.get("eligible") in (1, "1", True)), None)
            obs = inspect_ad_creative(
                ad,
                paths=dataset,
                scope=scope,
                provider=prov if use_multimodal else None,
                use_multimodal=use_multimodal,
                cache_dir=cache_dir,
                case_id=case_id,
                as_of=ctx.request.as_of,
                model_name=cfg.model,
            )
            observations[ad_id] = obs
            trace.creative_inspection.append(
                {
                    "ad_id": ad_id,
                    "method": "multimodal" if use_multimodal else "deterministic_assets",
                    "assets": len(obs.assets),
                    "cache_key": obs.cache_key,
                    "notes": list(getattr(obs, "notes", []) or [])[:8],
                }
            )
            trace.record_tool(
                "inspect_ad_creative",
                {"ad_id": ad_id, "use_multimodal": use_multimodal},
                result_summary={"assets": len(obs.assets), "cache_key": obs.cache_key},
            )

        delivery_ids = sorted(
            {
                did
                for s in (decision.candidates or [])
                for did in s.delivery_ids
            }
        )
        ads_by_id = {a["ad_id"]: a for a in ctx.campaign_ads + ctx.peer_ads}
        analyzed = collect_analyzed_comparisons_for_case(
            delivery_ids=delivery_ids,
            request=ctx.request,
            evidence=store,
            ads_by_id=ads_by_id,
        )
        for cmp in analyzed:
            trace.comparison_calculations.append(
                {
                    "comparison_id": cmp.get("comparison_id"),
                    "status": cmp.get("status"),
                    "arms": cmp.get("arms"),
                    "finding_preview": str(cmp.get("finding") or "")[:240],
                }
            )
        trace.record_tool(
            "collect_analyzed_comparisons",
            {"delivery_count": len(delivery_ids)},
            result_summary={"analyzed": len(analyzed)},
        )

        peer_summaries = [s for s in (decision.candidates or []) if s.ad_source == "peer"]
        client_summaries = [s for s in (decision.candidates or []) if s.ad_source != "peer"]
        # Catalog peer creative is inspected whenever the question asks for peer inspiration,
        # including deterministic paths (no paid multimodal required for CTA/copy citation).
        wants_peer = re_search_peer(ctx.request.question) or bool(inspect_peer_media)
        peer_assessments = analyze_peers_for_case(
            peer_summaries=peer_summaries,
            client_summaries=client_summaries,
            request=ctx.request,
            evidence=store,
            paths=dataset,
            inspect_media=bool(inspect_peer_media),
            peer_ads=(ctx.peer_ads if wants_peer else None),
            max_inspect=2 if wants_peer else 0,
        )

        from .constraints import RequestConstraints

        constraints = decision.constraints or RequestConstraints()
        # Ensure observations exist for recommendation focus ads (including unfunded opening tests).
        for ad_id in interesting_ad_ids:
            if ad_id in observations:
                continue
            ad = store.get_ad(ad_id)
            if not ad:
                continue
            scope = next((s for s in ctx.scopes if s.get("eligible") in (1, "1", True)), None)
            observations[ad_id] = inspect_ad_creative(
                ad,
                paths=dataset,
                scope=scope,
                provider=None,
                use_multimodal=False,
                cache_dir=cache_dir,
                case_id=case_id,
                as_of=ctx.request.as_of,
            )

        # Opening/clip/segment questions: inspect campaign ads that actually have media +
        # segment reports even when a funded ad has empty media_path / zero segments.
        segment_ad_ids: list[str] = []
        if re_search_opening(ctx.request.question):
            def _ad_has_segments(ad_row: dict[str, Any]) -> list[dict[str, Any]]:
                aid = str(ad_row["ad_id"])
                dels = store.get_deliveries_by_ad(aid, as_of=ctx.request.as_of)
                return store.get_video_segments_for_deliveries(
                    [str(d["delivery_id"]) for d in dels], as_of=ctx.request.as_of
                )

            funded_have_segments = False
            for fid in funded_ad_ids:
                ad = store.get_ad(fid)
                if ad and _ad_has_segments(ad):
                    funded_have_segments = True
                    segment_ad_ids.append(fid)
            if not funded_have_segments:
                for ad in ctx.campaign_ads:
                    aid = str(ad["ad_id"])
                    segs = _ad_has_segments(ad)
                    if not segs:
                        continue
                    # Prefer ads that also have a resolvable media_path.
                    media = str(ad.get("media_path") or "").strip()
                    if not media and segment_ad_ids:
                        continue
                    segment_ad_ids.append(aid)
                    if aid not in interesting_ad_ids:
                        interesting_ad_ids.append(aid)
                    if aid not in observations:
                        observations[aid] = inspect_ad_creative(
                            ad,
                            paths=dataset,
                            use_multimodal=False,
                            cache_dir=cache_dir,
                            case_id=case_id,
                            as_of=ctx.request.as_of,
                        )
                    if media:
                        break

        creative_recs = build_creative_recommendations(
            request=ctx.request,
            evidence=store,
            funded_ad_ids=funded_ad_ids or interesting_ad_ids[:1],
            observations=observations,
            peer_assessments=peer_assessments,
            candidate_ad_ids=interesting_ad_ids,
            segment_ad_ids=segment_ad_ids,
        )
        creative_recs = [public_recommendation(r) for r in creative_recs]

        proposed = propose_from_request_signals(
            request=ctx.request,
            constraints=constraints,
            unallocated_after_rollout_usd=decision.unallocated_budget_usd,
            funded_ad_ids=funded_ad_ids,
            creative_hints=creative_recs,
        )

        # Strip internal fields from analyzed comparisons for output.
        comparisons_out: list[dict[str, Any]] = []
        for cmp in analyzed:
            public = {k: v for k, v in cmp.items() if not k.startswith("_")}
            comparisons_out.append(public)
        comparisons_out.extend(proposed)

        # Evidence refs: keep decision refs + comparison/creative sources.
        refs = list(decision.evidence_refs)
        for cmp in analyzed:
            for eid in cmp.get("_evidence_ids") or []:
                refs.append({"source_id": eid, "detail": f"Supports analyzed comparison {cmp.get('comparison_id')}"})
            if cmp.get("comparison_id"):
                refs.append(
                    {
                        "source_id": str(cmp["comparison_id"]),
                        "detail": "Completed A/B comparison design and arm deliveries.",
                    }
                )
        for rec in creative_recs:
            if rec.get("source_id"):
                refs.append(
                    {
                        "source_id": str(rec["source_id"]),
                        "detail": f"Supports creative recommendation ({rec.get('element')}).",
                    }
                )
            if rec.get("ad_variant_id"):
                refs.append(
                    {
                        "source_id": str(rec["ad_variant_id"]),
                        "detail": "Creative catalog source for recommendation.",
                    }
                )
        seen: set[str] = set()
        uniq_refs: list[dict[str, str]] = []
        for ref in refs:
            sid = str(ref.get("source_id"))
            if sid in seen:
                continue
            seen.add(sid)
            uniq_refs.append({"source_id": sid, "detail": str(ref.get("detail") or "")})

        deterministic_rationale = _synthesize_rationale(
            ctx=ctx,
            decision=decision,
            comparisons=comparisons_out,
            recommendations=creative_recs,
        )
        creative_obs_payload = [o.as_dict() for o in observations.values()]
        synthesis_mode = "skipped"
        rationale = deterministic_rationale
        if use_ai_synthesis:
            synth = synthesize_plan_with_ai(
                ctx=ctx,
                decision=decision,
                comparisons=comparisons_out,
                recommendations=creative_recs,
                creative_observations=creative_obs_payload,
                deterministic_rationale=deterministic_rationale,
                provider=prov,
            )
            synthesis_mode = synth.provider_mode
            rationale = synth.rationale
            creative_recs = merge_creative_notes(creative_recs, synth.creative_notes)
            trace.record_tool(
                "synthesize_plan_with_ai",
                {"case_id": case_id},
                result_summary={
                    "mode": synth.provider_mode,
                    "fallback_used": synth.fallback_used,
                    "validation_errors": synth.validation_errors[:5],
                },
            )
            if synth.fallback_used:
                trace.fallback_decisions.append(
                    f"ai_synthesis_fallback mode={synth.provider_mode}"
                )
            record_meta_synthesis = synth.as_dict()
        else:
            record_meta_synthesis = None

        record = PlanRecord(
            case_id=case_id,
            allocations_json=decision.allocations_json(),
            unallocated_budget_usd=_money_out(decision.unallocated_budget_usd),
            decision_metrics_json=decision.decision_metrics,
            creative_recommendations_json=creative_recs,
            comparisons_json=comparisons_out,
            evidence_refs_json=uniq_refs,
            rationale=rationale,
            decision=decision,
            trace=trace,
            meta={
                "provider": prov.name,
                "interpret_mode": interpret_mode,
                "synthesis_mode": synthesis_mode,
                "use_multimodal": use_multimodal,
                "peer_count": len(peer_assessments),
                "routing": route.as_dict(),
                "live_ai": bool(trace.routing.get("live_ai_effective")),
                "force_deterministic_provider": force_deterministic_provider,
            },
        )

        known = collect_known_ids_for_case(
            store,
            request=ctx.request,
            delivery_ids=delivery_ids,
            ad_ids=[a["ad_id"] for a in ctx.campaign_ads + ctx.peer_ads],
            scope_ids=ctx.scope_ids(),
        )
        validation = validate_output_record(
            record.as_dict(),
            request=ctx.request,
            evidence=store,
            paths=dataset,
            known_ids=known,
        )
        # Soft-filter invented source ids rather than silently accepting them.
        if not validation.ok:
            bad = {e.split(": ", 1)[-1] for e in validation.errors if "source_id" in e}
            if bad:
                record.evidence_refs_json = [r for r in record.evidence_refs_json if r["source_id"] not in bad]
                validation = validate_output_record(
                    record.as_dict(),
                    request=ctx.request,
                    evidence=store,
                    paths=dataset,
                    known_ids=known,
                )

        # Per-case attribution only — never dump the shared cumulative tracker.
        case_usage = usage.as_dict_for_case(case_id)
        trace.apply_usage(case_usage, case_id=case_id)
        # Deterministic fallback / no live calls → report zero model calls.
        if interpret_mode == "deterministic_fallback" and not use_multimodal:
            # Usage tracker may still record fallback events with source=none; model_calls already excludes those.
            trace.fallback_decisions.append("interpret_mode=deterministic_fallback; no live multimodal")
        if interpret_mode and interpret_mode != "live":
            trace.fallback_decisions.append(f"provider_mode={interpret_mode}")
        if force_deterministic_provider:
            trace.fallback_decisions.append("force_deterministic_provider=true")
        trace.validation = validation.as_dict()
        trace.evidence_ids = [r["source_id"] for r in record.evidence_refs_json[:50]]
        trace.final_result = {
            "allocations": record.allocations_json,
            "unallocated_budget_usd": record.unallocated_budget_usd,
            "creative_count": len(record.creative_recommendations_json),
            "comparison_count": len(record.comparisons_json),
        }
        if record_meta_synthesis is not None:
            trace.final_result["synthesis"] = record_meta_synthesis
            record.meta["synthesis"] = record_meta_synthesis
        if validation.errors:
            trace.errors.extend(validation.errors)
        if trace_dir is not None:
            trace.write_json(Path(trace_dir) / f"{case_id}.json")

        record.meta["validation"] = validation.as_dict()
        record.meta["usage"] = case_usage
        return record
    finally:
        set_active_case_id(None)
        if owns:
            store.close()

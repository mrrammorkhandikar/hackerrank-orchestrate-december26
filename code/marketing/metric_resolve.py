"""Evidence-based resolution of request secondary metrics to DB metric names."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable, Sequence


_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _tokenize(name: str) -> list[str]:
    return _TOKEN_RE.findall(name.lower().replace("-", "_"))


def _token_set(name: str) -> set[str]:
    return set(_tokenize(name))


# Conservative, evidence-oriented aliases. Prefer exact DB match first.
# Only used when exact request metric is absent from available reports.
KNOWN_ALIASES: dict[str, tuple[str, ...]] = {
    # Request name → acceptable DB names (ordered by preference).
    "kit_request_rejection_rate": ("kit_request_rejection_rate", "kit_eligibility_rejection_rate"),
    "kit_eligibility_rejection_rate": ("kit_eligibility_rejection_rate", "kit_request_rejection_rate"),
}


@dataclass(frozen=True)
class MetricResolution:
    """Result of mapping a request secondary metric onto available DB metrics."""

    request_metric: str
    resolved_metric: str | None
    status: str  # exact | alias | inferred | unavailable | ambiguous
    candidates: tuple[str, ...] = ()
    explanation: str = ""
    ambiguous: bool = False

    @property
    def available(self) -> bool:
        return self.resolved_metric is not None and not self.ambiguous


@dataclass
class MetricResolver:
    """Resolve request metric names without inventing business metrics."""

    aliases: dict[str, tuple[str, ...]] = field(default_factory=lambda: dict(KNOWN_ALIASES))

    def resolve(
        self,
        request_metric: str,
        available_metrics: Sequence[str] | Iterable[str],
        *,
        measurement_hints: Sequence[str] | None = None,
    ) -> MetricResolution:
        req = (request_metric or "").strip()
        available = sorted({m for m in available_metrics if m})
        if not req:
            return MetricResolution(
                request_metric=req,
                resolved_metric=None,
                status="unavailable",
                candidates=tuple(available),
                explanation="Request secondary_metric is empty.",
            )

        if req in available:
            return MetricResolution(
                request_metric=req,
                resolved_metric=req,
                status="exact",
                candidates=(req,),
                explanation="Exact match to secondary_reports.metric.",
            )

        # Explicit aliases that appear in available metrics.
        alias_hits = [
            name
            for name in self.aliases.get(req, ())
            if name in available and name != req
        ]
        if len(alias_hits) == 1:
            return MetricResolution(
                request_metric=req,
                resolved_metric=alias_hits[0],
                status="alias",
                candidates=tuple(alias_hits),
                explanation=f"Mapped via documented alias to {alias_hits[0]!r}.",
            )
        if len(alias_hits) > 1:
            return MetricResolution(
                request_metric=req,
                resolved_metric=None,
                status="ambiguous",
                candidates=tuple(alias_hits),
                explanation="Multiple alias matches; refusing to guess.",
                ambiguous=True,
            )

        # Token-overlap inference: require strong containment, unique winner.
        req_tokens = _token_set(req)
        if not req_tokens:
            return MetricResolution(
                request_metric=req,
                resolved_metric=None,
                status="unavailable",
                candidates=tuple(available),
                explanation="Could not tokenize request secondary_metric.",
            )

        scored: list[tuple[float, str]] = []
        subset_hits: list[str] = []
        req_discriminative = {
            t for t in req_tokens if t not in {"rate", "pct", "percent", "ratio", "share"}
        }
        for metric in available:
            tokens = _token_set(metric)
            if not tokens:
                continue
            inter = req_tokens & tokens
            if not inter:
                continue
            # Strong overlap: Jaccard plus preference for shared discriminative stems.
            jaccard = len(inter) / len(req_tokens | tokens)
            coverage = len(inter) / len(req_tokens)
            # Reject weak similarity (e.g. shared only "rate").
            discriminative = {t for t in inter if t not in {"rate", "pct", "percent", "ratio", "share"}}
            if coverage < 0.75 or not discriminative:
                continue
            # Generic request names that are proper subsets of several DB metrics are ambiguous
            # (e.g. return_rate ⊂ air_monarch_return_rate and playset_return_rate).
            if req_discriminative and req_discriminative <= tokens:
                subset_hits.append(metric)
            score = jaccard + 0.25 * coverage + 0.05 * len(discriminative)
            # Measurement-definition hints can break ties but not invent matches.
            if measurement_hints:
                hint_blob = " ".join(measurement_hints).lower()
                if metric.lower() in hint_blob or all(t in hint_blob for t in discriminative):
                    score += 0.1
            scored.append((score, metric))

        if len(subset_hits) > 1:
            return MetricResolution(
                request_metric=req,
                resolved_metric=None,
                status="ambiguous",
                candidates=tuple(sorted(subset_hits)),
                explanation=(
                    "Request metric is a generic subset of multiple DB metrics; "
                    "refusing to substitute a more specific business metric."
                ),
                ambiguous=True,
            )

        scored.sort(key=lambda item: (-item[0], item[1]))
        if not scored:
            return MetricResolution(
                request_metric=req,
                resolved_metric=None,
                status="unavailable",
                candidates=tuple(available),
                explanation=(
                    f"No secondary_reports.metric matched {req!r} among "
                    f"{len(available)} available names."
                ),
            )

        best_score, best = scored[0]
        ties = [m for s, m in scored if abs(s - best_score) < 1e-9]
        if len(ties) > 1:
            return MetricResolution(
                request_metric=req,
                resolved_metric=None,
                status="ambiguous",
                candidates=tuple(ties),
                explanation="Multiple equally plausible metric names; refusing to guess.",
                ambiguous=True,
            )

        # Require a clear margin over runner-up.
        if len(scored) > 1 and (best_score - scored[1][0]) < 0.05:
            return MetricResolution(
                request_metric=req,
                resolved_metric=None,
                status="ambiguous",
                candidates=tuple(m for _, m in scored[:3]),
                explanation="Metric name mapping is too close to call.",
                ambiguous=True,
            )

        return MetricResolution(
            request_metric=req,
            resolved_metric=best,
            status="inferred",
            candidates=(best,),
            explanation=f"Inferred unique DB metric {best!r} via token overlap.",
        )


DEFAULT_METRIC_RESOLVER = MetricResolver()


def resolve_secondary_metric(
    request_metric: str,
    available_metrics: Sequence[str] | Iterable[str],
    *,
    measurement_hints: Sequence[str] | None = None,
    resolver: MetricResolver | None = None,
) -> MetricResolution:
    return (resolver or DEFAULT_METRIC_RESOLVER).resolve(
        request_metric,
        available_metrics,
        measurement_hints=measurement_hints,
    )

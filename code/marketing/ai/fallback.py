"""Deterministic fallback when no live AI provider is configured.

Results are labeled ``mode="deterministic_fallback"`` and must never be
described as LLM responses.
"""

from __future__ import annotations

import json
from typing import Any, Sequence

from .provider import AIProvider, AIResponse, MessageContent, ProviderUsage


class DeterministicFallbackProvider(AIProvider):
    name = "deterministic_fallback"

    def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        contents: Sequence[MessageContent] | None = None,
        prompt_version: str = "v1",
    ) -> AIResponse:
        key = self.cache.make_key(
            provider=self.name,
            model="deterministic",
            operation="generate_text",
            prompt_version=prompt_version,
            payload={"prompt": prompt, "system": system, "has_media": bool(contents)},
        )
        cached = self._cache_get(key)
        if cached is not None:
            cached.mode = "deterministic_fallback"
            self._record_usage(operation="generate_text", response=cached, cache_hit=True)
            return cached

        wants_json = "json" in (system or "").lower() or "JSON" in (prompt or "")
        if wants_json:
            payload = _deterministic_json(prompt)
            text = json.dumps(payload, ensure_ascii=False)
            response = AIResponse(
                text=text,
                json_data=payload,
                model="deterministic",
                provider=self.name,
                usage=ProviderUsage(source="none"),
                mode="deterministic_fallback",
            )
        else:
            text = (
                "[deterministic_fallback] No live AI provider configured. "
                "Use evidence-store observations instead of multimodal inference."
            )
            response = AIResponse(
                text=text,
                model="deterministic",
                provider=self.name,
                usage=ProviderUsage(source="none"),
                mode="deterministic_fallback",
            )

        self._cache_set(key, response)
        self._record_usage(operation="generate_text", response=response)
        return response


def _deterministic_json(prompt: str) -> dict[str, Any]:
    """Conservative empty structured payload — never invents constraints."""
    lower = prompt.lower()
    if "constraint" in lower or "interpret" in lower:
        return {
            "hold_all_funding": False,
            "require_positive_contribution": False,
            "allow_partial_window": False,
            "allow_projected": False,
            "fixed_bookings": [],
            "shared_caps": [],
            "ad_economics": [],
            "stress_tests": [],
            "items": [],
            "unresolved": [],
            "creative_observation_requirements": [],
            "ab_comparison_requirements": [],
            "proposed_test": None,
            "peer_benchmark_requirements": [],
            "excerpts": [],
            "source": "deterministic_fallback",
            "note": "No live provider; empty AI extraction. Use column/regex constraints only.",
        }
    if "image" in lower or "creative" in lower or "video" in lower:
        return {
            "observations": [],
            "source": "deterministic_fallback",
            "note": "Multimodal inspection unavailable without a configured provider.",
        }
    return {"source": "deterministic_fallback", "note": "No live provider configured."}

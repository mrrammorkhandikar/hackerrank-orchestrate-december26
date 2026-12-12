"""Dated public list prices for estimated API cost controls.

Only models with an explicit source/date may be used for hard spending caps.
Unknown models yield None — callers must treat that as non-enforceable cost.
"""

from __future__ import annotations

from typing import Any

# Conservative per-call token budgets used BEFORE a provider request when
# actual token counts are not yet known. Sized for multimodal prompts plus
# multiple video stills in one request (overestimate preferred for SpendGuard).
CONSERVATIVE_INPUT_TOKENS = 48_000
CONSERVATIVE_OUTPUT_TOKENS = 1_024

# Soft output bound requested from the provider when supported.
MAX_OUTPUT_TOKENS = 1_024

# Documented list prices (USD per 1M tokens). Update date and source when changing.
PRICING_CATALOG: dict[str, dict[str, Any]] = {
    "gemini-2.5-flash-lite": {
        "input_per_mtok": 0.10,
        "output_per_mtok": 0.40,
        "source": "https://ai.google.dev/gemini-api/docs/pricing",
        "as_of": "2026-12-12",
        "notes": "Paid tier text/image/video input; output includes thinking tokens.",
    },
    "gemini-3.1-flash-lite": {
        "input_per_mtok": 0.25,
        "output_per_mtok": 1.50,
        "source": "https://ai.google.dev/gemini-api/docs/pricing",
        "as_of": "2026-12-12",
        "notes": "Paid tier text/image/video input; output includes thinking tokens.",
    },
    "gemini-3.5-flash-lite": {
        "input_per_mtok": 0.30,
        "output_per_mtok": 2.50,
        "source": "https://ai.google.dev/gemini-api/docs/pricing",
        "as_of": "2026-12-12",
        "notes": "Paid tier multimodal; output includes thinking tokens.",
    },
}

PRICING_SOURCE_NOTE = (
    "Cost estimation uses PRICING_CATALOG entries with an explicit source and date. "
    "If a model has no catalog entry and the provider did not report cost, cost is marked unknown "
    "and hard spending caps cannot be treated as reliable."
)

# Preferred pilot model: affordable multimodal, listed on official pricing page.
# gemini-2.0-flash was shut down 2026-06-01 per Google deprecations docs.
# gemini-2.5-flash-lite is blocked for new API users (404); Google directs to 3.5-flash-lite.
SELECTED_PILOT_MODEL = "gemini-3.5-flash-lite"
SELECTED_PILOT_FALLBACK_MODEL = "gemini-3.1-flash-lite"


def estimate_cost_usd(model: str | None, input_tokens: int, output_tokens: int) -> float | None:
    if not model or model not in PRICING_CATALOG:
        return None
    entry = PRICING_CATALOG[model]
    in_rate = entry.get("input_per_mtok")
    out_rate = entry.get("output_per_mtok")
    if in_rate is None or out_rate is None:
        return None
    return (input_tokens / 1_000_000.0) * float(in_rate) + (output_tokens / 1_000_000.0) * float(out_rate)


def conservative_call_cost_usd(model: str | None) -> float | None:
    """Worst-case estimated cost for one upcoming call (pre-request)."""
    return estimate_cost_usd(model, CONSERVATIVE_INPUT_TOKENS, CONSERVATIVE_OUTPUT_TOKENS)


def pricing_known(model: str | None) -> bool:
    return bool(model) and model in PRICING_CATALOG

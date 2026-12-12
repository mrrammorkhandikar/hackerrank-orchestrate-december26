"""AI provider protocol, response types, and factory."""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

from .cache import ResponseCache
from .config import ProviderConfig, load_provider_config
from .errors import AIProviderError
from .pricing import estimate_cost_usd
from .spend_guard import SpendGuard
from .usage import UsageEvent, UsageTracker

__all__ = [
    "AIProvider",
    "AIProviderError",
    "AIResponse",
    "MessageContent",
    "ProviderUsage",
    "create_provider",
]


@dataclass
class ProviderUsage:
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float | None = None
    source: str = "none"  # provider_reported | estimated | none


@dataclass
class MessageContent:
    """Multimodal message part."""

    type: str  # text | image_path | image_bytes
    text: str | None = None
    path: str | None = None
    mime_type: str | None = None
    data: bytes | None = None


@dataclass
class AIResponse:
    text: str
    json_data: Any | None = None
    model: str | None = None
    provider: str = "unknown"
    usage: ProviderUsage = field(default_factory=ProviderUsage)
    cached: bool = False
    mode: str = "live"  # live | mock | deterministic_fallback
    raw: Any = None
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    error: str | None = None

    @property
    def is_llm(self) -> bool:
        """True only for live or mock-labeled provider responses (not deterministic fallback)."""
        return self.mode in {"live", "mock"}


class AIProvider(ABC):
    name: str = "base"

    def __init__(
        self,
        config: ProviderConfig,
        *,
        cache: ResponseCache | None = None,
        usage: UsageTracker | None = None,
        spend_guard: SpendGuard | None = None,
    ) -> None:
        self.config = config
        self.cache = cache or ResponseCache(config.cache_dir, enabled=config.enable_cache)
        self.usage = usage or UsageTracker()
        self.spend_guard = spend_guard

    @abstractmethod
    def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        contents: Sequence[MessageContent] | None = None,
        prompt_version: str = "v1",
    ) -> AIResponse:
        raise NotImplementedError

    def generate_json(
        self,
        prompt: str,
        *,
        system: str | None = None,
        contents: Sequence[MessageContent] | None = None,
        schema_hint: str | None = None,
        prompt_version: str = "v1",
    ) -> AIResponse:
        json_system = (system or "") + (
            "\nRespond with a single JSON object only. Do not invent IDs, dates, or money values."
        )
        if schema_hint:
            json_system += f"\nSchema hint:\n{schema_hint}"
        response = self.generate_text(
            prompt,
            system=json_system.strip(),
            contents=contents,
            prompt_version=prompt_version,
        )
        if response.json_data is None and response.text:
            response.json_data = _safe_parse_json(response.text)
        return response

    def analyze_image(
        self,
        image_path: str | Path,
        prompt: str,
        *,
        system: str | None = None,
        prompt_version: str = "v1",
    ) -> AIResponse:
        contents = [
            MessageContent(type="image_path", path=str(image_path)),
            MessageContent(type="text", text=prompt),
        ]
        return self.generate_text(
            prompt,
            system=system or "Describe only what is visible in the image. Do not invent details.",
            contents=contents,
            prompt_version=prompt_version,
        )

    def _cache_get(self, key: str) -> AIResponse | None:
        payload = self.cache.get(key)
        if not payload:
            return None
        usage = ProviderUsage(**payload.get("usage", {})) if payload.get("usage") else ProviderUsage()
        return AIResponse(
            text=payload.get("text", ""),
            json_data=payload.get("json_data"),
            model=payload.get("model"),
            provider=payload.get("provider", self.name),
            usage=usage,
            cached=True,
            mode=payload.get("mode", "live"),
            tool_calls=list(payload.get("tool_calls") or []),
        )

    def _cache_set(self, key: str, response: AIResponse) -> None:
        self.cache.set(
            key,
            {
                "text": response.text,
                "json_data": response.json_data,
                "model": response.model,
                "provider": response.provider,
                "usage": {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                    "total_tokens": response.usage.total_tokens,
                    "estimated_cost_usd": response.usage.estimated_cost_usd,
                    "source": response.usage.source,
                },
                "mode": response.mode,
                "tool_calls": response.tool_calls,
            },
        )

    def _record_usage(
        self,
        *,
        operation: str,
        response: AIResponse | None = None,
        error: str | None = None,
        cache_hit: bool = False,
        attempt: int | None = None,
    ) -> None:
        usage = response.usage if response else ProviderUsage()
        # case_id is stamped from thread-local context inside UsageTracker.record.
        self.usage.record(
            UsageEvent(
                provider=self.name,
                model=(response.model if response else self.config.model),
                operation=operation,
                input_tokens=usage.input_tokens,
                output_tokens=usage.output_tokens,
                total_tokens=usage.total_tokens or (usage.input_tokens + usage.output_tokens),
                estimated_cost_usd=usage.estimated_cost_usd,
                usage_source="none" if cache_hit else usage.source,
                cache_hit=cache_hit,
                error=error,
                attempt=attempt,
                success=False if error else True,
            )
        )

    def _attach_estimated_cost(self, response: AIResponse) -> AIResponse:
        if response.usage.estimated_cost_usd is None:
            est = estimate_cost_usd(
                response.model or self.config.model,
                response.usage.input_tokens,
                response.usage.output_tokens,
            )
            if est is not None:
                response.usage.estimated_cost_usd = est
                if response.usage.source in {"none", "provider_reported"}:
                    # Keep provider token source; mark cost as estimated from catalog.
                    if response.usage.source == "none":
                        response.usage.source = "estimated"
        return response

    def _with_retries(self, operation: str, fn):
        attempts = max(0, self.config.max_retries) + 1
        last_error: Exception | None = None
        for attempt in range(attempts):
            reserved = 0.0
            authorized = False
            try:
                if self.spend_guard is not None:
                    reserved = self.spend_guard.authorize_live_call()
                    authorized = True
                response = fn()
                if isinstance(response, AIResponse):
                    response = self._attach_estimated_cost(response)
                if authorized and self.spend_guard is not None:
                    actual = None
                    if isinstance(response, AIResponse):
                        actual = response.usage.estimated_cost_usd
                    self.spend_guard.settle_live_call(reserved_usd=reserved, actual_cost_usd=actual)
                # Successful usage is recorded by the concrete provider after retries.
                return response
            except AIProviderError as exc:
                last_error = exc
                if authorized and self.spend_guard is not None:
                    # Failed attempt still consumed a call slot; release cost reserve only.
                    self.spend_guard.settle_live_call(reserved_usd=reserved, actual_cost_usd=0.0)
                # Persist every failed attempt (including intermediate retries).
                self._record_usage(operation=operation, error=str(exc), attempt=attempt + 1)
                if not getattr(exc, "retryable", False) or attempt >= attempts - 1:
                    raise
                time.sleep(self.config.retry_backoff_seconds * (attempt + 1))
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if authorized and self.spend_guard is not None:
                    self.spend_guard.settle_live_call(reserved_usd=reserved, actual_cost_usd=0.0)
                self._record_usage(operation=operation, error=str(exc), attempt=attempt + 1)
                raise AIProviderError(str(exc), retryable=False) from exc
        assert last_error is not None
        raise last_error


def _safe_parse_json(text: str) -> Any | None:
    import json
    import re

    raw = text.strip()
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}|\[[\s\S]*\]", raw)
        if not match:
            return None
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return None


def create_provider(
    config: ProviderConfig | None = None,
    *,
    usage: UsageTracker | None = None,
    force: str | None = None,
    spend_guard: SpendGuard | None = None,
) -> AIProvider:
    """Create a provider. Never performs paid calls unless allow_paid_calls is set."""
    cfg = config or load_provider_config()
    name = (force or cfg.resolved_provider_name()).lower()

    from .fallback import DeterministicFallbackProvider
    from .mock_provider import MockProvider

    if name in {"mock", "test"}:
        return MockProvider(cfg, usage=usage, spend_guard=spend_guard)
    if name in {"fallback", "deterministic", "none"}:
        return DeterministicFallbackProvider(cfg, usage=usage, spend_guard=spend_guard)

    if name == "openai":
        if not cfg.credentials_present or not cfg.allow_paid_calls:
            return DeterministicFallbackProvider(cfg, usage=usage, spend_guard=spend_guard)
        from .openai_provider import OpenAIProvider

        return OpenAIProvider(cfg, usage=usage, spend_guard=spend_guard)

    if name == "gemini":
        if not cfg.credentials_present or not cfg.allow_paid_calls:
            return DeterministicFallbackProvider(cfg, usage=usage, spend_guard=spend_guard)
        from .gemini_provider import GeminiProvider

        return GeminiProvider(cfg, usage=usage, spend_guard=spend_guard)

    # auto with no paid auth → deterministic fallback
    return DeterministicFallbackProvider(cfg, usage=usage, spend_guard=spend_guard)

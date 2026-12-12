"""AI provider protocol, response types, and factory."""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

from .cache import ResponseCache
from .config import ProviderConfig, load_provider_config
from .usage import UsageEvent, UsageTracker


class AIProviderError(Exception):
    """Raised for provider failures after retries are exhausted or hard errors."""

    def __init__(self, message: str, *, retryable: bool = False, status_code: int | None = None):
        super().__init__(message)
        self.retryable = retryable
        self.status_code = status_code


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
    ) -> None:
        self.config = config
        self.cache = cache or ResponseCache(config.cache_dir, enabled=config.enable_cache)
        self.usage = usage or UsageTracker()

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
    ) -> None:
        usage = response.usage if response else ProviderUsage()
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
            )
        )

    def _with_retries(self, operation: str, fn):
        attempts = max(0, self.config.max_retries) + 1
        last_error: Exception | None = None
        for attempt in range(attempts):
            try:
                return fn()
            except AIProviderError as exc:
                last_error = exc
                if not exc.retryable or attempt >= attempts - 1:
                    self._record_usage(operation=operation, error=str(exc))
                    raise
                time.sleep(self.config.retry_backoff_seconds * (attempt + 1))
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                self._record_usage(operation=operation, error=str(exc))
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
) -> AIProvider:
    """Create a provider. Never performs paid calls unless allow_paid_calls is set."""
    cfg = config or load_provider_config()
    name = (force or cfg.resolved_provider_name()).lower()

    from .fallback import DeterministicFallbackProvider
    from .mock_provider import MockProvider

    if name in {"mock", "test"}:
        return MockProvider(cfg, usage=usage)
    if name in {"fallback", "deterministic", "none"}:
        return DeterministicFallbackProvider(cfg, usage=usage)

    if name == "openai":
        if not cfg.credentials_present or not cfg.allow_paid_calls:
            return DeterministicFallbackProvider(cfg, usage=usage)
        from .openai_provider import OpenAIProvider

        return OpenAIProvider(cfg, usage=usage)

    if name == "gemini":
        if not cfg.credentials_present or not cfg.allow_paid_calls:
            return DeterministicFallbackProvider(cfg, usage=usage)
        from .gemini_provider import GeminiProvider

        return GeminiProvider(cfg, usage=usage)

    # auto with no paid auth → deterministic fallback
    return DeterministicFallbackProvider(cfg, usage=usage)

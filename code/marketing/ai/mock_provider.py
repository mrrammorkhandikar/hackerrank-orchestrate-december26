"""Mock AI provider for automated tests (never reported as a live LLM)."""

from __future__ import annotations

import json
from typing import Any, Callable, Sequence

from .cache import ResponseCache
from .config import ProviderConfig
from .provider import AIProvider, AIProviderError, AIResponse, MessageContent, ProviderUsage
from .usage import UsageTracker


class MockProvider(AIProvider):
    """Configurable mock that returns scripted responses.

    Responses are labeled ``mode="mock"`` — never as live LLM output.
    """

    name = "mock"

    def __init__(
        self,
        config: ProviderConfig | None = None,
        *,
        cache: ResponseCache | None = None,
        usage: UsageTracker | None = None,
        spend_guard: Any = None,
        responses: dict[str, Any] | None = None,
        handler: Callable[..., AIResponse] | None = None,
        fail_times: int = 0,
        fail_with: Exception | None = None,
    ) -> None:
        cfg = config or ProviderConfig(provider="mock", model="mock-model", enable_cache=False)
        super().__init__(cfg, cache=cache, usage=usage, spend_guard=spend_guard)
        self.responses = responses or {}
        self.handler = handler
        self.fail_times = fail_times
        self.fail_with = fail_with or AIProviderError("mock failure", retryable=True, status_code=429)
        self.calls: list[dict[str, Any]] = []

    def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        contents: Sequence[MessageContent] | None = None,
        prompt_version: str = "v1",
    ) -> AIResponse:
        self.calls.append(
            {
                "prompt": prompt,
                "system": system,
                "contents": contents,
                "prompt_version": prompt_version,
            }
        )
        if self.fail_times > 0:
            self.fail_times -= 1
            self._record_usage(operation="generate_text", error=str(self.fail_with))
            raise self.fail_with

        key = self.cache.make_key(
            provider=self.name,
            model=self.config.model,
            operation="generate_text",
            prompt_version=prompt_version,
            payload={"prompt": prompt, "system": system},
        )
        cached = self._cache_get(key)
        if cached is not None:
            cached.mode = "mock"
            self._record_usage(operation="generate_text", response=cached, cache_hit=True)
            return cached

        if self.handler is not None:
            response = self.handler(prompt=prompt, system=system, contents=contents)
        elif "json" in (system or "").lower() or "JSON" in prompt:
            payload = self.responses.get("json", {"ok": True, "source": "mock"})
            text = json.dumps(payload)
            response = AIResponse(
                text=text,
                json_data=payload,
                model=self.config.model or "mock-model",
                provider=self.name,
                usage=ProviderUsage(input_tokens=10, output_tokens=5, total_tokens=15, source="estimated"),
                mode="mock",
            )
        else:
            text = str(self.responses.get("text", "mock response"))
            response = AIResponse(
                text=text,
                model=self.config.model or "mock-model",
                provider=self.name,
                usage=ProviderUsage(input_tokens=8, output_tokens=4, total_tokens=12, source="estimated"),
                mode="mock",
            )

        self._cache_set(key, response)
        self._record_usage(operation="generate_text", response=response)
        return response

"""Phase 4 AI provider abstraction tests (mocked; no paid calls)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from _support import CODE_DIR

from marketing.ai.cache import ResponseCache
from marketing.ai.config import ProviderConfig
from marketing.ai.fallback import DeterministicFallbackProvider
from marketing.ai.mock_provider import MockProvider
from marketing.ai.provider import AIProviderError, create_provider
from marketing.ai.usage import UsageTracker


class ProviderTests(unittest.TestCase):
    def test_mock_text_and_json(self) -> None:
        provider = MockProvider(responses={"text": "hello", "json": {"a": 1}})
        text = provider.generate_text("say hi")
        self.assertEqual(text.mode, "mock")
        self.assertEqual(text.text, "hello")
        self.assertTrue(text.is_llm)
        js = provider.generate_json("return json", system="Respond with JSON")
        self.assertEqual(js.json_data, {"a": 1})

    def test_mock_invalid_json_stays_none_when_handler_returns_plain(self) -> None:
        provider = MockProvider(handler=lambda **kwargs: __import__("marketing.ai.provider", fromlist=["AIResponse"]).AIResponse(
            text="not-json",
            model="mock-model",
            provider="mock",
            mode="mock",
        ))
        resp = provider.generate_json("x")
        self.assertIsNone(resp.json_data)

    def test_retry_limit(self) -> None:
        provider = MockProvider(
            config=ProviderConfig(provider="mock", max_retries=1, enable_cache=False),
            fail_times=3,
            fail_with=AIProviderError("rate", retryable=True, status_code=429),
        )
        # MockProvider raises immediately without using _with_retries — simulate retry via wrapper.
        calls = {"n": 0}

        class RetryMock(MockProvider):
            def generate_text(self, prompt, **kwargs):
                def _fn():
                    calls["n"] += 1
                    if calls["n"] <= 2:
                        raise AIProviderError("rate", retryable=True, status_code=429)
                    return super(RetryMock, self).generate_text(prompt, **kwargs)

                return self._with_retries("generate_text", _fn)

        p = RetryMock(config=ProviderConfig(provider="mock", max_retries=2, retry_backoff_seconds=0, enable_cache=False))
        resp = p.generate_text("ok")
        self.assertEqual(resp.mode, "mock")
        self.assertGreaterEqual(calls["n"], 3)

    def test_cache_hit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cache = ResponseCache(Path(tmp), enabled=True)
            cfg = ProviderConfig(provider="mock", model="mock-model", enable_cache=True, cache_dir=Path(tmp))
            p = MockProvider(config=cfg, cache=cache, responses={"text": "cached-value"})
            a = p.generate_text("prompt", prompt_version="v1")
            b = p.generate_text("prompt", prompt_version="v1")
            self.assertFalse(a.cached)
            self.assertTrue(b.cached)
            self.assertEqual(b.text, "cached-value")

    def test_fallback_not_described_as_llm(self) -> None:
        p = DeterministicFallbackProvider(ProviderConfig(provider="fallback", enable_cache=False))
        resp = p.generate_text("hello")
        self.assertEqual(resp.mode, "deterministic_fallback")
        self.assertFalse(resp.is_llm)
        self.assertEqual(resp.usage.source, "none")

    def test_create_provider_defaults_to_fallback_without_paid(self) -> None:
        p = create_provider(ProviderConfig(provider="auto", api_key=None, allow_paid_calls=False, enable_cache=False))
        self.assertEqual(p.name, "deterministic_fallback")

    def test_usage_tracker_zero_for_fallback(self) -> None:
        usage = UsageTracker()
        p = DeterministicFallbackProvider(ProviderConfig(provider="fallback", enable_cache=False), usage=usage)
        p.generate_text("x")
        self.assertEqual(usage.model_call_count, 0)
        self.assertEqual(usage.total_tokens, 0)

    def test_openai_refuses_without_allow_paid(self) -> None:
        from marketing.ai.openai_provider import OpenAIProvider

        p = OpenAIProvider(ProviderConfig(provider="openai", api_key="x", model="x", allow_paid_calls=False))
        with self.assertRaises(AIProviderError):
            p.generate_text("hi")


if __name__ == "__main__":
    unittest.main()

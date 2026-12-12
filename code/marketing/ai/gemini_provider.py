"""Google Gemini provider using the google-genai SDK when available.

Paid calls require MARKETING_AI_ALLOW_PAID=1 and GOOGLE_API_KEY / GEMINI_API_KEY.
Model name comes from MARKETING_AI_MODEL (no hardcoded outdated default).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

from .provider import (
    AIProvider,
    AIProviderError,
    AIResponse,
    MessageContent,
    ProviderUsage,
    _safe_parse_json,
)


class GeminiProvider(AIProvider):
    name = "gemini"

    def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        contents: Sequence[MessageContent] | None = None,
        prompt_version: str = "v1",
    ) -> AIResponse:
        if not self.config.allow_paid_calls:
            raise AIProviderError("Paid Gemini calls are disabled (MARKETING_AI_ALLOW_PAID).", retryable=False)
        if not self.config.api_key:
            raise AIProviderError("GOOGLE_API_KEY / GEMINI_API_KEY is not configured.", retryable=False)
        if not self.config.model:
            raise AIProviderError(
                "MARKETING_AI_MODEL must be set explicitly for live Gemini calls.",
                retryable=False,
            )

        key = self.cache.make_key(
            provider=self.name,
            model=self.config.model,
            operation="generate_text",
            prompt_version=prompt_version,
            payload={"prompt": prompt, "system": system, "contents": _content_fingerprint(contents)},
        )
        cached = self._cache_get(key)
        if cached is not None:
            self._record_usage(operation="generate_text", response=cached, cache_hit=True)
            return cached

        def _call() -> AIResponse:
            try:
                from google import genai  # type: ignore
                from google.genai import types  # type: ignore
            except ImportError as exc:
                raise AIProviderError(
                    "google-genai package is not installed. pip install google-genai",
                    retryable=False,
                ) from exc

            client = genai.Client(api_key=self.config.api_key)
            parts: list[Any] = []
            if contents:
                for part in contents:
                    if part.type == "text" and part.text:
                        parts.append(part.text)
                    elif part.type == "image_path" and part.path:
                        data = Path(part.path).read_bytes()
                        mime = part.mime_type or "image/jpeg"
                        parts.append(types.Part.from_bytes(data=data, mime_type=mime))
            if not parts:
                parts = [prompt]
            elif prompt and not any(isinstance(p, str) and p == prompt for p in parts):
                parts.insert(0, prompt)

            from .pricing import MAX_OUTPUT_TOKENS, estimate_cost_usd

            gen_kwargs: dict[str, Any] = {"max_output_tokens": MAX_OUTPUT_TOKENS}
            if self.config.temperature is not None:
                gen_kwargs["temperature"] = float(self.config.temperature)
            if system:
                gen_kwargs["system_instruction"] = system
            config = types.GenerateContentConfig(**gen_kwargs)

            try:
                result = client.models.generate_content(
                    model=self.config.model,
                    contents=parts,
                    config=config,
                )
            except Exception as exc:  # noqa: BLE001
                msg = str(exc).lower()
                retryable = "rate" in msg or "429" in msg or "resource exhausted" in msg or "timeout" in msg
                raise AIProviderError(str(exc), retryable=retryable) from exc

            text = getattr(result, "text", None) or ""
            usage = ProviderUsage(source="provider_reported")
            meta = getattr(result, "usage_metadata", None)
            if meta is not None:
                usage.input_tokens = int(getattr(meta, "prompt_token_count", 0) or 0)
                usage.output_tokens = int(getattr(meta, "candidates_token_count", 0) or 0)
                usage.total_tokens = int(getattr(meta, "total_token_count", 0) or 0) or (
                    usage.input_tokens + usage.output_tokens
                )
            est = estimate_cost_usd(self.config.model, usage.input_tokens, usage.output_tokens)
            if est is not None:
                usage.estimated_cost_usd = est
            return AIResponse(
                text=text,
                json_data=_safe_parse_json(text),
                model=self.config.model,
                provider=self.name,
                usage=usage,
                mode="live",
                raw=result,
            )

        response = self._with_retries("generate_text", _call)
        self._cache_set(key, response)
        self._record_usage(operation="generate_text", response=response)
        return response


def _content_fingerprint(contents: Sequence[MessageContent] | None) -> list[dict[str, Any]]:
    if not contents:
        return []
    return [{"type": c.type, "text": c.text, "path": c.path, "mime_type": c.mime_type} for c in contents]

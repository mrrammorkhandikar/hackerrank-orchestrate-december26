"""OpenAI provider using the official SDK when available.

Paid calls require MARKETING_AI_ALLOW_PAID=1 and OPENAI_API_KEY.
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


class OpenAIProvider(AIProvider):
    name = "openai"

    def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        contents: Sequence[MessageContent] | None = None,
        prompt_version: str = "v1",
    ) -> AIResponse:
        if not self.config.allow_paid_calls:
            raise AIProviderError("Paid OpenAI calls are disabled (MARKETING_AI_ALLOW_PAID).", retryable=False)
        if not self.config.api_key:
            raise AIProviderError("OPENAI_API_KEY is not configured.", retryable=False)
        if not self.config.model:
            raise AIProviderError(
                "MARKETING_AI_MODEL must be set explicitly for live OpenAI calls.",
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
                from openai import OpenAI  # type: ignore
            except ImportError as exc:
                raise AIProviderError(
                    "openai package is not installed. pip install openai",
                    retryable=False,
                ) from exc

            client_kwargs: dict[str, Any] = {"api_key": self.config.api_key, "timeout": self.config.timeout_seconds}
            if self.config.base_url:
                client_kwargs["base_url"] = self.config.base_url
            client = OpenAI(**client_kwargs)

            messages: list[dict[str, Any]] = []
            if system:
                messages.append({"role": "system", "content": system})
            user_content: Any
            if contents:
                parts: list[dict[str, Any]] = []
                for part in contents:
                    if part.type == "text" and part.text:
                        parts.append({"type": "text", "text": part.text})
                    elif part.type == "image_path" and part.path:
                        import base64

                        data = Path(part.path).read_bytes()
                        b64 = base64.standard_b64encode(data).decode("ascii")
                        mime = part.mime_type or "image/jpeg"
                        parts.append(
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:{mime};base64,{b64}"},
                            }
                        )
                if not any(p.get("type") == "text" for p in parts):
                    parts.insert(0, {"type": "text", "text": prompt})
                user_content = parts
            else:
                user_content = prompt
            messages.append({"role": "user", "content": user_content})

            try:
                completion = client.chat.completions.create(
                    model=self.config.model,
                    messages=messages,
                    temperature=self.config.temperature if self.config.temperature is not None else 0,
                )
            except Exception as exc:  # noqa: BLE001
                msg = str(exc).lower()
                retryable = "rate" in msg or "429" in msg or "timeout" in msg
                raise AIProviderError(str(exc), retryable=retryable) from exc

            choice = completion.choices[0].message
            text = choice.content or ""
            usage = ProviderUsage(source="provider_reported")
            if getattr(completion, "usage", None) is not None:
                usage.input_tokens = int(getattr(completion.usage, "prompt_tokens", 0) or 0)
                usage.output_tokens = int(getattr(completion.usage, "completion_tokens", 0) or 0)
                usage.total_tokens = int(getattr(completion.usage, "total_tokens", 0) or 0) or (
                    usage.input_tokens + usage.output_tokens
                )
            response = AIResponse(
                text=text,
                json_data=_safe_parse_json(text),
                model=self.config.model,
                provider=self.name,
                usage=usage,
                mode="live",
                raw=completion,
            )
            return response

        response = self._with_retries("generate_text", _call)
        self._cache_set(key, response)
        self._record_usage(operation="generate_text", response=response)
        return response


def _content_fingerprint(contents: Sequence[MessageContent] | None) -> list[dict[str, Any]]:
    if not contents:
        return []
    out = []
    for c in contents:
        out.append({"type": c.type, "text": c.text, "path": c.path, "mime_type": c.mime_type})
    return out

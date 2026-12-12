"""Environment-driven AI provider configuration (no hardcoded model names)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


def _env(name: str, default: str | None = None) -> str | None:
    value = os.environ.get(name)
    if value is None or str(value).strip() == "":
        return default
    return str(value).strip()


def _env_float(name: str, default: float) -> float:
    raw = _env(name)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _env_int(name: str, default: int) -> int:
    raw = _env(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _env_bool(name: str, default: bool = False) -> bool:
    raw = _env(name)
    if raw is None:
        return default
    return raw.lower() in {"1", "true", "yes", "on"}


@dataclass
class ProviderConfig:
    """Runtime provider settings loaded from environment variables."""

    provider: str = "auto"  # auto | mock | fallback | openai | gemini | none
    model: str | None = None
    api_key: str | None = None
    base_url: str | None = None
    timeout_seconds: float = 30.0
    max_retries: int = 2
    retry_backoff_seconds: float = 1.0
    enable_cache: bool = True
    cache_dir: Path | None = None
    allow_paid_calls: bool = False
    temperature: float | None = 0.0
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def credentials_present(self) -> bool:
        return bool(self.api_key)

    def resolved_provider_name(self) -> str:
        name = (self.provider or "auto").lower()
        if name != "auto":
            return name
        if self.api_key and (_env("OPENAI_API_KEY") == self.api_key or _env("MARKETING_AI_PROVIDER") is None):
            # Prefer explicit MARKETING_AI_PROVIDER; otherwise sniff keys.
            pass
        if _env("OPENAI_API_KEY"):
            return "openai"
        if _env("GOOGLE_API_KEY") or _env("GEMINI_API_KEY"):
            return "gemini"
        return "fallback"


def load_provider_config(*, repo_root: Path | None = None) -> ProviderConfig:
    """Load provider config from environment.

    Never invents credentials. Paid live calls require MARKETING_AI_ALLOW_PAID=1
    in addition to an API key.
    """
    provider = (_env("MARKETING_AI_PROVIDER", "auto") or "auto").lower()
    model = _env("MARKETING_AI_MODEL")  # intentionally optional; SDKs may use their default

    api_key = None
    base_url = _env("MARKETING_AI_BASE_URL")
    if provider in ("openai", "auto"):
        api_key = _env("OPENAI_API_KEY") or api_key
        base_url = base_url or _env("OPENAI_BASE_URL")
    if provider in ("gemini", "auto") and not api_key:
        api_key = _env("GOOGLE_API_KEY") or _env("GEMINI_API_KEY")

    cache_raw = _env("MARKETING_AI_CACHE_DIR")
    if cache_raw:
        cache_dir = Path(cache_raw)
    elif repo_root is not None:
        cache_dir = repo_root / "code" / "caches" / "ai"
    else:
        cache_dir = Path("code") / "caches" / "ai"

    return ProviderConfig(
        provider=provider,
        model=model,
        api_key=api_key,
        base_url=base_url,
        timeout_seconds=_env_float("MARKETING_AI_TIMEOUT_SECONDS", 30.0),
        max_retries=_env_int("MARKETING_AI_MAX_RETRIES", 2),
        retry_backoff_seconds=_env_float("MARKETING_AI_RETRY_BACKOFF_SECONDS", 1.0),
        enable_cache=_env_bool("MARKETING_AI_ENABLE_CACHE", True),
        cache_dir=cache_dir,
        allow_paid_calls=_env_bool("MARKETING_AI_ALLOW_PAID", False),
        temperature=_env_float("MARKETING_AI_TEMPERATURE", 0.0),
    )

"""Shared AI provider exception types."""

from __future__ import annotations


class AIProviderError(Exception):
    """Raised for provider failures after retries are exhausted or hard errors."""

    def __init__(self, message: str, *, retryable: bool = False, status_code: int | None = None):
        super().__init__(message)
        self.retryable = retryable
        self.status_code = status_code

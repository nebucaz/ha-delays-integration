"""Exception taxonomy for the delay-meter Public API client."""

from __future__ import annotations


class DelayMeterError(Exception):
    """Base exception for all delay-meter API client errors."""


class DelayMeterAuthError(DelayMeterError):
    """Raised on HTTP 401 — missing, invalid, or revoked API key."""


class DelayMeterRateLimitError(DelayMeterError):
    """Raised on HTTP 429 — rate limit exceeded.

    Carries the exact `Retry-After` value (integer seconds) the caller
    should wait before retrying, per the API's documented contract.
    """

    def __init__(self, retry_after: int) -> None:
        super().__init__(f"Rate limit exceeded, retry after {retry_after}s")
        self.retry_after = retry_after


class DelayMeterConnectionError(DelayMeterError):
    """Raised on network failure, timeout, or a non-JSON/unexpected-schema response."""


class DelayMeterUnknownError(DelayMeterError):
    """Raised on HTTP 500 or any other unexpected status."""

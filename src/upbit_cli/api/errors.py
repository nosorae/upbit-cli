"""Error types for upbit-cli."""

from __future__ import annotations

from typing import Any


class UpbitError(RuntimeError):
    """Base class for Upbit client errors."""


class UpbitTransportError(UpbitError):
    """Raised when the HTTP transport layer fails."""


class UpbitApiError(UpbitError):
    """Raised when the Upbit API returns an error payload."""

    def __init__(
        self,
        *,
        name: str,
        message: str,
        status_code: int | None = None,
        payload: Any = None,
    ) -> None:
        self.name = name
        self.message = message
        self.status_code = status_code
        self.payload = payload
        detail = f"[{name}] {message}" if name else message
        if status_code is not None:
            detail = f"{detail} (status={status_code})"
        super().__init__(detail)


class UpbitRateLimitError(UpbitApiError):
    """Raised when Upbit rate-limits the request."""

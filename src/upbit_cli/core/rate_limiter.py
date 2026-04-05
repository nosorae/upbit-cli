"""Simple group-aware rate limiting for Upbit REST calls."""

from __future__ import annotations

import threading
import time
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class RemainingReq:
    """Parsed `Remaining-Req` header values."""

    group: str | None
    min: int | None
    sec: int | None


def parse_remaining_req(header_value: str | None) -> RemainingReq | None:
    """Parse Upbit's `Remaining-Req` response header."""

    if not header_value:
        return None
    parts: dict[str, str] = {}
    for chunk in header_value.split(";"):
        if "=" not in chunk:
            continue
        key, value = chunk.split("=", 1)
        parts[key.strip()] = value.strip()
    return RemainingReq(
        group=parts.get("group"),
        min=_to_int(parts.get("min")),
        sec=_to_int(parts.get("sec")),
    )


def _to_int(value: str | None) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except ValueError:
        return None


class _SlidingWindowLimiter:
    def __init__(self, max_calls: int, period: float = 1.0) -> None:
        self._max_calls = max_calls
        self._period = period
        self._calls: deque[float] = deque()
        self._lock = threading.Lock()

    def acquire(self) -> None:
        while True:
            sleep_for = 0.0
            with self._lock:
                now = time.monotonic()
                while self._calls and self._calls[0] <= now - self._period:
                    self._calls.popleft()
                if len(self._calls) < self._max_calls:
                    self._calls.append(now)
                    return
                sleep_for = self._calls[0] + self._period - now
            if sleep_for > 0:
                time.sleep(sleep_for)


class GroupRateLimiter:
    """Thin wrapper around per-group sliding-window limiters."""

    DEFAULT_LIMITS = {
        "quotation": 10,
        "exchange": 30,
        "order": 8,
    }

    def __init__(self, limits: dict[str, int] | None = None) -> None:
        merged_limits = {**self.DEFAULT_LIMITS, **(limits or {})}
        self._limiters = {
            name: _SlidingWindowLimiter(max_calls=max_calls)
            for name, max_calls in merged_limits.items()
        }
        self._last_seen: dict[str, RemainingReq] = {}

    def acquire(self, group: str) -> None:
        limiter = self._limiters.get(group)
        if limiter is None:
            limiter = self._limiters[group] = _SlidingWindowLimiter(max_calls=10)
        limiter.acquire()

    def observe(self, group: str, header_value: str | None) -> None:
        parsed = parse_remaining_req(header_value)
        if parsed is not None:
            self._last_seen[group] = parsed

    def last_seen(self, group: str) -> RemainingReq | None:
        return self._last_seen.get(group)

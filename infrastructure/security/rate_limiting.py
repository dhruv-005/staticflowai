"""StaticFlowAI Rate Limiting Infrastructure"""

import time
import threading
from typing import Optional, Dict, Any, Tuple
from collections import defaultdict
from dataclasses import dataclass, field

from infrastructure.security.exceptions import RateLimitExceeded
from infrastructure.security.config import security_settings


@dataclass
class RateLimitWindow:
    """Represents a rate limit time window."""

    window_start: float
    count: int = 0
    blocked_until: Optional[float] = None


@dataclass
class RateLimitResult:
    """Result of a rate limit check."""

    allowed: bool
    limit: int
    remaining: int
    reset_time: float
    retry_after: Optional[int] = None


class TokenBucket:
    """Token bucket rate limiter for a single key."""

    def __init__(self, rate: int, per_seconds: int, burst: int = 0):
        self.rate = rate  # tokens per window
        self.per_seconds = per_seconds  # window duration in seconds
        self.burst = burst  # additional burst allowance
        self._lock = threading.Lock()
        self._buckets: Dict[str, RateLimitWindow] = {}

    def _get_or_create_bucket(self, key: str, now: float) -> RateLimitWindow:
        """Get or create a bucket for the given key."""
        if key not in self._buckets:
            self._buckets[key] = RateLimitWindow(window_start=now)
            return self._buckets[key]

        bucket = self._buckets[key]

        # Reset window if expired
        if now - bucket.window_start >= self.per_seconds:
            bucket.window_start = now
            bucket.count = 0
            bucket.blocked_until = None

        return bucket

    def check(
        self,
        key: str,
        now: Optional[float] = None,
        cost: int = 1,
    ) -> RateLimitResult:
        """Check if a request is allowed under the rate limit.

        Returns a RateLimitResult indicating whether the request is allowed.
        """
        now = now or time.time()
        max_tokens = self.rate + self.burst

        with self._lock:
            bucket = self._get_or_create_bucket(key, now)

            # Check if still blocked
            if bucket.blocked_until and now < bucket.blocked_until:
                retry_after = int(bucket.blocked_until - now) + 1
                return RateLimitResult(
                    allowed=False,
                    limit=max_tokens,
                    remaining=0,
                    reset_time=bucket.window_start + self.per_seconds,
                    retry_after=retry_after,
                )

            # Check if we have tokens remaining
            if bucket.count + cost > max_tokens:
                # Block until window resets
                bucket.blocked_until = bucket.window_start + self.per_seconds
                retry_after = int(bucket.blocked_until - now) + 1
                return RateLimitResult(
                    allowed=False,
                    limit=max_tokens,
                    remaining=0,
                    reset_time=bucket.blocked_until,
                    retry_after=retry_after,
                )

            # Allow the request
            bucket.count += cost
            remaining = max_tokens - bucket.count

            return RateLimitResult(
                allowed=True,
                limit=max_tokens,
                remaining=remaining,
                reset_time=bucket.window_start + self.per_seconds,
            )

    def reset(self, key: str) -> None:
        """Reset the rate limit bucket for a key."""
        with self._lock:
            if key in self._buckets:
                del self._buckets[key]

    def get_stats(self) -> Dict[str, Any]:
        """Get rate limiter statistics."""
        with self._lock:
            return {
                "active_buckets": len(self._buckets),
                "rate": self.rate,
                "per_seconds": self.per_seconds,
                "burst": self.burst,
            }


class RateLimiter:
    """Multi-key rate limiter with support for different limit tiers."""

    def __init__(self, default_rate: Optional[int] = None,
                 default_window: Optional[int] = None,
                 default_burst: Optional[int] = None):
        self.default_rate = default_rate or security_settings.default_rate_limit
        self.default_window = default_window or security_settings.default_rate_window
        self.default_burst = default_burst or security_settings.burst_allowance

        self._limiters: Dict[str, TokenBucket] = {}
        self._lock = threading.Lock()

    def _get_limiter(
        self,
        rate: int,
        window: int,
        burst: int,
    ) -> TokenBucket:
        """Get or create a TokenBucket for the given parameters."""
        key = f"{rate}:{window}:{burst}"
        with self._lock:
            if key not in self._limiters:
                self._limiters[key] = TokenBucket(rate, window, burst)
            return self._limiters[key]

    def check(
        self,
        key: str,
        rate: Optional[int] = None,
        window: Optional[int] = None,
        burst: Optional[int] = None,
        cost: int = 1,
    ) -> RateLimitResult:
        """Check if a request is allowed for the given key.

        Args:
            key: Rate limit key (e.g., user_id, api_key, ip_address).
            rate: Requests per window (defaults to default_rate).
            window: Window duration in seconds (defaults to default_window).
            burst: Burst allowance (defaults to default_burst).
            cost: Cost of this request in tokens.

        Returns:
            RateLimitResult indicating whether the request is allowed.
        """
        rate = rate or self.default_rate
        window = window or self.default_window
        burst = burst or self.default_burst

        limiter = self._get_limiter(rate, window, burst)
        return limiter.check(key, cost=cost)

    def is_allowed(
        self,
        key: str,
        rate: Optional[int] = None,
        window: Optional[int] = None,
        burst: Optional[int] = None,
        cost: int = 1,
    ) -> bool:
        """Check if a request is allowed without returning full result."""
        result = self.check(key, rate, window, burst, cost)
        return result.allowed

    def reset(self, key: str) -> None:
        """Reset all rate limit buckets for a key."""
        with self._lock:
            for limiter in self._limiters.values():
                limiter.reset(key)

    def get_stats(self) -> Dict[str, Any]:
        """Get rate limiter statistics."""
        with self._lock:
            return {
                "default_rate": self.default_rate,
                "default_window": self.default_window,
                "default_burst": self.default_burst,
                "limiters": {
                    key: limiter.get_stats()
                    for key, limiter in self._limiters.items()
                },
            }


# Default rate limiter instance
default_rate_limiter = RateLimiter()


def check_rate_limit(
    key: str,
    rate: Optional[int] = None,
    window: Optional[int] = None,
    burst: Optional[int] = None,
    cost: int = 1,
) -> RateLimitResult:
    """Check if a request is allowed under rate limits."""
    return default_rate_limiter.check(key, rate, window, burst, cost)


def is_rate_limited(
    key: str,
    rate: Optional[int] = None,
    window: Optional[int] = None,
    burst: Optional[int] = None,
    cost: int = 1,
) -> bool:
    """Check if a request would be rate limited."""
    return not default_rate_limiter.is_allowed(key, rate, window, burst, cost)


def reset_rate_limit(key: str) -> None:
    """Reset rate limit buckets for a key."""
    default_rate_limiter.reset(key)
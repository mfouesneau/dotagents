"""HTTP client factory and retry / rate-limit helpers."""

from __future__ import annotations

import random
from typing import Optional

import httpx

# Per-source base sleep between requests (in seconds). Used by fetch_* scripts.
BASE_SLEEP: dict[str, float] = {
    "arxiv": 3.0,
    "ads": 0.0,
    "s2": 0.1,  # with key
    "s2_no_key": 1.0,
    "crossref": 0.2,
}

# Status codes that warrant a retry (transient).
RETRYABLE_STATUSES = {429, 500, 502, 503, 504}

# Default timeouts.
TIMEOUT_METADATA = httpx.Timeout(connect=5.0, read=20.0, write=5.0, pool=5.0)
TIMEOUT_PDF = httpx.Timeout(connect=10.0, read=60.0, write=10.0, pool=10.0)

LIMITS = httpx.Limits(max_keepalive_connections=5, max_connections=10)


def make_client(source: str) -> httpx.Client:
    """Create an httpx.Client with per-source headers."""
    headers = {
        "User-Agent": "paper-retriever/0.1 (https://github.com/example/paper-retriever; mailto:ops@example.org)",
    }
    return httpx.Client(headers=headers, timeout=TIMEOUT_METADATA, limits=LIMITS, follow_redirects=True)


def should_retry(status_code: int) -> bool:
    """Whether a status code warrants a retry."""
    return status_code in RETRYABLE_STATUSES


def compute_backoff(attempt: int, base: float = 1.0, cap: float = 16.0, jitter: float = 0.2) -> float:
    """Exponential backoff with jitter.

    `attempt=0` → base seconds, `attempt=1` → 2*base, capped at `cap`,
    with ±jitter randomization.
    """
    raw = min(base * (2 ** attempt), cap)
    low = raw * (1.0 - jitter)
    high = raw * (1.0 + jitter)
    return random.uniform(low, high)

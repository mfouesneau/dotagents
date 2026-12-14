"""Tests for the retry / rate-limit helper."""
import pytest

from lib.http import compute_backoff, should_retry


def test_should_retry_500_yes():
    assert should_retry(500) is True


def test_should_retry_502_yes():
    assert should_retry(502) is True


def test_should_retry_429_yes():
    assert should_retry(429) is True


def test_should_retry_404_no():
    assert should_retry(404) is False


def test_should_retry_401_no():
    assert should_retry(401) is False


def test_should_retry_200_no():
    assert should_retry(200) is False


def test_compute_backoff_attempt_0():
    """First retry: 2^0 = 1 second (clamped by min)."""
    delay = compute_backoff(attempt=0, base=1.0, cap=16.0)
    # Allow jitter ±20%.
    assert 0.8 <= delay <= 1.2


def test_compute_backoff_attempt_2():
    """Third retry: 2^2 = 4 seconds."""
    delay = compute_backoff(attempt=2, base=1.0, cap=16.0)
    assert 3.2 <= delay <= 4.8


def test_compute_backoff_caps_at_16():
    """Attempt 10: 2^10 = 1024, but cap=16, so delay <= 16*1.2."""
    delay = compute_backoff(attempt=10, base=1.0, cap=16.0)
    assert delay <= 16 * 1.2

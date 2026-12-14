"""Pytest fixtures and vcrpy cassette scrubbing for paper-retriever tests."""
import os

import pytest
import vcr


@pytest.fixture
def vcr_cassette_dir():
    return os.path.join(os.path.dirname(__file__), "cassettes")


# Header names (compared case-insensitively) that must never be written to
# a cassette. Covers the request-side auth headers we use plus the volatile
# rate-limit response headers.
_SENSITIVE_HEADERS = frozenset({
    "authorization",
    "x-api-key",
    "x-ratelimit-limit",
    "x-ratelimit-remaining",
    "x-ratelimit-reset",
})


def _scrub_headers(headers):
    """Strip any header whose name (case-insensitive) is in _SENSITIVE_HEADERS."""
    for name in list(headers):
        if name.lower() in _SENSITIVE_HEADERS:
            headers.pop(name, None)


def _scrub_response(response):
    """Redact sensitive headers and volatile rate-limit headers from recorded responses."""
    if "headers" in response:
        _scrub_headers(response["headers"])
    return response


def _scrub_request(request):
    """Redact query-string API keys and auth headers from recorded requests."""
    if "headers" in request:
        _scrub_headers(request["headers"])
    if "uri" in request and "api_key=" in request["uri"]:
        # Replace the api_key=... value with a placeholder.
        from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
        parsed = urlparse(request["uri"])
        qs = parse_qs(parsed.query)
        if "api_key" in qs:
            qs["api_key"] = ["REDACTED"]
        request["uri"] = urlunparse(parsed._replace(query=urlencode(qs, doseq=True)))
    return request


# Default vcr config: no record mode unless explicitly overridden; allow offline playback.
my_vcr = vcr.VCR(
    cassette_library_dir="tests/cassettes",
    record_mode="none",  # tests must use pre-recorded cassettes; CI-safe
    match_on=["method", "scheme", "host", "port", "path", "query"],
    before_record_request=_scrub_request,
    before_record_response=_scrub_response,
)

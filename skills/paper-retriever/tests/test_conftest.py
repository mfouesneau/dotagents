"""Tests for cassette-scrubbing hooks in tests/conftest.py.

These hooks redact sensitive data (auth headers, query-string API keys)
from recorded vcrpy cassettes so secrets never land in version control.
"""
from tests.conftest import _scrub_request, _scrub_response


# ---------------------------------------------------------------------------
# _scrub_request: header redaction
# ---------------------------------------------------------------------------

def test_scrub_request_removes_authorization_header():
    """A request carrying an Authorization header must have it stripped."""
    request = {
        "method": "GET",
        "uri": "https://api.adsabs.harvard.edu/v1/search/query?q=foo",
        "headers": {
            "Authorization": "Bearer real-secret-token",
            "Accept": "*/*",
        },
    }
    result = _scrub_request(request)
    assert "Authorization" not in result["headers"]
    # Sanity: unrelated headers must be preserved.
    assert result["headers"].get("Accept") == "*/*"


def test_scrub_request_removes_x_api_key_header():
    """A request carrying an x-api-key header must have it stripped."""
    request = {
        "method": "GET",
        "uri": "https://api.example.org/things",
        "headers": {
            "x-api-key": "real-secret-key",
            "Host": "api.example.org",
        },
    }
    result = _scrub_request(request)
    assert "x-api-key" not in result["headers"]
    assert result["headers"].get("Host") == "api.example.org"


def test_scrub_request_removes_authorization_header_lowercase():
    """Case-insensitive: lowercase 'authorization' must also be scrubbed."""
    request = {
        "method": "GET",
        "uri": "https://api.example.org/things",
        "headers": {
            "authorization": "Bearer real-secret-token",
        },
    }
    result = _scrub_request(request)
    assert "authorization" not in result["headers"]


def test_scrub_request_removes_x_api_key_header_mixed_case():
    """Case-insensitive: 'X-Api-Key' (HTTP-normalized casing) must also be scrubbed."""
    request = {
        "method": "GET",
        "uri": "https://api.example.org/things",
        "headers": {
            "X-Api-Key": "real-secret-key",
        },
    }
    result = _scrub_request(request)
    assert "X-Api-Key" not in result["headers"]


def test_scrub_request_strips_all_sensitive_headers_when_present():
    """If both Authorization and x-api-key appear, both must go."""
    request = {
        "method": "GET",
        "uri": "https://api.example.org/things",
        "headers": {
            "Authorization": "Bearer abc",
            "x-api-key": "xyz",
            "Accept": "*/*",
        },
    }
    result = _scrub_request(request)
    assert "Authorization" not in result["headers"]
    assert "x-api-key" not in result["headers"]
    assert result["headers"] == {"Accept": "*/*"}


def test_scrub_request_preserves_unrelated_headers():
    """Non-sensitive headers must be left untouched."""
    request = {
        "method": "GET",
        "uri": "https://api.example.org/things",
        "headers": {
            "Accept": "*/*",
            "User-Agent": "paper-retriever/0.1",
            "Content-Type": "application/json",
        },
    }
    result = _scrub_request(request)
    assert result["headers"] == {
        "Accept": "*/*",
        "User-Agent": "paper-retriever/0.1",
        "Content-Type": "application/json",
    }


def test_scrub_request_handles_missing_headers_key():
    """A request without a 'headers' key must not raise."""
    request = {"method": "GET", "uri": "https://api.example.org/things"}
    # Must not raise.
    result = _scrub_request(request)
    assert result is request


def test_scrub_request_still_redacts_api_key_query_string():
    """Regression: query-string api_key redaction must keep working."""
    request = {
        "method": "GET",
        "uri": "https://api.example.org/things?api_key=secret123&other=ok",
        "headers": {},
    }
    result = _scrub_request(request)
    assert "api_key=secret123" not in result["uri"]
    assert "api_key=REDACTED" in result["uri"]
    assert "other=ok" in result["uri"]


# ---------------------------------------------------------------------------
# _scrub_response: regression coverage so we don't break the existing scrubber
# ---------------------------------------------------------------------------

def test_scrub_response_strips_authorization_and_ratelimit_headers():
    response = {
        "status": {"code": 200, "message": "OK"},
        "headers": {
            "Authorization": "Bearer nope",
            "x-api-key": "nope",
            "X-RateLimit-Limit": "1000",
            "X-RateLimit-Remaining": "999",
            "X-RateLimit-Reset": "60",
            "Content-Type": "application/json",
        },
        "body": {"string": "{}"},
    }
    result = _scrub_response(response)
    for h in (
        "Authorization",
        "x-api-key",
        "X-RateLimit-Limit",
        "X-RateLimit-Remaining",
        "X-RateLimit-Reset",
    ):
        assert h not in result["headers"]
    assert result["headers"]["Content-Type"] == "application/json"


def test_scrub_response_handles_missing_headers_key():
    response = {"status": {"code": 200, "message": "OK"}, "body": {"string": "{}"}}
    # Must not raise.
    result = _scrub_response(response)
    assert result is response

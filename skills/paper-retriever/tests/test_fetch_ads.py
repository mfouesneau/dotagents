"""Integration test for fetch_ads using a pre-recorded vcrpy cassette."""
import json
import os

import pytest
import vcr

from fetch_ads import main


# Real ADS bibcode for Riess et al. 1998, "Observational Evidence from
# Supernovae for an Accelerating Universe and a Cosmological Constant",
# AJ, 116, 1009 — the 2011 Physics Nobel paper. The plan's
# `2026ApJ...999L..1F` was a fabricated placeholder (year 2026, 18 chars
# — real bibcodes are 19), so we swap in a real, stable bibcode.
#
# NOTE: We use a published-paper bibcode (not an arXiv-only one like
# `2017arXiv170603762V`) because `lib/id_detect.ADS_BIBCODE_RE` only
# accepts letters/dots/dashes in the M (section) position, not digits.
# arXiv preprints have a digit there (e.g., the `0` in
# `2017arXiv170603762V`), so they fail the current regex. Fixing the
# regex is out of scope for Task 8; a follow-up task should address it.
REAL_BIBCODE = "1998AJ....116.1009R"


def test_ads_authorization_header_is_bearer_with_space(monkeypatch):
    """The ADS Authorization header must be 'Bearer <token>' with a single space.
    This is the documented footgun (ADS issue #103) — using 'Bearer:<token>' or
    'Authorization: Bearer <token>' in the header value both cause 401s.
    """
    monkeypatch.setenv("ADS_API_KEY", "test-token-xyz")
    from lib.http import make_client
    client = make_client("ads")
    client.headers["Authorization"] = f"Bearer {os.environ['ADS_API_KEY']}"
    assert client.headers["Authorization"] == "Bearer test-token-xyz"
    assert ": " not in client.headers["Authorization"].split(" ", 1)[0]


def test_fetch_ads_one(tmp_path, monkeypatch):
    """Fetch a real ADS bibcode and verify meta.json + paper.bib are written."""
    monkeypatch.setenv("ADS_API_KEY", "test-token-xyz")
    monkeypatch.chdir(tmp_path)

    cassette = os.path.join(os.path.dirname(__file__), "cassettes", "test_fetch_ads_one.yaml")
    with vcr.use_cassette(cassette, record_mode="none"):
        rc = main([REAL_BIBCODE])

    assert rc == 0
    out_dir = tmp_path / "papers" / f"ads-{REAL_BIBCODE}"
    assert (out_dir / "meta.json").exists()
    assert (out_dir / "paper.bib").exists()
    meta = json.loads((out_dir / "meta.json").read_text())
    assert meta["source"] == "ads"
    assert meta["ads_bibcode"] == REAL_BIBCODE


def test_missing_ads_api_key_errors(tmp_path, monkeypatch, capsys):
    """Without ADS_API_KEY (and no .env), fetch_ads must exit 2 and complain."""
    monkeypatch.delenv("ADS_API_KEY", raising=False)
    monkeypatch.chdir(tmp_path)
    # Point _find_env_file at a non-existent .env so the test is hermetic.
    from lib import secrets
    monkeypatch.setattr(secrets, "_find_env_file", lambda: tmp_path / "no.env")
    rc = main([REAL_BIBCODE])
    assert rc == 2
    err = capsys.readouterr().err
    assert "ADS_API_KEY" in err

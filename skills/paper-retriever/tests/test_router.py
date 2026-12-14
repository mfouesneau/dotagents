"""End-to-end tests for the paper router (CLI dispatcher).

The router is `paper` — a thin dispatcher that maps an ID to a fetcher
(`fetch_arxiv`, `fetch_ads`, `fetch_semantic_scholar`) and returns the
fetcher's exit code. These tests verify the dispatch decisions, the DOI
fallback chain (S2 → Crossref → ADS), and the FALLBACK_REQUESTED websearch
fallback signal.

Cassettes:
- arXiv cassette matches ID `1706.03762` only (per conftest match_on=query).
"""
import os
import sys
from unittest import mock

import pytest
import vcr

from paper import main as router_main


# All router tests run from an empty tmp_path so the fetcher's "already
# fetched; skipping" check (which returns 0) can't trip us up.
@pytest.fixture(autouse=True)
def _isolated_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


# --- 1. bare arXiv ID routes to fetch_arxiv ---


def test_router_falls_back_to_arxiv_for_bare_id(tmp_path):
    """A bare arXiv-style ID like '1706.03762' should be routed to fetch_arxiv."""
    cassette = os.path.join(os.path.dirname(__file__), "cassettes", "test_fetch_arxiv_one.yaml")
    with vcr.use_cassette(cassette, record_mode="none"):
        rc = router_main(["fetch", "1706.03762"])
    assert rc == 0
    # Fetcher writes to ./papers/arxiv-1706.03762/ (cwd was chdir'd to tmp_path).
    out_dir = tmp_path / "papers" / "arxiv-1706.03762"
    assert (out_dir / "meta.json").exists()
    assert (out_dir / "paper.bib").exists()


# --- 2. explicit arxiv: prefix routes to fetch_arxiv ---


def test_router_recognizes_explicit_prefix(tmp_path):
    """An explicit `arxiv:` prefix should still be routed to fetch_arxiv."""
    cassette = os.path.join(os.path.dirname(__file__), "cassettes", "test_fetch_arxiv_one.yaml")
    with vcr.use_cassette(cassette, record_mode="none"):
        rc = router_main(["fetch", "arxiv:1706.03762"])
    assert rc == 0
    out_dir = tmp_path / "papers" / "arxiv-1706.03762"
    assert (out_dir / "meta.json").exists()


# --- 3. unrecognized id returns rc=7 ---


def test_router_unrecognized_id(capsys):
    """An id that matches no source pattern should be rejected with rc=7."""
    rc = router_main(["fetch", "not-a-real-id"])
    assert rc == 7
    err = capsys.readouterr().err
    assert "unrecognized" in err


# --- 4. DOI fallback chain: Crossref resolves after S2 fails ---


def test_router_doi_uses_crossref_as_fallback(monkeypatch, tmp_path):
    """When S2 returns 404/3 and Crossref returns a record, the router should
    write a per-paper directory from the Crossref meta. The Crossref branch
    is in-process (httpx), so we patch `paper._crossref_lookup` directly to
    keep the test deterministic — no real network calls."""
    # A realistic Crossref meta dict. The router treats source=="crossref"
    # by writing a paper dir named "crossref-<doi>" and emitting rc=0.
    crossref_meta = {
        "source": "crossref",
        "source_id": "doi:10.1234/test-paper",
        "canonical_id": "10.1234/test-paper",
        "title": "A Test Paper From Crossref",
        "authors": [{"family": "Doe", "given": "Jane"}],
        "year": 2024,
        "venue": "Journal of Tests",
        "doi": "10.1234/test-paper",
        "abstract": "Test abstract.",
        "fetched_at": "2024-05-01T00:00:00Z",
        "fetched_via": ["crossref:/works/10.1234/test-paper"],
    }

    # S2 returns 3 (not found); Crossref returns the meta above. ADS is not
    # reached because Crossref short-circuits the chain.
    with mock.patch("paper.fetch_semantic_scholar.main", return_value=3) as s2_mock, \
         mock.patch("paper._crossref_lookup", return_value=crossref_meta) as crossref_mock:
        rc = router_main(["fetch", "10.1234/test-paper"])

    assert s2_mock.called, "S2 should have been tried first"
    assert crossref_mock.called, "Crossref should have been tried after S2"
    assert rc == 0, f"expected rc=0 from a successful Crossref fallback, got {rc}"

    # The router writes to ./papers/<source>-<sanitized-id>/. For Crossref
    # the source prefix is "crossref-" and the DOI slash is replaced with "-".
    out_dir = tmp_path / "papers" / "crossref-10.1234-test-paper"
    assert (out_dir / "meta.json").exists(), "Crossref meta.json not written"
    assert (out_dir / "paper.bib").exists(), "Crossref paper.bib not written"

    import json
    meta_written = json.loads((out_dir / "meta.json").read_text())
    assert meta_written["source"] == "crossref"
    assert meta_written["doi"] == "10.1234/test-paper"
    assert meta_written["title"] == "A Test Paper From Crossref"


# --- 5. DOI fallback chain: all sources fail → FALLBACK_REQUESTED signal ---


def test_router_emits_fallback_signal_when_all_sources_fail(monkeypatch, capsys):
    """When S2, Crossref, and ADS all fail, the router must emit the
    FALLBACK_REQUESTED protocol on stderr and exit with code 8 (not 3).
    The 3-line stderr format is a contract with the LLM orchestrator — see
    SKILL.md "Fallback to websearch"."""
    monkeypatch.setenv("ADS_API_KEY", "fake-ads-key-for-test")  # so ADS branch is attempted

    with mock.patch("paper.fetch_semantic_scholar.main", return_value=3), \
         mock.patch("paper._crossref_lookup", return_value=None), \
         mock.patch("paper.fetch_ads.main", return_value=3):
        rc = router_main(["fetch", "10.9999/nonexistent-test-doi"])

    assert rc == 8, f"expected rc=8 (FALLBACK_REQUESTED), got {rc}"

    err = capsys.readouterr().err
    # Exact 3-line protocol (this is the LLM contract):
    #   FALLBACK_REQUESTED
    #   query_hint: <doi>
    #   reason: structured sources (arXiv, ADS, S2, Crossref) returned no record
    assert "FALLBACK_REQUESTED" in err
    assert "query_hint: 10.9999/nonexistent-test-doi" in err
    assert "reason: structured sources (arXiv, ADS, S2, Crossref) returned no record" in err


# --- 6. DOI fallback exercises the error path (mocked, historical test) ---


def test_router_doi_falls_through_to_arxiv(monkeypatch, capsys):
    """A bare DOI triggers the S2 → Crossref → ADS fallback chain. If all
    three resolvers fail, the router must emit the FALLBACK_REQUESTED signal
    on stderr and exit with code 8 (so the LLM can fall back to websearch).

    We mock the resolvers so the test is deterministic and CI-safe — no real
    network calls."""
    monkeypatch.setenv("ADS_API_KEY", "fake-ads-key-for-test")

    with mock.patch("paper.fetch_semantic_scholar.main", return_value=3) as s2_mock, \
         mock.patch("paper._crossref_lookup", return_value=None) as crossref_mock, \
         mock.patch("paper.fetch_ads.main", return_value=3) as ads_mock:
        rc = router_main(["fetch", "10.9999/nonexistent-test-doi"])

    # All three resolvers should have been called.
    assert s2_mock.called, "fetch_semantic_scholar.main should have been called"
    assert crossref_mock.called, "_crossref_lookup should have been called"
    assert ads_mock.called, "fetch_ads.main should have been called"

    # All resolvers failed → router emits FALLBACK_REQUESTED and exits 8.
    assert rc == 8, f"expected rc=8 (FALLBACK_REQUESTED), got {rc}"

    err = capsys.readouterr().err
    assert "FALLBACK_REQUESTED" in err

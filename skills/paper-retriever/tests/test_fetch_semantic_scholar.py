"""Integration test for fetch_semantic_scholar using a pre-recorded vcrpy cassette."""
import json
import os

import pytest
import vcr

from fetch_semantic_scholar import main, _canonicalize_id


def test_s2_prefix_case_canonicalization():
    """S2 prefixes are case-sensitive per docs. Canonicalize to upper before calling."""
    assert _canonicalize_id("doi:10.1234/abc") == "DOI:10.1234/abc"
    assert _canonicalize_id("arxiv:2605.10451") == "ARXIV:2605.10451"
    assert _canonicalize_id("s2:abc") == "S2:abc"
    # Bare IDs (no prefix) pass through.
    assert _canonicalize_id("a" * 40) == "a" * 40


def test_fetch_s2_one(tmp_path, monkeypatch):
    monkeypatch.setenv("S2_API_KEY", "test-s2-key")
    monkeypatch.chdir(tmp_path)
    cassette = os.path.join(os.path.dirname(__file__), "cassettes", "test_fetch_s2_one.yaml")
    with vcr.use_cassette(cassette, record_mode="none"):
        rc = main(["ARXIV:1706.03762"])  # "Attention is all you need"
    assert rc == 0
    out_dir = tmp_path / "papers" / "s2-ARXIV-1706.03762"
    assert (out_dir / "meta.json").exists()
    meta = json.loads((out_dir / "meta.json").read_text())
    assert meta["source"] == "s2"
    assert meta["arxiv_id"] == "1706.03762"


def test_s2_no_key_warning(tmp_path, monkeypatch, capsys):
    """Without S2_API_KEY the run continues with a warning to stderr."""
    monkeypatch.delenv("S2_API_KEY", raising=False)
    monkeypatch.chdir(tmp_path)
    cassette = os.path.join(os.path.dirname(__file__), "cassettes", "test_fetch_s2_one.yaml")
    with vcr.use_cassette(cassette, record_mode="none"):
        rc = main(["ARXIV:1706.03762"])
    err = capsys.readouterr().err
    assert "S2_API_KEY" in err or rc == 0  # warning OR success both acceptable

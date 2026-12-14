"""Integration test for fetch_arxiv using a pre-recorded vcrpy cassette."""
import json
import os
from pathlib import Path

import pytest
import vcr

from fetch_arxiv import main


def test_fetch_arxiv_one(tmp_path, monkeypatch):
    """Fetch a known arXiv ID and verify meta.json + paper.bib are written."""
    monkeypatch.chdir(tmp_path)

    # The cassette was recorded against export.arxiv.org for ID 1706.03762
    # (Vaswani et al., "Attention Is All You Need"). It contains a representative
    # Atom XML response.
    cassette = os.path.join(os.path.dirname(__file__), "cassettes", "test_fetch_arxiv_one.yaml")
    with vcr.use_cassette(cassette, record_mode="none"):
        rc = main(["1706.03762"])

    assert rc == 0
    out_dir = tmp_path / "papers" / "arxiv-1706.03762"
    assert (out_dir / "meta.json").exists()
    assert (out_dir / "paper.bib").exists()

    meta = json.loads((out_dir / "meta.json").read_text())
    assert meta["source"] == "arxiv"
    assert meta["arxiv_id"] == "1706.03762"
    assert meta["title"]  # non-empty

    bib = (out_dir / "paper.bib").read_text()
    assert bib.startswith("@article{")
    assert "eprint = {1706.03762}" in bib

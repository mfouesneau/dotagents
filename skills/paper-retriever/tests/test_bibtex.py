"""Tests for BibTeX writer, citation key generation, and escaping."""
import unicodedata

import pytest

from lib.bibtex import (
    citation_key,
    escape_latex,
    strip_diacritics,
    to_bibtex,
)


# --- escape_latex ---


def test_escape_ampersand():
    assert escape_latex("AT&T") == r"AT\&T"


def test_escape_percent():
    assert escape_latex("100%") == r"100\%"


def test_escape_dollar():
    assert escape_latex("price $5") == r"price \$5"


def test_escape_hash():
    assert escape_latex("C# language") == r"C\# language"


def test_escape_underscore():
    assert escape_latex("foo_bar") == r"foo\_bar"


def test_escape_braces_and_backslash():
    assert escape_latex("{test}") == r"\{test\}"
    assert escape_latex("a\\b") == r"a\textbackslash{}b"


def test_escape_tilde_and_caret():
    assert escape_latex("a~b") == r"a\textasciitilde{}b"
    assert escape_latex("a^b") == r"a\textasciicircum{}b"


# --- strip_diacritics ---


def test_strip_diacritics_muller():
    assert strip_diacritics("Müller") == "Muller"


def test_strip_diacritics_accent():
    # The accented 'e' should become 'e'.
    assert strip_diacritics("café") == "cafe"


# --- citation_key ---


def test_citation_key_basic():
    meta = {
        "authors": [{"family": "Muller", "given": "F."}],
        "year": 2026,
        "title": "Stellar Initial Mass Function in M31",
    }
    key = citation_key(meta)
    assert key == "Muller2026Stellar"


def test_citation_key_strips_diacritics():
    meta = {
        "authors": [{"family": "Müller", "given": "F."}],
        "year": 2026,
        "title": "Stellar populations",
    }
    assert citation_key(meta) == "Muller2026Stellar"


def test_citation_key_collision_suffix():
    """When the same first author + year + title word appears, append a letter."""
    existing = {"Muller2026Stellar"}
    meta = {
        "authors": [{"family": "Muller", "given": "F."}],
        "year": 2026,
        "title": "Stellar IMF",
    }
    # Pass the existing set so the function can dedupe.
    assert citation_key(meta, existing=existing) == "Muller2026Stellar_a"


# --- to_bibtex ---


def test_to_bibtex_arxiv_uses_article_entry_type():
    meta = {
        "source": "arxiv",
        "source_id": "arxiv:2605.10451",
        "canonical_id": "2605.10451",
        "title": "Stellar IMF in M31",
        "authors": [{"family": "Muller", "given": "F. M."}],
        "year": 2026,
        "arxiv_id": "2605.10451",
        "doi": None,
        "venue": None,
        "ads_bibcode": None,
    }
    bib = to_bibtex(meta)
    assert bib.startswith("@article{")
    assert "eprint = {2605.10451}" in bib
    assert "archiveprefix = {arXiv}" in bib
    assert "author = {Muller, F. M.}" in bib


def test_to_bibtex_ads_includes_adsurl():
    meta = {
        "source": "ads",
        "source_id": "ads:2026ApJ...999L..1F",
        "canonical_id": "2026ApJ...999L..1F",
        "title": "A Test Paper",
        "authors": [{"family": "Smith", "given": "J."}],
        "year": 2026,
        "ads_bibcode": "2026ApJ...999L..1F",
        "doi": "10.1234/abc",
        "arxiv_id": None,
    }
    bib = to_bibtex(meta)
    assert bib.startswith("@article{")
    assert "adsurl = {https://ui.adsabs.harvard.edu/abs/2026ApJ...999L..1F}" in bib
    assert "doi = {10.1234/abc}" in bib
    assert "https://doi.org/" not in bib  # bare DOI


def test_to_bibtex_escapes_ampersand_in_title():
    meta = {
        "source": "arxiv",
        "source_id": "arxiv:9999.9999",
        "canonical_id": "9999.9999",
        "title": "AT&T and Bell Labs",
        "authors": [{"family": "Doe", "given": "J."}],
        "year": 2025,
        "arxiv_id": "9999.9999",
    }
    bib = to_bibtex(meta)
    assert r"AT\&T" in bib


def test_to_bibtex_s2_includes_eprint_from_arxiv_external_id():
    meta = {
        "source": "s2",
        "source_id": "s2:" + "a" * 40,
        "canonical_id": "a" * 40,
        "title": "Transformer Attention",
        "authors": [{"family": "Vaswani", "given": "A."}],
        "year": 2017,
        "arxiv_id": "1706.03762",
        "doi": None,
    }
    bib = to_bibtex(meta)
    assert "eprint = {1706.03762}" in bib


def test_to_bibtex_missing_fields_omitted():
    """Fields that are None should be omitted from the entry."""
    meta = {
        "source": "arxiv",
        "source_id": "arxiv:9999.9999",
        "canonical_id": "9999.9999",
        "title": "Bare Paper",
        "authors": [{"family": "Doe", "given": "J."}],
        "year": 2025,
        "arxiv_id": "9999.9999",
        "doi": None,
        "venue": None,
        "ads_bibcode": None,
    }
    bib = to_bibtex(meta)
    assert "venue" not in bib
    assert "doi" not in bib
    assert "adsurl" not in bib

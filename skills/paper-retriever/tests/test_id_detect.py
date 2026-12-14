"""Tests for ID detection and directory name sanitization."""
import pytest

from lib.id_detect import (
    ADS_BIBCODE_RE,
    ARXIV_RE,
    DOI_RE,
    S2_PAPERID_RE,
    detect_source,
    sanitize_dirname,
)


# --- detect_source ---


def test_explicit_arxiv_prefix():
    assert detect_source("arxiv:2605.10451") == ("arxiv", "2605.10451")


def test_explicit_arxiv_prefix_with_version():
    assert detect_source("arxiv:2605.10451v2") == ("arxiv", "2605.10451v2")


def test_explicit_ads_prefix():
    assert detect_source("ads:2026ApJ...999L..1F") == ("ads", "2026ApJ...999L..1F")


def test_explicit_doi_prefix():
    assert detect_source("doi:10.1234/abc") == ("doi", "10.1234/abc")


def test_explicit_s2_prefix():
    sha = "a" * 40
    assert detect_source(f"s2:{sha}") == ("s2", sha)


def test_bare_arxiv_new_format():
    assert detect_source("2605.10451") == ("arxiv", "2605.10451")


def test_bare_arxiv_old_format():
    assert detect_source("cond-mat/0207270") == ("arxiv", "cond-mat/0207270")


def test_bare_arxiv_with_version():
    assert detect_source("2605.10451v2") == ("arxiv", "2605.10451v2")


def test_bare_ads_bibcode():
    # Real ADS bibcodes are exactly 19 chars: YYYY(4) + JJJJJ(5) + VVVV(4) + M(1) + PPPP(4) + A(1).
    # The "S" at the end is the first-author initial.
    bibcode = "2026ApJ...999L..1FS"
    assert detect_source(bibcode) == ("ads", bibcode)


def test_bare_ads_bibcode_arxiv_only_with_digit_in_m():
    """arXiv-only bibcodes (e.g. 2017arXiv170603762V — Attention Is All You Need)
    have a digit in the M position. The regex must accept digits there.
    Breakdown:
      2017 (year) + arXiv (journal, 5 chars) + 1706 (volume) + 0 (M, digit)
      + 3762 (page) + V (first-author initial) = 19 chars.
    """
    bibcode = "2017arXiv170603762V"
    assert len(bibcode) == 19
    assert detect_source(bibcode) == ("ads", bibcode)


def test_bare_ads_bibcode_lowercase_arxiv_prefix_in_m():
    """Another real arXiv-only bibcode shape with a digit in M (e.g. M='2').
    Same structural rules as the published form, just an arXiv journal tag.
    """
    bibcode = "2020arXiv200912345A"
    assert len(bibcode) == 19
    assert detect_source(bibcode) == ("ads", bibcode)


def test_bare_doi():
    assert detect_source("10.1234/abc") == ("doi", "10.1234/abc")


def test_bare_s2_paperid():
    # SHA-style 40-char hex (e.g., 0x... 40 hex chars).
    # 16 + 16 + 8 = 40
    sha = "abcdef0123456789" * 2 + "abcdef01"  # 40 hex
    assert detect_source(sha) == ("s2", sha)


def test_unrecognized_raises():
    with pytest.raises(ValueError, match="unrecognized id"):
        detect_source("not-a-real-id")


def test_explicit_prefix_wins_over_regex():
    """A real-looking arXiv ID with a `s2:` prefix should be s2."""
    sha = "a" * 40
    # The prefix wins; we never even check the regex.
    assert detect_source(f"s2:2605.10451") == ("s2", "2605.10451")


# --- sanitize_dirname ---


def test_sanitize_arxiv_new():
    assert sanitize_dirname("arxiv", "2605.10451") == "arxiv-2605.10451"


def test_sanitize_arxiv_with_version():
    assert sanitize_dirname("arxiv", "2605.10451v2") == "arxiv-2605.10451v2"


def test_sanitize_arxiv_old_format_replaces_slash():
    assert sanitize_dirname("arxiv", "cond-mat/0207270") == "arxiv-cond-mat-0207270"


def test_sanitize_ads_preserves_dots():
    assert sanitize_dirname("ads", "2026ApJ...999L..1F") == "ads-2026ApJ...999L..1F"


def test_sanitize_doi_replaces_slash():
    assert sanitize_dirname("doi", "10.1234/abc") == "doi-10.1234-abc"


def test_sanitize_doi_caps_length():
    long = "10.1234/" + ("a" * 200)
    out = sanitize_dirname("doi", long)
    assert len(out) <= 80


# --- regex sanity ---


def test_arxiv_regex_rejects_garbage():
    assert ARXIV_RE.search("hello world") is None
    assert ARXIV_RE.match("2605.10451.5") is None  # extra dot


def test_doi_regex_requires_10_prefix():
    assert DOI_RE.match("10.1234/abc") is not None
    assert DOI_RE.match("20.1234/abc") is None


def test_ads_bibcode_is_19_chars():
    """The bibcode regex should match a real 19-char bibcode and reject shorter ones."""
    assert ADS_BIBCODE_RE.match("2026ApJ...999L..1FS") is not None
    assert ADS_BIBCODE_RE.match("2026ApJ...999") is None  # too short


def test_ads_bibcode_allows_digit_in_m_position():
    """The M position (1 char between volume and page) must allow digits.
    arXiv-only bibcodes use a digit in M (e.g. 2017arXiv170603762V has M='0').
    """
    # arXiv-only form: M is a digit ('0').
    assert ADS_BIBCODE_RE.match("2017arXiv170603762V") is not None
    # Sanity: M='9' digit.
    assert ADS_BIBCODE_RE.match("2019arXiv190909999Z") is not None
    # Sanity: the non-digit M form (period) still works.
    assert ADS_BIBCODE_RE.match("1998AJ....116.1009R") is not None


def test_s2_paperid_is_40_hex():
    assert S2_PAPERID_RE.match("a" * 40) is not None
    assert S2_PAPERID_RE.match("a" * 39) is None
    assert S2_PAPERID_RE.match("Z" * 40) is None  # non-hex

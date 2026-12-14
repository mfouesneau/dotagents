"""ID detection and directory name sanitization.

Detects whether a string is an arXiv ID, ADS bibcode, DOI, or S2 paperId,
and converts it into a filesystem-safe directory name component.
"""

from __future__ import annotations

import re

# arXiv — new (YYMM.NNNNN) and old (archive/YYMMNNN); optional version.
ARXIV_RE = re.compile(
    r"^("
    r"\d{4}\.\d{4,5}"
    r"|[a-z][a-z\-]{1,20}/\d{7}"
    r")(v\d{1,2})?$"
)

# DOI — strict prefix, permissive suffix.
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$", re.IGNORECASE)

# ADS bibcode — exactly 19 chars: YYYY JJJJJ VVVV M PPPP A
ADS_BIBCODE_RE = re.compile(
    r"^"
    r"\d{4}"
    r"[A-Za-z\.\&]{5}"
    r"[A-Za-z0-9\.\-]{4}"
    r"[A-Za-z0-9\.\-]"
    r"[A-Za-z0-9\.\-]{4}"
    r"[A-Za-z]"
    r"$"
)

# Semantic Scholar bare paperId — 40 hex.
S2_PAPERID_RE = re.compile(r"^[a-f0-9]{40}$")

_PREFIX_MAP = {
    "arxiv:": "arxiv",
    "ads:": "ads",
    "doi:": "doi",
    "s2:": "s2",
}


def detect_source(raw: str) -> tuple[str, str]:
    """Return (source, id_without_prefix).

    Raises ValueError if the id is unrecognized.
    """
    if not raw:
        raise ValueError("unrecognized id: empty string")

    # 1. Explicit prefix wins.
    for prefix, source in _PREFIX_MAP.items():
        if raw.lower().startswith(prefix):
            return source, raw[len(prefix):]

    # 2. arXiv regex.
    if ARXIV_RE.match(raw):
        return "arxiv", raw

    # 3. ADS bibcode (year-leading, 19 chars).
    if ADS_BIBCODE_RE.match(raw):
        return "ads", raw

    # 4. DOI.
    if DOI_RE.match(raw):
        return "doi", raw

    # 5. S2 paperId.
    if S2_PAPERID_RE.match(raw):
        return "s2", raw

    raise ValueError(
        f"unrecognized id {raw!r}. "
        f"Supported prefixes: arxiv:, ads:, doi:, s2:."
    )


def sanitize_dirname(source: str, raw_id: str) -> str:
    """Convert a raw id into a directory name component: <source>-<cleaned>.

    Rules:
    - `/` → `-`
    - `:` → `-`
    - Collapse runs of `-`
    - Cap at 80 chars
    """
    cleaned = raw_id.replace("/", "-").replace(":", "-")
    cleaned = re.sub(r"-+", "-", cleaned).strip("-")
    name = f"{source}-{cleaned}"
    if len(name) > 80:
        name = name[:80].rstrip("-")
    return name

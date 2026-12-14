"""BibTeX writer for unified meta.json."""

from __future__ import annotations

import re
import unicodedata
from typing import Optional


_LATEX_ESCAPES = {
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "\\": r"\textbackslash{}",
    "{": r"\{",
    "}": r"\}",
}


def escape_latex(s: str) -> str:
    """Escape LaTeX special characters in a BibTeX value."""
    if s is None:
        return ""
    out = []
    for ch in s:
        if ch in _LATEX_ESCAPES:
            out.append(_LATEX_ESCAPES[ch])
        else:
            out.append(ch)
    return "".join(out)


def strip_diacritics(s: str) -> str:
    """Remove combining diacritics for ASCII-safe citation keys."""
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _first_title_word(title: str) -> str:
    """Return the first significant word of a title, capitalized."""
    if not title:
        return "Untitled"
    # Split on whitespace and common punctuation, take first non-trivial word.
    words = re.split(r"[\s,;:.!?()\[\]]+", title)
    for w in words:
        cleaned = strip_diacritics(w).strip()
        if cleaned and len(cleaned) > 1:
            return cleaned.capitalize()
    return "Untitled"


def citation_key(meta: dict, existing: Optional[set] = None) -> str:
    """Generate a citation key: <Lastname><Year><FirstTitleWord>.

    Append `_a`, `_b`, ... for collisions. Pass `existing` (a set of used keys)
    when generating keys for many papers in the same session.
    """
    authors = meta.get("authors") or []
    first_author = strip_diacritics(authors[0]["family"]) if authors else "Anon"
    year = meta.get("year") or "ND"
    first_word = _first_title_word(meta.get("title", ""))
    base = f"{first_author}{year}{first_word}"
    if not existing:
        return base
    if base not in existing:
        return base
    # Collision: try _a, _b, ...
    for i in range(26):
        candidate = f"{base}_{chr(ord('a') + i)}"
        if candidate not in existing:
            return candidate
    # Fall back to numeric suffix.
    n = 2
    while f"{base}_{n}" in existing:
        n += 1
    return f"{base}_{n}"


def _format_authors(authors: list[dict]) -> str:
    """Format a list of {family, given} as 'Lastname, F. M.' separated by ' and '."""
    parts = []
    for a in authors:
        family = strip_diacritics(a.get("family", "")).strip()
        given = a.get("given", "").strip()
        if given:
            # Initials: take first letter of each given name, separated by '. '.
            initials = ". ".join(g[0] for g in given.split() if g) + "."
            parts.append(f"{family}, {initials}")
        else:
            parts.append(family)
    return " and ".join(parts)


def to_bibtex(meta: dict) -> str:
    """Render a unified meta.json into a BibTeX entry string."""
    source = meta.get("source", "arxiv")

    if source == "arxiv":
        entry_type = "article"
        fields: list[tuple[str, str]] = []
        fields.append(("title", escape_latex(meta.get("title", ""))))
        fields.append(("author", _format_authors(meta.get("authors") or [])))
        if meta.get("year"):
            fields.append(("year", str(meta["year"])))
        arxiv_id = meta.get("arxiv_id")
        if arxiv_id:
            fields.append(("eprint", arxiv_id))
            fields.append(("archiveprefix", "arXiv"))
        if meta.get("doi"):
            fields.append(("doi", meta["doi"]))
        if meta.get("venue"):
            fields.append(("journal", meta["venue"]))

    elif source == "ads":
        bibcode = meta.get("ads_bibcode")
        entry_type = "article"
        fields = []
        fields.append(("title", escape_latex(meta.get("title", ""))))
        fields.append(("author", _format_authors(meta.get("authors") or [])))
        if meta.get("year"):
            fields.append(("year", str(meta["year"])))
        if meta.get("venue"):
            fields.append(("journal", meta["venue"]))
        if meta.get("doi"):
            fields.append(("doi", meta["doi"]))
        if meta.get("arxiv_id"):
            fields.append(("eprint", meta["arxiv_id"]))
            fields.append(("archiveprefix", "arXiv"))
        if bibcode:
            fields.append(("adsurl", f"https://ui.adsabs.harvard.edu/abs/{bibcode}"))
            fields.append(("adsnote", "Provided by the SAO/NASA Astrophysics Data System"))

    elif source == "s2":
        entry_type = "article"
        fields = []
        fields.append(("title", escape_latex(meta.get("title", ""))))
        fields.append(("author", _format_authors(meta.get("authors") or [])))
        if meta.get("year"):
            fields.append(("year", str(meta["year"])))
        if meta.get("venue"):
            fields.append(("journal", meta["venue"]))
        if meta.get("doi"):
            fields.append(("doi", meta["doi"]))
        if meta.get("arxiv_id"):
            fields.append(("eprint", meta["arxiv_id"]))
            fields.append(("archiveprefix", "arXiv"))

    else:  # doi / crossref fallback
        entry_type = "article"
        fields = []
        fields.append(("title", escape_latex(meta.get("title", ""))))
        fields.append(("author", _format_authors(meta.get("authors") or [])))
        if meta.get("year"):
            fields.append(("year", str(meta["year"])))
        if meta.get("venue"):
            fields.append(("journal", meta["venue"]))
        if meta.get("doi"):
            fields.append(("doi", meta["doi"]))
            fields.append(("url", f"https://doi.org/{meta['doi']}"))

    key = citation_key(meta)
    body = ",\n  ".join(f"{k} = {{{v}}}" for k, v in fields)
    return f"@{entry_type}{{{key},\n  {body}\n}}\n"

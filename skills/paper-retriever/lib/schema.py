"""Unified metadata schema (constants only — no logic)."""

KEYS: tuple[str, ...] = (
    "source",
    "source_id",
    "canonical_id",
    "title",
    "authors",
    "year",
    "venue",
    "volume",
    "issue",
    "pages",
    "doi",
    "arxiv_id",
    "ads_bibcode",
    "s2_paperId",
    "openreview_id",
    "abstract",
    "pdf_url",
    "urls",
    "fetched_at",
    "fetched_via",
)

SOURCES: tuple[str, ...] = ("arxiv", "ads", "s2")
SOURCE_PREFIXES: dict[str, str] = {
    "arxiv": "arxiv:",
    "ads": "ads:",
    "s2": "s2:",
}

#!/usr/bin/env python3
"""paper-retriever router: dispatch fetch / search / batch to the right source.

This is a thin dispatcher — all real fetching lives in fetch_arxiv / fetch_ads /
fetch_semantic_scholar. The router's job is to:
  1. Detect the source from a raw id (lib.id_detect).
  2. For DOIs, run the S2 → Crossref → ADS fallback chain to find a working
     source. Crossref is queried in-process via httpx (no separate fetcher
     module). If all three return nothing, the router emits a
     `FALLBACK_REQUESTED` signal on stderr and exits 8 so the LLM can fall
     back to a websearch (see SKILL.md "Fallback to websearch").
  3. Delegate to the appropriate fetcher and return its exit code.

CLI surface (see SPEC §7):
  paper fetch <id> [--pdf] [--out-dir DIR] [--force]
  paper search <source> <query> [--max N]
  paper batch <file> [--pdf] [--out-dir DIR] [--force]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import httpx

# Ensure the script's directory is on sys.path so `lib` and the fetch_* modules
# resolve when this file is executed directly (chmod +x ./paper ...).
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import fetch_arxiv  # noqa: E402
import fetch_ads  # noqa: E402
import fetch_semantic_scholar  # noqa: E402

from lib.id_detect import detect_source, sanitize_dirname  # noqa: E402
from lib.secrets import get_optional  # noqa: E402


_SOURCES = {
    "arxiv": fetch_arxiv,
    "ads": fetch_ads,
    "s2": fetch_semantic_scholar,
}

# Crossref API base. Append `?mailto=<email>` to opt into the polite pool.
_CROSSREF_API = "https://api.crossref.org/works"

# Crossref returns abstracts as JATS XML (e.g. "<jats:p>...</jats:p>"). Strip
# the tags to keep plain text. The regex is intentionally permissive because
# JATS in Crossref responses is well-formed.
_JATS_TAG_RE = re.compile(r"<[^>]+>")

# Exit code for the websearch-fallback signal (see SKILL.md "Fallback to
# websearch"). Distinct from 3 (not found for a known single-source ID) so
# the LLM can pattern-match on it.
RC_FALLBACK_WEBSEARCH = 8


def _route_id_to_source(raw: str) -> tuple[str, str]:
    """Detect the source from a raw id. Raises ValueError on unrecognized."""
    return detect_source(raw)


def _strip_jats_tags(s: Optional[str]) -> Optional[str]:
    """Strip JATS XML tags from a Crossref abstract. Returns plain text or None."""
    if not s:
        return None
    try:
        return _JATS_TAG_RE.sub("", s).strip() or None
    except Exception:
        return None


def _parse_crossref_message(message: dict, doi: str) -> dict:
    """Convert a Crossref `message` object into the unified meta dict shape."""
    title_list = message.get("title") or []
    title = (title_list[0] if title_list else "").strip()

    authors: list[dict] = []
    for a in message.get("author") or []:
        family = (a.get("family") or "").strip()
        given = (a.get("given") or "").strip()
        if not family and not given:
            continue
        authors.append({"family": family, "given": given})

    year: Optional[int] = None
    issued = message.get("issued") or {}
    if isinstance(issued, dict):
        date_parts = issued.get("date-parts") or []
        if date_parts and date_parts[0]:
            try:
                year = int(date_parts[0][0])
            except (TypeError, ValueError):
                year = None

    container_title = message.get("container-title") or []
    venue = (container_title[0] if container_title else None) or None

    abstract = _strip_jats_tags(message.get("abstract"))

    crossref_doi = message.get("DOI") or doi
    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "source": "crossref",
        "source_id": f"doi:{crossref_doi}",
        "canonical_id": crossref_doi,
        "title": title,
        "authors": authors,
        "year": year,
        "venue": venue,
        "volume": None,
        "issue": None,
        "pages": None,
        "doi": crossref_doi,
        "arxiv_id": None,
        "ads_bibcode": None,
        "s2_paperId": None,
        "openreview_id": None,
        "abstract": abstract,
        "pdf_url": None,
        "urls": {"doi": f"https://doi.org/{crossref_doi}"},
        "fetched_at": fetched_at,
        "fetched_via": [f"crossref:/works/{crossref_doi}"],
    }


def _crossref_lookup(doi: str) -> Optional[dict]:
    """Resolve a DOI via the Crossref API. Returns a unified meta dict or None.

    Uses `?mailto=<email>` to opt into the polite pool (CROSSREF_EMAIL env var,
    default `ops@example.org`). Returns None on 404, network errors, and
    non-200 responses. Network errors are logged to stderr; 404s are silent
    (the chain will fall through to ADS).
    """
    email = os.environ.get("CROSSREF_EMAIL", "ops@example.org")
    url = f"{_CROSSREF_API}/{doi}"
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(url, params={"mailto": email})
    except Exception as e:
        print(f"Crossref request failed for {doi}: {e}", file=sys.stderr)
        return None

    if resp.status_code == 404:
        return None
    if resp.status_code != 200:
        print(f"Crossref returned HTTP {resp.status_code} for {doi}", file=sys.stderr)
        return None

    try:
        payload = resp.json()
        message = payload.get("message") or {}
    except Exception as e:
        print(f"Crossref response for {doi} is not valid JSON: {e}", file=sys.stderr)
        return None

    return _parse_crossref_message(message, doi)


def _doi_fallback_chain(doi: str) -> Optional[dict]:
    """Try S2 → Crossref → ADS for a DOI. Return a unified meta dict or None.

    The fetcher main() functions write to disk in `out_dir/papers/<dir>/meta.json`.
    We use a tempdir to capture the meta.json, read it, and discard the tempdir.
    Crossref is queried in-process via httpx and parsed into the unified shape
    directly (no fetcher module exists for it).
    """
    # 1. Semantic Scholar first.
    try:
        s2_id = f"DOI:{doi}"
        with tempfile.TemporaryDirectory() as td:
            rc = fetch_semantic_scholar.main([s2_id, "--out-dir", td])
            if rc == 0:
                papers = Path(td) / "papers"
                if papers.exists():
                    children = list(papers.iterdir())
                    if children:
                        return json.loads((children[0] / "meta.json").read_text())
    except Exception:
        pass

    # 2. Crossref — authoritative DOI registry, no API key required.
    try:
        meta = _crossref_lookup(doi)
        if meta is not None:
            return meta
    except Exception:
        pass

    # 3. ADS as last resort (only if the user has configured an API key).
    try:
        if get_optional("ADS_API_KEY"):
            with tempfile.TemporaryDirectory() as td:
                rc = fetch_ads.main([doi, "--out-dir", td])
                if rc == 0:
                    papers = Path(td) / "papers"
                    if papers.exists():
                        children = list(papers.iterdir())
                        if children:
                            return json.loads((children[0] / "meta.json").read_text())
    except Exception:
        pass

    return None


def _write_paper_dir_from_meta(meta: dict, args) -> int:
    """Write a meta.json + paper.bib for a Crossref-resolved DOI.

    Used by the crossref branch of the DOI fallback chain (no `fetch_crossref.py`
    exists). Honors `--force` for overwriting. Returns 0 on success.
    """
    from lib.bibtex import to_bibtex  # local import: keep top-level imports lean

    source = meta.get("source", "crossref")
    doi = meta.get("doi", "unknown")
    dir_name = sanitize_dirname(source, doi)
    out_dir = Path(args.out_dir) / dir_name

    if out_dir.exists() and not args.force:
        print(
            f"paper {doi} already fetched; skipping. Use --force to overwrite.",
            file=sys.stderr,
        )
        return 0

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "meta.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False)
    )
    (out_dir / "paper.bib").write_text(to_bibtex(meta))
    print(str(out_dir))
    return 0


def _emit_fallback_signal(doi: str) -> None:
    """Emit the FALLBACK_REQUESTED protocol on stderr for the LLM to act on.

    Contract: see SKILL.md "Fallback to websearch". The LLM (orchestrator)
    pattern-matches on the literal `FALLBACK_REQUESTED` line and uses the
    `query_hint` line as the websearch query. Do not reformat this output.
    """
    print("FALLBACK_REQUESTED", file=sys.stderr)
    print(f"query_hint: {doi}", file=sys.stderr)
    print(
        "reason: structured sources (arXiv, ADS, S2, Crossref) returned no record",
        file=sys.stderr,
    )


def _fetcher_argv(parsed: str, args) -> list[str]:
    """Build the argv list passed to a fetcher's main() from a Namespace."""
    argv = [parsed, "--out-dir", args.out_dir]
    if args.pdf:
        argv.append("--pdf")
    if args.force:
        argv.append("--force")
    return argv


def cmd_fetch(args) -> int:
    raw = args.id
    try:
        source, parsed = _route_id_to_source(raw)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 7

    # If DOI, run the fallback chain. If it resolves, re-fetch via the
    # resolved source so the user gets the canonical per-paper directory.
    if source == "doi":
        meta = _doi_fallback_chain(parsed)
        if meta is None:
            # All structured sources exhausted — signal the LLM to fall back
            # to a websearch. Non-DOI "not found" paths (arXiv, ADS, S2) keep
            # their original exit-3 behavior; the websearch fallback only
            # applies to the DOI path, where the LLM has a concrete query
            # hint to use.
            _emit_fallback_signal(parsed)
            return RC_FALLBACK_WEBSEARCH
        resolved_source = meta.get("source")
        if resolved_source == "s2":
            return fetch_semantic_scholar.main(
                [f"DOI:{parsed}"] + _fetcher_argv(parsed, args)[1:]
            )
        if resolved_source == "ads":
            return fetch_ads.main(_fetcher_argv(parsed, args))
        if resolved_source == "arxiv":
            return fetch_arxiv.main(_fetcher_argv(parsed, args))
        if resolved_source == "crossref":
            return _write_paper_dir_from_meta(meta, args)
        # Unknown resolved source — treat as not found.
        print(f"DOI fallback resolved to unknown source {resolved_source!r}", file=sys.stderr)
        return 3

    mod = _SOURCES[source]
    return mod.main(_fetcher_argv(parsed, args))


def cmd_search(args) -> int:
    """Search a specific source by name."""
    source = args.source
    if source not in _SOURCES:
        print(f"unknown source {source!r}. Use one of: {list(_SOURCES)}", file=sys.stderr)
        return 7
    argv = [args.query, "--search", "--max", str(args.max)]
    return _SOURCES[source].main(argv)


def cmd_batch(args) -> int:
    """Process a list of IDs from a file. One per line, # comments, blank lines ignored."""
    list_path = Path(args.file)
    if not list_path.exists():
        print(f"batch file not found: {list_path}", file=sys.stderr)
        return 7
    successes = []
    failures = []
    for line in list_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        # Reconstruct a Namespace matching what cmd_fetch expects. This is
        # how a single positional `id` gets passed to cmd_fetch's `args.id`.
        rc = cmd_fetch(argparse.Namespace(
            id=line, out_dir=args.out_dir, pdf=args.pdf, force=args.force
        ))
        if rc == 0:
            successes.append(line)
        else:
            failures.append(f"{line}: rc={rc}")
    for s in successes:
        print(s)
    for f in failures:
        print(f, file=sys.stderr)
    return 0 if successes else 1


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="paper", description="paper-retriever: fetch, search, batch")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_fetch = sub.add_parser("fetch", help="Fetch one paper by ID")
    p_fetch.add_argument("id")
    p_fetch.add_argument("--pdf", action="store_true")
    p_fetch.add_argument("--out-dir", default=os.environ.get("OUT_DIR", "./papers"))
    p_fetch.add_argument("--force", action="store_true")
    p_fetch.set_defaults(func=cmd_fetch)

    p_search = sub.add_parser("search", help="Search a source")
    p_search.add_argument("source", choices=list(_SOURCES))
    p_search.add_argument("query")
    p_search.add_argument("--max", type=int, default=10)
    p_search.set_defaults(func=cmd_search)

    p_batch = sub.add_parser("batch", help="Fetch a list of IDs from a file")
    p_batch.add_argument("file")
    p_batch.add_argument("--pdf", action="store_true")
    p_batch.add_argument("--out-dir", default=os.environ.get("OUT_DIR", "./papers"))
    p_batch.add_argument("--force", action="store_true")
    p_batch.set_defaults(func=cmd_batch)

    return p.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

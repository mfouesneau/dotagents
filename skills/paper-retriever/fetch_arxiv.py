#!/usr/bin/env python3
"""Fetch and search arXiv papers. Writes a per-paper directory with meta.json + paper.bib."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import httpx

from lib.bibtex import to_bibtex
from lib.http import BASE_SLEEP, TIMEOUT_PDF, make_client
from lib.id_detect import detect_source, sanitize_dirname

ARXIV_API = "http://export.arxiv.org/api/query"
ARXIV_PDF = "https://arxiv.org/pdf/{id}"
ARXIV_ABS = "https://arxiv.org/abs/{id}"

ATOM_NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def _base_sleep():
    return float(os.environ.get("ARXIV_SLEEP", BASE_SLEEP["arxiv"]))


def _user_agent() -> str:
    email = os.environ.get("CROSSREF_EMAIL", "ops@example.org")
    return f"paper-retriever/0.1 (mailto:{email})"


def _parse_atom(xml_text: str) -> Optional[dict]:
    """Parse an arXiv Atom response and return a unified meta dict, or None if no entry."""
    root = ET.fromstring(xml_text)
    # A whole feed (fetch by ID) or a single <entry> (each search hit).
    entry = root if root.tag == "{%s}entry" % ATOM_NS["a"] else root.find("a:entry", ATOM_NS)
    if entry is None:
        return None

    raw_id = entry.findtext("a:id", default="", namespaces=ATOM_NS)
    # raw_id looks like 'http://arxiv.org/abs/2605.10451v1' — extract the ID.
    m = re.search(r"arxiv\.org/abs/([^?]+)", raw_id)
    extracted = m.group(1) if m else raw_id
    # Strip the version suffix (e.g. 'v1', 'v7') so canonical_id is the bare ID.
    arxiv_id = re.sub(r"v\d+$", "", extracted)

    title = re.sub(r"\s+", " ", entry.findtext("a:title", default="", namespaces=ATOM_NS)).strip()

    authors = []
    for a in entry.findall("a:author", ATOM_NS):
        name = a.findtext("a:name", default="", namespaces=ATOM_NS).strip()
        if not name:
            continue
        # "Lastname, F. M." → family + given
        if "," in name:
            family, given = [p.strip() for p in name.split(",", 1)]
        else:
            parts = name.split()
            family = parts[-1]
            given = " ".join(parts[:-1])
        authors.append({"family": family, "given": given})

    published = entry.findtext("a:published", default="", namespaces=ATOM_NS)
    year = int(published[:4]) if published and published[:4].isdigit() else None

    abstract = re.sub(r"\s+", " ", entry.findtext("a:summary", default="", namespaces=ATOM_NS)).strip()

    doi = entry.findtext("arxiv:doi", default=None, namespaces=ATOM_NS)
    journal_ref = entry.findtext("arxiv:journal_ref", default=None, namespaces=ATOM_NS)

    pdf_url = ARXIV_PDF.format(id=arxiv_id)

    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "source": "arxiv",
        "source_id": f"arxiv:{arxiv_id}",
        "canonical_id": arxiv_id,
        "title": title,
        "authors": authors,
        "year": year,
        "venue": journal_ref,
        "volume": None,
        "issue": None,
        "pages": None,
        "doi": doi,
        "arxiv_id": arxiv_id,
        "ads_bibcode": None,
        "s2_paperId": None,
        "openreview_id": None,
        "abstract": abstract,
        "pdf_url": pdf_url,
        "urls": {"arxiv_abs": ARXIV_ABS.format(id=arxiv_id)},
        "fetched_at": fetched_at,
        "fetched_via": [f"arxiv:/api/query?id_list={arxiv_id}"],
    }


def fetch_one(arxiv_id: str, *, out_dir: Path, download_pdf: bool = False) -> int:
    """Fetch one paper by arXiv ID. Returns 0 on success, non-zero on failure."""
    out_dir.mkdir(parents=True, exist_ok=True)

    with make_client("arxiv") as client:
        client.headers["User-Agent"] = _user_agent()
        resp = client.get(ARXIV_API, params={"id_list": arxiv_id, "max_results": 1})
        if resp.status_code != 200:
            print(f"arXiv API returned {resp.status_code}: {resp.text[:200]}", file=sys.stderr)
            return 3
        time.sleep(_base_sleep())
        meta = _parse_atom(resp.text)

    if meta is None:
        print(f"no record found for arXiv ID {arxiv_id}", file=sys.stderr)
        return 3

    # Write meta.json
    meta_path = out_dir / "meta.json"
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False))

    # Write paper.bib
    bib_path = out_dir / "paper.bib"
    bib_path.write_text(to_bibtex(meta))

    # Optionally download the PDF
    if download_pdf:
        try:
            with make_client("arxiv") as client:
                client.headers["User-Agent"] = _user_agent()
                client.headers["Accept"] = "application/pdf"
                with client.stream("GET", meta["pdf_url"], timeout=TIMEOUT_PDF) as r:
                    if r.status_code != 200 or "pdf" not in r.headers.get("content-type", "").lower():
                        raise RuntimeError(f"unexpected status {r.status_code} or content-type {r.headers.get('content-type')}")
                    pdf_path = out_dir / "paper.pdf"
                    with open(pdf_path, "wb") as f:
                        for chunk in r.iter_bytes():
                            f.write(chunk)
        except Exception as e:
            print(f"PDF download failed for {arxiv_id}: {e}. Metadata saved; rerun with --pdf --force to retry.", file=sys.stderr)

    print(str(out_dir))
    return 0


def search(query: str, max_results: int) -> int:
    """Search arXiv and print JSON hits to stdout. Does not write to disk."""
    with make_client("arxiv") as client:
        client.headers["User-Agent"] = _user_agent()
        resp = client.get(
            ARXIV_API,
            params={"search_query": f"all:{query}", "max_results": max_results, "start": 0},
        )
        if resp.status_code != 200:
            print(f"arXiv API returned {resp.status_code}", file=sys.stderr)
            return 3
        time.sleep(_base_sleep())
        root = ET.fromstring(resp.text)

    hits = []
    for entry in root.findall("a:entry", ATOM_NS):
        meta = _parse_atom(ET.tostring(entry, encoding="unicode"))
        if meta:
            hits.append({
                "source": "arxiv",
                "id": meta["arxiv_id"],
                "title": meta["title"],
                "authors": [a["family"] for a in meta["authors"]],
                "year": meta["year"],
                "url": meta["urls"].get("arxiv_abs"),
            })
    print(json.dumps(hits, indent=2, ensure_ascii=False))
    return 0


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Fetch or search arXiv.")
    p.add_argument("id_or_query", help="arXiv ID (e.g. 2605.10451) or search query (with --search)")
    p.add_argument("--search", action="store_true", help="Treat the positional as a search query")
    p.add_argument("--max", type=int, default=10, help="Max search results (default 10)")
    p.add_argument("--pdf", action="store_true", help="Also download the PDF")
    p.add_argument("--out-dir", default=os.environ.get("OUT_DIR", "./papers"))
    p.add_argument("--force", action="store_true", help="Overwrite existing directory")
    return p.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    if args.search:
        return search(args.id_or_query, args.max)

    raw = args.id_or_query
    if raw.startswith("arxiv:"):
        arxiv_id = raw[len("arxiv:"):]
    else:
        # Run through detect_source; the source must be arxiv.
        source, parsed = detect_source(raw)
        if source != "arxiv":
            print(f"id {raw!r} is not an arXiv ID (detected: {source}). Use fetch_<source>.py instead.", file=sys.stderr)
            return 7
        arxiv_id = parsed

    out_dir = Path(args.out_dir) / sanitize_dirname("arxiv", arxiv_id)
    if out_dir.exists() and not args.force:
        print(f"paper {arxiv_id} already fetched; skipping. Use --force to overwrite.", file=sys.stderr)
        return 0
    return fetch_one(arxiv_id, out_dir=out_dir, download_pdf=args.pdf)


if __name__ == "__main__":
    sys.exit(main())

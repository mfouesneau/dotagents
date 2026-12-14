#!/usr/bin/env python3
"""Fetch and search Semantic Scholar papers. S2_API_KEY is optional (bumps rate limit)."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import httpx

from lib.bibtex import to_bibtex
from lib.http import make_client, TIMEOUT_PDF
from lib.id_detect import detect_source, sanitize_dirname
from lib.secrets import get_optional

S2_API = "https://api.semanticscholar.org/graph/v1"


def _canonicalize_id(raw: str) -> str:
    """S2 prefixes are case-sensitive. Canonicalize to upper before calling."""
    for prefix in ("doi:", "arxiv:", "pmid:", "pmcid:", "corpusid:", "s2:"):
        if raw.lower().startswith(prefix):
            return prefix.upper() + raw[len(prefix):]
    return raw


def _parse_paper(paper: dict) -> dict:
    """Convert an S2 paper object into a unified meta dict."""
    title = paper.get("title", "")
    authors = []
    for a in paper.get("authors", []):
        name = a.get("name", "")
        if not name:
            continue
        if "," in name:
            family, given = [p.strip() for p in name.split(",", 1)]
        else:
            parts = name.split()
            family = parts[-1]
            given = " ".join(parts[:-1])
        authors.append({"family": family, "given": given})
    year = paper.get("year")
    venue = paper.get("venue")
    abstract = paper.get("abstract") or paper.get("tldr", {}).get("text")
    ext = paper.get("externalIds") or {}
    doi = ext.get("DOI")
    arxiv_id = ext.get("ArXiv")
    s2_pid = paper.get("paperId")
    pdf_url = paper.get("openAccessPdf", {}).get("url") if paper.get("openAccessPdf") else None
    url = paper.get("url")

    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "source": "s2",
        "source_id": f"s2:{s2_pid}" if s2_pid else None,
        "canonical_id": s2_pid or arxiv_id or doi,
        "title": title,
        "authors": authors,
        "year": year,
        "venue": venue,
        "volume": None,
        "issue": None,
        "pages": None,
        "doi": doi,
        "arxiv_id": arxiv_id,
        "ads_bibcode": None,
        "s2_paperId": s2_pid,
        "openreview_id": None,
        "abstract": abstract,
        "pdf_url": pdf_url,
        "urls": {"s2": url} if url else {},
        "fetched_at": fetched_at,
        "fetched_via": [f"s2:/paper/{s2_pid}"],
    }


def fetch_one(s2_id: str, *, out_dir: Path, download_pdf: bool = False) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    s2_id_canon = _canonicalize_id(s2_id)
    fields = "title,authors,year,venue,abstract,tldr,externalIds,openAccessPdf,url,paperId"

    with make_client("s2") as client:
        key = get_optional("S2_API_KEY")
        if key:
            client.headers["x-api-key"] = key
        else:
            print("S2_API_KEY not set; using lower-rate S2 pool.", file=sys.stderr)
        resp = client.get(f"{S2_API}/paper/{s2_id_canon}", params={"fields": fields})
        if resp.status_code == 404:
            print(f"no record found for S2 ID {s2_id}", file=sys.stderr)
            return 3
        resp.raise_for_status()
        meta = _parse_paper(resp.json())

    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    (out_dir / "paper.bib").write_text(to_bibtex(meta))

    if download_pdf and meta.get("pdf_url"):
        try:
            with make_client("s2") as client:
                key = get_optional("S2_API_KEY")
                if key:
                    client.headers["x-api-key"] = key
                with client.stream("GET", meta["pdf_url"], timeout=TIMEOUT_PDF) as r:
                    r.raise_for_status()
                    if "pdf" not in r.headers.get("content-type", "").lower():
                        raise RuntimeError(f"unexpected content-type {r.headers.get('content-type')}")
                    with open(out_dir / "paper.pdf", "wb") as f:
                        for chunk in r.iter_bytes():
                            f.write(chunk)
        except Exception as e:
            print(f"PDF download failed for {s2_id}: {e}. Metadata saved; rerun with --pdf --force to retry.", file=sys.stderr)

    print(str(out_dir))
    return 0


def search(query: str, max_results: int) -> int:
    with make_client("s2") as client:
        key = get_optional("S2_API_KEY")
        if key:
            client.headers["x-api-key"] = key
        else:
            print("S2_API_KEY not set; using lower-rate S2 pool.", file=sys.stderr)
        resp = client.get(
            f"{S2_API}/paper/search/bulk",
            params={"query": query, "limit": max_results, "fields": "title,authors,year,venue,externalIds,paperId,url"},
        )
        resp.raise_for_status()
        data = resp.json()

    hits = []
    for p in data.get("data", []):
        ext = p.get("externalIds") or {}
        hits.append({
            "source": "s2",
            "id": p.get("paperId") or ext.get("ArXiv") or ext.get("DOI"),
            "title": p.get("title", ""),
            "authors": [a.get("name", "") for a in p.get("authors", [])],
            "year": p.get("year"),
            "url": p.get("url"),
        })
    print(json.dumps(hits, indent=2, ensure_ascii=False))
    return 0


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Fetch or search Semantic Scholar.")
    p.add_argument("id_or_query")
    p.add_argument("--search", action="store_true")
    p.add_argument("--max", type=int, default=10)
    p.add_argument("--pdf", action="store_true")
    p.add_argument("--out-dir", default=os.environ.get("OUT_DIR", "./papers"))
    p.add_argument("--force", action="store_true")
    return p.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    if args.search:
        return search(args.id_or_query, args.max)
    raw = args.id_or_query
    if raw.startswith("s2:"):
        s2_id = raw[len("s2:"):]
    else:
        source, parsed = detect_source(raw)
        if source == "arxiv":
            s2_id = f"ARXIV:{parsed}"
        elif source == "doi":
            s2_id = f"DOI:{parsed}"
        elif source == "s2":
            s2_id = parsed
        else:
            print(f"id {raw!r} cannot be resolved to S2 (detected: {source}).", file=sys.stderr)
            return 7
    out_dir = Path(args.out_dir) / sanitize_dirname("s2", _canonicalize_id(s2_id).replace(":", "-"))
    if out_dir.exists() and not args.force:
        print(f"paper {s2_id} already fetched; skipping. Use --force to overwrite.", file=sys.stderr)
        return 0
    return fetch_one(s2_id, out_dir=out_dir, download_pdf=args.pdf)


if __name__ == "__main__":
    sys.exit(main())

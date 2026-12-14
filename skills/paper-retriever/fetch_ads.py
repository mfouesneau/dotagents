#!/usr/bin/env python3
"""Fetch and search NASA ADS papers. Requires ADS_API_KEY."""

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
from lib.secrets import require_key, MissingKeyError

ADS_API = "https://api.adsabs.harvard.edu/v1/search/query"
ADS_LINK_GATEWAY = "https://ui.adsabs.harvard.edu/link_gateway/{bibcode}/{kind}"


def _parse_response(payload: dict) -> Optional[dict]:
    """Convert an ADS API response doc into a unified meta dict."""
    docs = payload.get("response", {}).get("docs", [])
    if not docs:
        return None
    d = docs[0]

    bibcode = d.get("bibcode")
    title_list = d.get("title", [])
    title = title_list[0] if title_list else ""
    authors_raw = d.get("author", [])
    authors = []
    for a in authors_raw:
        # ADS gives "Last, F M" — convert to {family, given}.
        if "," in a:
            family, given = [p.strip() for p in a.split(",", 1)]
        else:
            family = a
            given = ""
        authors.append({"family": family, "given": given})

    year = d.get("year")
    pub = d.get("pub")
    doi = d.get("doi", [None])[0] if d.get("doi") else None
    eprint = d.get("eprint")
    abstract = d.get("abstract")
    if abstract and isinstance(abstract, list):
        abstract = abstract[0] if abstract else None
    volume = d.get("volume", [None])[0] if d.get("volume") else None
    issue = d.get("issue", [None])[0] if d.get("issue") else None
    pages = d.get("page", [None])[0] if d.get("page") else None
    arxiv_class = d.get("arxiv_class", [None])[0] if d.get("arxiv_class") else None

    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "source": "ads",
        "source_id": f"ads:{bibcode}",
        "canonical_id": bibcode,
        "title": title,
        "authors": authors,
        "year": year,
        "venue": pub,
        "volume": volume,
        "issue": issue,
        "pages": pages,
        "doi": doi,
        "arxiv_id": eprint,
        "ads_bibcode": bibcode,
        "s2_paperId": None,
        "openreview_id": None,
        "abstract": abstract,
        "pdf_url": ADS_LINK_GATEWAY.format(bibcode=bibcode, kind="EPRINT_PDF") if eprint else None,
        "urls": {
            "ads": f"https://ui.adsabs.harvard.edu/abs/{bibcode}",
            "arxiv": f"https://arxiv.org/abs/{eprint}" if eprint else None,
        },
        "fetched_at": fetched_at,
        "fetched_via": [f"ads:/v1/search/query?q=bibcode:{bibcode}"],
    }


def fetch_one(bibcode: str, *, out_dir: Path, download_pdf: bool = False) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        token = require_key("ADS_API_KEY")
    except MissingKeyError as e:
        print(str(e), file=sys.stderr)
        return 2

    with make_client("ads") as client:
        client.headers["Authorization"] = f"Bearer {token}"
        resp = client.get(
            ADS_API,
            params={
                "q": f"bibcode:{bibcode}",
                "fl": "bibcode,title,author,year,pubdate,pub,volume,page,issue,doi,eprint,arxiv_class,abstract,adsurl,keyword",
            },
        )
        if resp.status_code == 401:
            print("ADS rejected the API token. Regenerate at https://ui.adsabs.harvard.edu/user/settings/token.", file=sys.stderr)
            return 2
        if resp.status_code == 404 or (resp.status_code == 200 and not resp.json().get("response", {}).get("docs")):
            print(f"no record found for ADS bibcode {bibcode}", file=sys.stderr)
            return 3
        resp.raise_for_status()
        meta = _parse_response(resp.json())

    if meta is None:
        print(f"no record found for ADS bibcode {bibcode}", file=sys.stderr)
        return 3

    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    (out_dir / "paper.bib").write_text(to_bibtex(meta))

    if download_pdf and meta.get("pdf_url"):
        try:
            with make_client("ads") as client:
                client.headers["Authorization"] = f"Bearer {token}"
                with client.stream("GET", meta["pdf_url"], timeout=TIMEOUT_PDF) as r:
                    r.raise_for_status()
                    if "pdf" not in r.headers.get("content-type", "").lower():
                        raise RuntimeError(f"unexpected content-type {r.headers.get('content-type')}")
                    with open(out_dir / "paper.pdf", "wb") as f:
                        for chunk in r.iter_bytes():
                            f.write(chunk)
        except Exception as e:
            print(f"PDF download failed for {bibcode}: {e}. Metadata saved; rerun with --pdf --force to retry.", file=sys.stderr)

    print(str(out_dir))
    return 0


def search(query: str, max_results: int) -> int:
    try:
        token = require_key("ADS_API_KEY")
    except MissingKeyError as e:
        print(str(e), file=sys.stderr)
        return 2
    with make_client("ads") as client:
        client.headers["Authorization"] = f"Bearer {token}"
        resp = client.get(ADS_API, params={"q": query, "rows": max_results, "fl": "bibcode,title,author,year,pub,doi,eprint"})
        resp.raise_for_status()
        docs = resp.json().get("response", {}).get("docs", [])

    hits = []
    for d in docs:
        bibcode = d.get("bibcode", "")
        hits.append({
            "source": "ads",
            "id": bibcode,
            "title": (d.get("title") or [""])[0],
            "authors": d.get("author", []),
            "year": d.get("year"),
            "url": f"https://ui.adsabs.harvard.edu/abs/{bibcode}",
        })
    print(json.dumps(hits, indent=2, ensure_ascii=False))
    return 0


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Fetch or search NASA ADS.")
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
    if raw.startswith("ads:"):
        bibcode = raw[len("ads:"):]
    else:
        source, parsed = detect_source(raw)
        if source != "ads":
            print(f"id {raw!r} is not an ADS bibcode (detected: {source}).", file=sys.stderr)
            return 7
        bibcode = parsed
    out_dir = Path(args.out_dir) / sanitize_dirname("ads", bibcode)
    if out_dir.exists() and not args.force:
        print(f"paper {bibcode} already fetched; skipping. Use --force to overwrite.", file=sys.stderr)
        return 0
    return fetch_one(bibcode, out_dir=out_dir, download_pdf=args.pdf)


if __name__ == "__main__":
    sys.exit(main())

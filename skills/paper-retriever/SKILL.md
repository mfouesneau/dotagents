---
name: paper-retriever
description: Retrieve research papers from arXiv, NASA ADS, and Semantic Scholar. Use when the user asks to "fetch paper", "download arXiv", "get from ADS", "find a paper", "search papers", or provides an arXiv ID, ADS bibcode, DOI, or Semantic Scholar paperId.
---

# paper-retriever

Fetch, search, and batch-retrieve research papers. Writes a per-paper directory containing `meta.json` (unified metadata), `paper.bib` (BibTeX), and optionally `paper.pdf`.

## When to use this skill

Invoke when the user wants to:
- Pull a specific paper by ID (arXiv, ADS, DOI, S2)
- Search for papers by free-text query
- Batch-fetch a list of papers from a file
- Download a PDF of a paper

Do NOT use this skill for:
- Extracting text from a PDF (use the `pdf` skill downstream)
- Searching the live web for non-paper content
- Reading/analyzing a paper's contents (fetch it first, then read)

## The command

dotagents' `build.py` installs the `paper` command in this skill's own virtual environment:
`~/.agents/skills/paper-retriever/.venv/bin/paper`. Below, `paper` stands for that path.

## Quick reference

```bash
# By ID (prefix preferred; auto-detected otherwise)
paper fetch arxiv:2605.10451
paper fetch 10.1234/abc                       # DOI
paper fetch 2026ApJ...999L..1F --pdf          # ADS bibcode, also download PDF

# Search (returns JSON; does not write to disk unless --full)
paper search arxiv "stellar IMF in M31"
paper search ads "white dwarf cooling"
paper search semantic-scholar "transformer attention"

# Batch from a file (one ID per line, # for comments)
paper batch ./my_list.txt --pdf
```

Output lands in `./papers/<source>-<sanitized-id>/` by default. Override with `--out-dir`.

## Configuration

API keys are read in this order (highest first):
1. Shell environment variable (e.g., `export ADS_API_KEY=...` in your shell profile): preferred
2. `.env` file in this directory (kept when the skill is reinstalled; never commit it)
3. Unset → see error message

`ADS_API_KEY` is required for ADS queries. `S2_API_KEY` is optional (bumps rate limit). `CROSSREF_EMAIL` is recommended as Crossref etiquette. See `.env.example`.

## Composition

- The `pdf` skill can extract text from a downloaded `paper.pdf`.
- A `.bib` file pairs with any LaTeX/BibTeX workflow.

## Fallback to websearch

When the user gives a DOI and **no structured source** (Semantic Scholar, Crossref, ADS) has a record, the skill gives up on its own databases and signals the LLM to fall back to a general websearch.

**The protocol — emitted on stderr, exit code 8:**

```
FALLBACK_REQUESTED
query_hint: <doi>
reason: structured sources (arXiv, ADS, S2, Crossref) returned no record
```

If you see this, do a `websearch` for the `query_hint` value and report the result to the user with a clear warning, for example:

> "⚠️ I couldn't find this paper in arXiv, ADS, Semantic Scholar, or Crossref. Falling back to a web search. Note: this is a web-search result, not a structured record from a paper database. Please verify the metadata before citing."

**Format the websearch result as best you can:** title, authors (best-effort), year (best-effort), venue, URL, abstract (best-effort). Do not invent fields you can't substantiate.

**When NOT to fall back:**
- The user gave a malformed/unrecognized ID (e.g. `not-a-real-id`) — that's an error (rc=7), not a fallback case. Report the error to the user and ask for a corrected ID.
- A non-DOI single-source lookup returned 404 (e.g. bare arXiv ID not in arXiv, ADS bibcode not in ADS) — also rc=3, not a fallback case. The user gave a known-format ID that the relevant database doesn't have; this is a "not found" answer, not a websearch prompt.
- The DOI fallback was successful (one of S2/Crossref/ADS returned a record) — the skill writes `meta.json` and `paper.bib` and exits 0. No websearch needed.

**Rationale:** the point of this skill is to retrieve accurate, citable metadata from authoritative paper databases. When those databases have nothing, a general websearch is the next best thing — but the LLM should make that choice with a warning, not the skill silently.

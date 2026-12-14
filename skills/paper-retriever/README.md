# paper-retriever

OpenCode skill for retrieving research papers from arXiv, NASA ADS, and Semantic Scholar.

See `SKILL.md` for the LLM-facing documentation. This file is for humans.

## Setup

1. Copy `.env.example` to `.env` and fill in `ADS_API_KEY` (required for ADS).
2. Install: `pip install -e .` (or use the `python-env-manager` skill conventions).
3. Test: `paper fetch arxiv:2605.10451 --pdf`.

## Layout

- `paper` — the router (CLI)
- `fetch_<source>.py` — one script per source, runnable directly
- `lib/` — shared infrastructure (env, ID detection, schema, HTTP, BibTeX)
- `tests/` — pytest + vcrpy

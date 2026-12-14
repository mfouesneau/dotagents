# Tests

`pytest` + `vcrpy`. Integration tests for the three source fetchers
(`fetch_arxiv`, `fetch_ads`, `fetch_semantic_scholar`) replay pre-recorded
HTTP cassettes, so the suite runs offline. Unit tests cover
`lib/{secrets,id_detect,bibtex,http}` and the `conftest.py` cassette-scrubbing
hooks.

## Layout

```
tests/
├── conftest.py                # vcrpy + cassette scrubbing hooks
├── cassettes/                 # flat layout (no <source>/ subdir)
│   ├── test_fetch_arxiv_one.yaml        # real recording (Vaswani et al. 2017)
│   ├── test_fetch_ads_one.yaml          # STUB — see "Cassettes" below
│   └── test_fetch_s2_one.yaml           # STUB — see "Cassettes" below
├── test_bibtex.py             # 17 tests
├── test_conftest.py           # 10 tests  (scrub hook behavior)
├── test_fetch_ads.py          #  3 tests
├── test_fetch_arxiv.py        #  1 test   (the cassette-backed end-to-end)
├── test_fetch_semantic_scholar.py  #  3 tests
├── test_http.py               #  9 tests  (retry/backoff)
├── test_id_detect.py          # 26 tests  (regex + sanitization)
├── test_router.py             #  4 tests  (paper.py dispatcher)
└── test_secrets.py            #  6 tests  (env-var loading)
```

**79 tests across 9 files.** All green as of Task 11.

## Running

The project's Python interpreter is the venv at `.venv/` (Python 3.12).
The system `python3` is 3.9.6, which is below the project's
`requires-python = ">=3.11"`. Always use the venv explicitly:

```bash
cd .opencode/skills/paper-retriever
.venv/bin/python -m pytest -v
```

Expected: `79 passed in ~9s`.

## Cassettes

Three cassettes live flat in `tests/cassettes/`. **There is no
`<source>/` subdirectory** — the cassette filename already encodes the
test that uses it (e.g., `test_fetch_arxiv_one.yaml` is consumed by
`test_fetch_arxiv.py::test_fetch_arxiv_one`).

| Cassette | Type | Recorded against |
|---|---|---|
| `test_fetch_arxiv_one.yaml` | Real recording | arXiv `1706.03762` (Vaswani et al., "Attention Is All You Need") |
| `test_fetch_ads_one.yaml` | **Stub** | Riess et al. 1998, AJ, 116, 1009 — hand-constructed; the cassette header documents the re-record recipe |
| `test_fetch_s2_one.yaml` | **Stub** | S2 `ARXIV:1706.03762` — hand-constructed from a real S2 response captured before the rate limit closed |

The ADS and S2 cassettes ship as stubs because recording real responses
requires API keys (ADS in particular) and a network without rate
limits. The stubs are structurally faithful and the assertions in
`test_fetch_ads.py` / `test_fetch_semantic_scholar.py` pass against
them, but **field names or response shapes may drift from the live
APIs** — re-record before shipping to a new release.

## Re-recording cassettes

Tests hardcode `record_mode="none"` (CI-safe), so `pytest --record-mode=…`
does **not** work as a switch. The working recipe is a small inline
script that builds its own `vcr.VCR(..., record_mode="new_episodes")`
and replays the test body. The recipe for each source is also embedded
as a YAML comment at the top of its cassette.

### arXiv (`test_fetch_arxiv_one.yaml`)

No API key required. arXiv asks for a ~3-second sleep between requests
(`ARXIV_SLEEP`, default 3.0); set it to `0` while recording a single
ID to avoid the delay:

```bash
cd .opencode/skills/paper-retriever
ARXIV_SLEEP=0 .venv/bin/python -c "
import sys, vcr
sys.path.insert(0, '.')
from fetch_arxiv import main
my_vcr = vcr.VCR(
    cassette_library_dir='tests/cassettes',
    record_mode='new_episodes',
    match_on=['method', 'scheme', 'host', 'port', 'path', 'query'],
)
with my_vcr.use_cassette('tests/cassettes/test_fetch_arxiv_one.yaml'):
    rc = main(['1706.03762'])
    print('rc:', rc)
"
```

### ADS (`test_fetch_ads_one.yaml`)

Requires `ADS_API_KEY` (the project loads it from the env or from a
project-root `.env`):

```bash
cd .opencode/skills/paper-retriever
ADS_API_KEY=<your-token> .venv/bin/python -c "
import sys, vcr
sys.path.insert(0, '.')
from fetch_ads import main
my_vcr = vcr.VCR(
    cassette_library_dir='tests/cassettes',
    record_mode='new_episodes',
    match_on=['method', 'scheme', 'host', 'port', 'path', 'query'],
)
with my_vcr.use_cassette('tests/cassettes/test_fetch_ads_one.yaml'):
    rc = main(['1998AJ....116.1009R'])  # Riess et al. 1998
    print('rc:', rc)
"
```

### Semantic Scholar (`test_fetch_s2_one.yaml`)

S2 works without a key (lower rate limit). An `S2_API_KEY` raises the
rate limit — set it for cleaner re-records:

```bash
cd .opencode/skills/paper-retriever
S2_API_KEY=<your-key> .venv/bin/python -c "
import sys, vcr
sys.path.insert(0, '.')
from fetch_semantic_scholar import main
my_vcr = vcr.VCR(
    cassette_library_dir='tests/cassettes',
    record_mode='new_episodes',
    match_on=['method', 'scheme', 'host', 'port', 'path', 'query'],
)
with my_vcr.use_cassette('tests/cassettes/test_fetch_s2_one.yaml'):
    rc = main(['ARXIV:1706.03762', '--force'])
    print('rc:', rc)
"
```

### After re-recording

1. Run the full suite: `.venv/bin/python -m pytest -v` — all 79 tests
   should still pass.
2. `git diff tests/cassettes/` — confirm the new cassette is sane (no
   giant binary blobs, no garbled bodies).
3. The `conftest.py` hooks redact `Authorization`, `x-api-key`, and
   the `X-RateLimit-*` family of headers from both request and
   response sides, and replace any `api_key=…` query string with
   `api_key=REDACTED`. Cassettes are safe to commit.

## CI / offline mode

Tests are offline-by-default: `record_mode="none"` means a missing
cassette causes a `CannotOverwriteExistingCassetteException`, not a
silent live call. There is no separate `SKIP_LIVE=1` switch — if you
want to skip a cassette-backed test, just don't run it. The unit
tests in `test_secrets.py`, `test_id_detect.py`, `test_bibtex.py`,
`test_http.py`, and `test_conftest.py` are pure-Python and have no
network dependency at all.

## Adding a new test

1. Add the test in the appropriate `test_<source>.py`. Follow the
   existing pattern: build a `vcr.use_cassette(path, record_mode="none")`
   context, call `main([...])`, assert on the on-disk layout
   (`papers/<source>-<id>/meta.json` + `paper.bib`).
2. Use a **real, stable, known-good ID** for the cassette. The existing
   arXiv/S2 tests use `1706.03762`; the ADS test uses
   `1998AJ....116.1009R` (a published-paper bibcode — the ADS regex
   in `lib/id_detect.py` only accepts letters/dots/dashes in the M
   position, so arXiv-only bibcodes like `2017arXiv170603762V` fail
   the regex and are unsuitable for cassette recording).
3. Record the cassette using the recipe above (use
   `record_mode='new_episodes'` — it will add new interactions on top
   of the existing cassette, or create a new one if missing).
4. Run the suite to confirm everything is green.
5. `git add tests/test_<source>.py tests/cassettes/test_<source>_*.yaml`
   and commit.

## CLI smoke test (manual)

The `paper.py` router is not exercised by the cassette tests. For a
quick end-to-end check, replay a real arXiv fetch (uses the cassette —
no network needed):

```bash
SKILL=/Users/fouesneau/Work/projects/scratch/.opencode/skills/paper-retriever
rm -rf /tmp/paper-smoke && mkdir /tmp/paper-smoke && cd /tmp/paper-smoke
"$SKILL/paper.py" fetch arxiv:1706.03762
ls papers/
cat papers/arxiv-1706.03762/meta.json | "$SKILL/.venv/bin/python" -m json.tool
cat papers/arxiv-1706.03762/paper.bib
```

(Adjust `$SKILL` to match your checkout.) The plan's original
smoke-test ID `arxiv:2605.10451` does not have a cassette and is
fake — use `arxiv:1706.03762` (real, recorded) for offline replays.

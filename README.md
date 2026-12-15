# dotagents

Dotfiles for AI agents: one source for the agent team (grace, jarvis, leonardo, hypatia, robert, oracle, maestro,
thoth), the skills they use and an opencode base config, installed for opencode, Claude Code and oh-my-pi.

```mermaid
flowchart LR
    P["personas/&lt;name&gt;.md<br/>prompt + per-harness settings"] --> B[build.py]
    S["skills/&lt;skill&gt;/"] --> B
    CM["commands/&lt;name&gt;.md<br/>slash commands"] --> B
    O["opencode/<br/>base config"] --> B
    B --> SK["shared skills<br/>~/.agents/skills/"]
    B --> OC["opencode<br/>~/.config/opencode/agents/, commands/<br/>+ base config if you have none"]
    B --> CC["Claude Code<br/>~/.claude/agents/, commands/"]
    B --> OMP["oh-my-pi<br/>~/.omp/agent/agents/, commands/"]
```

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/mfouesneau/dotagents/main/install.sh | sh -s -- --dry-run   # look first
curl -fsSL https://raw.githubusercontent.com/mfouesneau/dotagents/main/install.sh | sh -s -- --with-aw
```

| Option | Effect |
|---|---|
| (none) | shared skills, and the agents for every harness found (its command on PATH or its folder present) |
| `--opencode`, `--claude-code`, `--omp` | agents only for the harnesses named |
| `--with-aw` | install [aw](https://github.com/mfouesneau/aw) first, connected to the same harnesses (the agents use it) |
| `--replace-config` | replace opencode base-config files that differ from `opencode/` (yours are backed up) |
| `--opencode-dir`, `--claude-dir`, `--omp-dir`, `--skills-dir` | install somewhere else |
| `--version X` | install release X instead of the one the script pins |
| `--dry-run` | show what would change, change nothing |

The agents need aw 1.5.0 or later (`--with-aw` installs the current one). The installer downloads the release archive of the pinned version, checks every file against `SHA256SUMS`, then
runs `build.py --install`. Needs Python 3.8+ (standard library only) and curl or wget. Safe to run again.

What gets replaced:

- agents and skills it installed before: replaced silently (a skill keeps its `.venv` and `.env`);
- an agent or skill of the same name that it did not make: moved to `.backup-dotagents-<time>/` beside the folder;
- the opencode base config (`opencode.jsonc`, `commands/`): written only where the file does not exist; yours is
  left alone unless `--replace-config`. It is a starting point you then edit.

The base config reads every key from the environment (`{env:NAME}`): set `OMNIROUTE_API_KEY`,
`OLEAFLY_MCP_TOKEN`, `OSAURUS_API_KEY` and the other providers' keys in your shell. The omniroute model list is not
in the template: run `/sync-models omniroute` in opencode to fetch it (any provider in
`model-list-updater/config/providers.json` works the same way). It rewrites only that provider's `models` block, so
your comments and layout stay.

## From a clone

```bash
python3 build.py                        # build into build/ only
python3 build.py --install --dry-run    # what would change
python3 build.py --install              # install
python3 build.py --install --harness claude-code omp --opencode-dir /path/to/test-profile
python3 -m unittest discover tests      # tests
```

`personas/_shared.md` is appended to every agent's prompt (rules for all agents, such as one shell command per
call). Edit `personas/`, `skills/` and `opencode/`, never the installed copies: the next install overwrites agents and
skills.

## A persona

```yaml
---
name: robert
description: >-
  When to use this agent (all harnesses show it).
opencode:                 # opencode agent settings
  mode: all
  permissions: [...]      # only this agent's own rules; permissions.yml adds the shared ones
claude:                   # Claude Code subagent settings
  tools: Read, Grep, ...  # leave out for all tools
  skills: [astro-peer-review]   # preloaded when the subagent starts
omp: {}                   # oh-my-pi: tools and model, if any
---
The prompt, the same in every harness.
```

In Claude Code the agents are subagents; start a session as grace with `claude --agent grace`. In opencode grace is
the default agent. In oh-my-pi they are available to the `task` tool.

## Permissions (opencode)

`permissions.yml` holds the rules every agent shares; a persona lists only what it adds. opencode applies the last
rule that matches, so `build.py` writes them in this order:

1. shared defaults: read and search allowed, edits and shell denied except read-only commands (and `cd`), subagents only
   `explore`, browser tools ask, editor tools denied;
2. the agent's own rules;
3. shared rules that always win: aw allowed, the agent's own `.agents-workspace/agents/<name>/` and the workspace
   docs and decisions editable, the rest of `.agents-workspace/` (tasks, journal) asks (aw is the normal way; a hand
   edit is the fallback), `.env` files blocked.

| Agent | Edits | Shell | Launches |
|---|---|---|---|
| grace | own folder, workspace docs | read-only + aw | the seven specialists |
| jarvis | the project | everything; `git push` and `rm` ask, `sudo` denied | general, oracle (browser tools allowed) |
| leonardo | `*plan*.md`, `docs/` | read-only + aw | oracle |
| hypatia | the project | `tectonic` + read-only + aw; other commands ask | oracle, robert, thoth |
| robert, maestro | the project | read-only + aw | oracle |
| thoth | the project | read-only + aw | nobody |
| oracle | own folder, workspace docs | read-only + aw; other commands ask | nobody (web search, fetch and browser tools) |

Claude Code subagents get only a tool list (`claude.tools`), without per-path or per-command rules.

## Skills

| Skill | Used by |
|---|---|
| `orchestrate-tasks` | grace: plan as aw tasks, dispatch, check, record |
| `team-writing` | grace: the writing loop behind `/team-writing` (writer, robert and oracle in rounds, issues and claims as aw subtasks, thoth, your approval) |
| `team-review` | grace: the review behind `/team-review` (robert, jarvis when asked, oracle on claims; robert's referee report cleaned up by thoth, as an aw doc; findings stay open for `/team-writing --from`) |
| `team-debate` | grace: the moderator behind `/team-debate` (team agents, named roles or described personas argue in three acts; transcript, synthesis and proposed actions as an aw doc) |
| `astro-peer-review` | robert: critique framework, checklist, report format |
| `astro-review-threads` | robert: follow-up reviews, threads, co-author feedback |
| `astro-writing-reference` | hypatia: drafting modes, units, ADS, macros, referee responses, review loop |
| `oracle-protocol` | oracle: Seeker / Sentinel protocol, tiers, audit, log |
| `writing-style-guardrails` | everyone who writes prose; thoth's base contract |
| `brainstorming` | leonardo, jarvis, grace: find out what is wanted, compare approaches, approved design as an aw doc |
| `writing-plans` | leonardo, jarvis, grace: the plan as an aw doc, its steps as aw tasks |
| `verification-before-completion` | jarvis, grace: evidence before saying something works or is done |
| `diagrams` | everyone: when to draw, Mermaid first, then Graphviz, TikZ or SVG |

| `paper-retriever` | hypatia, oracle, robert: fetch and search papers (arXiv, ADS, Semantic Scholar, DOI) with BibTeX |
| `tectonic-latex` | hypatia: compile LaTeX with Tectonic |
| `jupyter-notebook` | jarvis, hypatia: work with `.ipynb` notebooks |
| `python-env-manager` | jarvis: Python work in isolated environments (uv first) |
| `humanizer` | writers: remove signs of AI writing from a text |
| `slidev`, `bento-slides` | slide decks (Slidev, single-file Bento) |
| `scratchpad` | quick throwaway explorations in `~/scratchpad/`, with `aw init` when a pad needs a workspace |
| `learn` | `/learn` only: a stateful learning plan for a new topic |
| `agent-learning` | lessons each agent keeps in `.agents-workspace/agents/<name>/lessons.md` |

`paper-retriever` gets its own virtual environment when installed (`.venv` inside the skill folder, with uv when
available); its `paper` command is `~/.agents/skills/paper-retriever/.venv/bin/paper`. Put API keys (`ADS_API_KEY`,
optional `S2_API_KEY`) in your shell environment; a `.env` in the installed folder also works and survives
reinstalls. Reinstalls also keep a skill's `.venv`.

Skills about opencode itself live in `opencode/skills/` and install into `~/.config/opencode/skills/` (only with
opencode):

| Skill | For |
|---|---|
| `model-list-updater` | `/sync-models <provider>`: fetch a provider's model list into `opencode.jsonc` (comments kept) |
| `command-creator` | write new opencode slash commands |

Not here: `opencode-skill-creator` is installed and updated by its plugin, which the base config lists (opencode
loads it at startup and the plugin puts the skill in `~/.config/opencode/skills/`). `debate_orchestrator` was replaced by the `team-debate` skill.

`brainstorming`, `writing-plans` and `verification-before-completion` are adapted from
[superpowers](https://github.com/obra/superpowers) (MIT); each folder has its `ORIGIN.md` (source commit and what
was changed) and `LICENSE.superpowers`. The brainstorming visual companion needs Node.js.

The workspace skill (`agents-workspace`) comes from [aw](https://github.com/mfouesneau/aw), not from here.

## Releasing

Write each change under "### Unreleased" below as you make it. Then:

```bash
python3 tools/release.py X.Y.Z      # names the changelog section, sets the version in build.py and install.sh,
                                    # rewrites SHA256SUMS, runs the tests
git add -A && git commit -m "dotagents X.Y.Z"
python3 tools/release.py --tag      # tags vX.Y.Z, or refuses and changes nothing
git push && git push --tags
```

`--tag` refuses on uncommitted changes, out-of-date release files, a version with no changelog section, an
existing tag or failing tests. It never commits or pushes. `tools/release.py --check` (run by the tests) fails when
a release file is out of date.

## Changes

### 0.8.0 (2026-12-15)
- `tools/release.py --tag`: tags the release only on a clean, committed tree with up-to-date release files, a
  changelog section and passing tests; never commits or pushes. `release.py X.Y.Z` now also runs the tests and
  says what comes next.
- `git branch` is allowed only in the forms that list (`git branch`, `-a`, `-r`, `-v`, `--list`, `--show-current`,
  `--contains`, `--merged`, `--no-merged`): `git branch <name>` created a branch. The same in the opencode base
  config's baseline.

### 0.7.0 (2026-12-15)
- `/debate` is now `/team-debate` (skill `team-debate`), like `/team-writing`.
- `/team-review` (skill `team-review`): one review pass without edits. robert reviews (jarvis when named), oracle
  checks the claims, robert writes a referee report and thoth cleans it up (an aw doc). Findings are unassigned
  subtasks of the review task; grace suggests other reviews worth having.
- `/team-writing --from <review task | file>`: start from an existing review (`/team-review`) or an outside one (a
  journal's referee report, co-authors' comments); the writer answers it first.
- Install moves what an earlier dotagents installed and this one no longer ships (agents, commands, skills with
  the marker) to the backup folder, so a renamed command does not linger under its old name.

### 0.6.1 (2026-12-14)
- `debate` 1.8: turn length is a guide (about 200, then 150 words): participants write a turn once, without
  counting words or rewriting to shorten it; the moderator appends each act to the transcript with its file tool,
  not with scripts. The turn prompt no longer says "do not edit any file" next to the instruction to write the turn
  to one.

### 0.6.0 (2026-12-14)
- `debate` 1.4: the moderator may check claims that only quote the subject files itself (others still go to
  oracle), and never adds a proposed action of its own; a follow-up it suggests goes in its reply, marked as its own.
- `debate` 1.5: how to dispatch a team agent in each harness (in oh-my-pi the `task` item needs `agent: "<name>"`,
  or a generic worker plays the name); team agents always post their own turns; run the debate in one go.
- `debate` 1.6: every participant posts its own turn, named roles and personas under their own name (a turn
  signed by grace is a fault you can see in the journal); the moderator never opens an earlier debate, never writes
  or rebuilds a turn, relays turns in full and never creates, checks or closes a claim subtask itself.
- `debate` 1.7: when an unfinished debate has the same question or subject, the moderator asks the user: new or
  resume <id>. It never decides alone; only a resume reads the earlier debate's files.
- `orchestrate-tasks` and `team-writing` name the agent in each harness's subagent call the same way; team-writing
  also runs in one go.

### 0.5.0 (2026-12-14)

- Every agent may `mkdir -p` its own workspace folder (`.agents-workspace/agents/<name>`, either path; no `..`).
- `debate` 1.2: the task is created first, so the draft, summary and turn files all carry its id
  (`debate-TASK-27.md`), and two debates never share a draft.
- Shared rules: `--by`/`--harness` only on aw commands that change something (`aw show --by …` was an error).
- `debate` 1.3: a claim already checked in the workspace is cited by its id, not checked again.

### 0.4.0 (2026-12-14)
- The frontmatter reader in `build.py` accepts a `# comment` after any value, inline `{ … }` and `[ … ]` rules
  included, and names the file and line when a value cannot be read.
- `debate` skill and `/debate` for every harness, replacing `debate_orchestrator`: a question, files or both;
  participants are team agents (default maestro, jarvis, robert), named roles (skeptic, referee, newcomer, user,
  advocate) or personas described on request, each its own subagent; positions, N rebuttal rounds,
  recommendations. Each turn is a comment by its author, the task description is the moderator's running summary,
  the transcript and synthesis are an aw doc, and proposed actions become tasks only when the user picks them.
  grace may start the `general` subagent (opencode) for named roles and described personas.
- `personas/_shared.md`: files and folders are made with the file tools, not `mkdir`/`touch`/`cp`/`mv` (denied to
  agents with a read-only shell; the file tools create folders themselves).
- `personas/_shared.md`: every `aw` command carries `--by` and `--harness` (opencode does not pass the harness to
  shell commands, so the journal said `unknown`).
- Fewer permission prompts around aw: agents run `aw` by name and never `cd` to the project (shared rules); the
  full-path forms `/Users/*/.local/bin/aw` and `/home/*/.local/bin/aw` are allowed; the opencode base config's
  baseline allows `aw` for opencode's built-in agents and the `general` subagent.
- Agents may write to their own workspace folder, the workspace docs and decisions by absolute path too (only the
  path from the project folder matched before, so grace could not write its debate draft); the same for leonardo's
  `docs/`.
- Text for aw goes in single quotes, or in a file for long text (`aw comment --file`, `--description-file`,
  aw 1.5.0): a comment with a Markdown code span in double quotes was denied, because the shell runs backticks.
  The team-writing and debate templates follow this; debate turns are posted from a file, word for word. Needs
  aw 1.5.0 or later.

### 0.3.0 (2026-12-14)

- `/team-writing` for Claude Code and oh-my-pi too. Slash commands have their own source folder, `commands/`
  (one body, settings per harness), and are written for every harness found, updated on each install like the
  agents. In Claude Code and oh-my-pi the command runs in the current session, which orchestrates and records as
  grace; opencode runs it as grace.

### 0.2.0 (2026-12-14)

- `team-writing` skill (grace) and the opencode `/team-writing` command: the team writing loop. Existing text is
  reviewed first; robert's issues and oracle's claims are subtasks of the piece; thoth does a final pass; the user
  approves. Hand-overs go by reassigning, In Progress means an agent is on the item, records are one field
  per line, and grace lists what needs the user on the piece, highest priority first.
- Every agent may `cd` in the shell (opencode): a `cd <dir> && …` chain was denied as a whole; the rest of the
  chain is still checked.
- `personas/_shared.md`, appended to every agent's prompt: one shell command per call, no `echo` separators or
  needless `cd` (a chain is denied when one command in it is not allowed).
- Read-only shell commands can no longer write through a redirect (`cat x > file` ran under the `cat *` rule):
  `*>*` is denied after the read-only allows.
- The same for the other ways a read-only command can change files or run programs: `find -delete/-exec/-ok/
  -fprint/-fls`, `rg --pre`, `git branch` delete/rename/copy, `git diff --output`.

### 0.1.1 (2026-12-14)

An opencode base-config file that is a link, even a broken one, now counts as yours: it is kept, or with
`--replace-config` moved to the backup, and never written through.

### 0.1.0 (2026-12-14)

First release, from the former agents-config folder: eight agents for opencode, Claude Code and oh-my-pi; 20 shared
skills; the opencode base config; `install.sh`; harness detection. Agents and skills installed by agents-config are
recognised as this repo's and updated in place.

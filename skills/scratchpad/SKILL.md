---
name: scratchpad
description: "Use when starting a new exploration, experiment, or brainstorming session. Creates an isolated project folder in the global scratchpad workspace with a seeded README.md for rapid, low-friction idea development that prioritizes speed over long-term sustainability."
version: 1.0.0
author: MF
license: MIT
---

# Scratchpad

## Overview

A **global scratchpad workspace** for rapid experimentation, brainstorming, and preliminary research. Each idea gets its own isolated folder — no shared state, no rigid architecture, just enough structure to resume later.

The mindset is high entropy: speed and exploration first, documentation second, sustainability never.

## Workspace Layout

All pads live under a single root directory:

```
<SCRATCHPAD_ROOT>/
├── YYYY-MM-DD-experiment-name/
│   ├── README.md          # Goal, stack, success criteria, progress
│   ├── .agents-workspace/ # Optional: multi-agent coordination
│   ├── .git/              # Optional: git setup
│   └── …                  # Free-form: code, notes, data, whatever
└── …
```

Default root: `~/scratchpad/`. Override via the `SCRATCHPAD_ROOT` environment variable.

## When to Use

Invoke this skill when the user:

- Says "new pad", "scratchpad", "start an experiment", "brainstorm", "quick exploration"
- Wants to explore an idea before committing to a full project
- Needs a throwaway space for research or prototyping
- Wants multi-agent coordination for a lightweight exploration (via `.agents-workspace/`)

**Don't use for:** production projects, version-controlled work that needs CI/CD, formal review gates, or anything requiring long-term maintenance from day one.

## Creating a New Pad

### Step 1 — Name the Pad

Format: `YYYY-MM-DD-short-description` (lowercase, hyphens, max ~50 chars).

| Pattern                     | Example                      | When to Use                  |
|-----------------------------|------------------------------|------------------------------|
| `YYYY-MM-DD-description`    | `2026-06-02-rag-chunking`    | Research, experiments        |
| `YYYY-MM-DD-description-v2` | `2026-06-02-rag-chunking-v2` | Iteration on an existing pad |
| `YYYY-MM-DD-braindump`      | `2026-06-02-braindump`       | Unstructured brainstorming   |

Name the question, not the hoped-for outcome: `rag-chunking` beats `rag-fix`.
The name of the pad can also result from a first description of the experiment by the user.

### Step 2 — Create the Folder

```bash
SCRATCHPAD_ROOT="${SCRATCHPAD_ROOT:-$HOME/scratchpad}"
mkdir -p "$SCRATCHPAD_ROOT/YYYY-MM-DD-experiment-name"
```

### Step 3 — Seed the README.md

Write a minimal README.md inside the new folder. Target: five minutes from idea to first line of code.

```markdown
# YYYY-MM-DD Experiment Name

## Goal
What is being tested, built, or discussed. One or two sentences.

## Stack
- Language:
- Libraries / tools:

## Success Criteria
- [ ] Definite "done" signal one
- [ ] Definite "done" signal two

## Current State / Progress
<!-- Update this section as work progresses -->
- **YYYY-MM-DD HH:MM** — Started. Initial approach: …
```

### Step 4 (Optional) — Initialize the agents workspace

Only if the exploration spans sessions or several agents:

```bash
cd "$SCRATCHPAD_ROOT/YYYY-MM-DD-experiment-name"
aw init --by user --name "YYYY-MM-DD-experiment-name"
```

Then follow the `agents-workspace` skill (tasks, docs and decisions through aw). All workspace state lives inside the pad — deleting the pad deletes the workspace state.

### Complete Creation Workflow

```bash
SCRATCHPAD_ROOT="${SCRATCHPAD_ROOT:-$HOME/scratchpad}"
PAD_NAME="YYYY-MM-DD-experiment-name"
PAD_DIR="$SCRATCHPAD_ROOT/$PAD_NAME"

mkdir -p "$PAD_DIR"
cat > "$PAD_DIR/README.md" << 'README_EOF'
# PAD_NAME

## Goal


## Stack


## Success Criteria
- [ ]

## Current State / Progress
- **YYYY-MM-DD HH:MM** — Created pad.
README_EOF

echo "Pad ready: $PAD_DIR"
```

Replace `PAD_NAME` and the placeholder sections with real content.

## Listing Existing Pads

```bash
ls -1t "${SCRATCHPAD_ROOT:-$HOME/scratchpad}/"
```

Shows pads in reverse chronological order (newest first). Useful for resuming a previous thread.

## Subcommands

These are quick actions for managing and resuming pads.

### `list`

List all pads with a one-line summary derived from each pad's README.

```bash
SCRATCHPAD="${SCRATCHPAD_ROOT:-$HOME/scratchpad}"
for pad in $(ls -1t "$SCRATCHPAD" 2>/dev/null); do
  readme="$SCRATCHPAD/$pad/README.md"
  if [ -f "$readme" ]; then
    goal=$(grep -m1 '^## Goal' "$readme" | sed 's/^## Goal//')
    [ -z "$goal" ] && goal="(no goal set)"
    echo "$pad  $goal"
  else
    echo "$pad  (no README.md)"
  fi
done
```

### `summary <pad-name>`

Print the full README.md of a pad, plus a file tree of its contents. Use this to recall what a pad was about before restoring it.

```bash
SCRATCHPAD="${SCRATCHPAD_ROOT:-$HOME/scratchpad}"
PAD="$1"
echo "=== README.md ==="
cat "$SCRATCHPAD/$PAD/README.md"
echo ""
echo "=== Files ==="
find "$SCRATCHPAD/$PAD" -not -name 'README.md' | sort
```

### `restore <pad-name>`

Print the cd command to jump into a pad and re-read its README context. Useful for telling the agent "pick up where we left off."

```bash
SCRATCHPAD="${SCRATCHPAD_ROOT:-$HOME/scratchpad}"
PAD="$1"
echo "cd $SCRATCHPAD/$PAD"
echo ""
echo "--- README context ---"
cat "$SCRATCHPAD/$PAD/README.md"
```

### `delete <pad-name>`

Remove a pad and all its contents. Requires confirmation.

```bash
SCRATCHPAD="${SCRATCHPAD_ROOT:-$HOME/scratchpad}"
PAD="$1"
if [ -d "$SCRATCHPAD/$PAD" ]; then
  read -p "Delete pad '$PAD' and all contents? [y/N] " ans
  [ "$ans" = "y" ] && rm -rf "$SCRATCHPAD/$PAD" && echo "Deleted."
else
  echo "Pad not found: $PAD"
fi
```

## Session Isolation Rules

**Each pad is a universe. Strict independence at all times.**

- No shared virtualenvs, caches, data files, or installed packages across pads
- No assumptions about what was set up in a previous pad
- No linking between pad directories
- Agents entering a pad should read its `README.md` first, and nothing else from the scratchpad root, before making changes
- Deleting a pad must not break any other pad or project

## Multi-Agent Coordination

When a pad needs multiple agents:

1. Run `aw init --by user` in the pad, at creation or later
2. Put the exploration's goal and context in the pad's `README.md` (and, if it grows, an `aw doc`)
3. Follow the `agents-workspace` skill: tasks, docs and decisions through aw; each agent's notes in `.agents-workspace/agents/<name>/`

Workspace state is **scoped to the pad**. It is not shared with other pads or with any project outside the scratchpad.

## Cleanup

Pads are **not automatically cleaned up**. The user is responsible for periodic review.

When a pad has served its purpose:
- Move to an archive location if it contains useful reference material
- Delete if truly disposable
- Prune old, unneeded pads periodically — the scratchpad root should not grow unchecked

## Common Pitfalls

1. **Creating pads inside a real project directory**. Scratchpad pads are self-contained at the scratchpad root. Working inside `/home/user/my-project/` is not a scratchpad pad.

2. **Writing a README novel**. The goal is five minutes to start. One paragraph per section. Detail comes later, if needed.

3. **Forgetting session isolation**. Installing `uv pip install X` in one pad does not make it available in another. Document environment setup in the pad's own `README.md → Stack` section.

4. **Over-using `.agents-workspace/`**. Only initialize it when you actually need multi-agent coordination. One-off explorations don't need it.

5. **Naming pads after outcomes, not questions**. `rag-chunking` (what you're trying) beats `rag-fix` (what you hope to get).

## Verification Checklist

- [ ] Scratchpad root exists at `~/scratchpad/` (or `$SCRATCHPAD_ROOT`)
- [ ] Pad folder uses `YYYY-MM-DD-description` naming and lives at the scratchpad root
- [ ] `README.md` seeded with Goal, Stack, Success Criteria, Current State
- [ ] `.agents-workspace/` initialized only if multi-agent coordination is needed
- [ ] No cross-pad assumptions in any setup or documentation
- [ ] User can `cd` into the pad and start working immediately

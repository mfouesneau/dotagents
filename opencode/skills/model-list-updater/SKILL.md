---
name: model-list-updater
description: "Update the model list for any provider in opencode.jsonc by querying the provider's /v1/models API. Use when the user says 'update models', 'sync models', 'refresh model list', 'what models are available', or when a provider has outdated or missing models. Also use when setting up a new provider to auto-discover its model catalog."
version: 1.0.0
author: MF
license: MIT
---

# Model List Updater

Fetches available models from a provider's `/v1/models` endpoint (OpenAI-compatible)
and updates the model list in `~/.config/opencode/opencode.jsonc`.

## When to Use

Invoke this skill when the user:

- Says "update models", "sync models", "refresh model list"
- Wants to know what models a provider offers
- Has a provider with outdated or missing models in the picker
- Is setting up a new provider and wants to auto-discover its catalog

**Don't use for:** OmniRoute (it has its own plugin with live sync), or providers that don't expose a `/v1/models` endpoint.

## Prerequisites

- Python 3.9+ (uses `typing` module for type hints)
- Provider API key set in environment variable
- Provider must expose an OpenAI-compatible `/v1/models` endpoint

**Note:** This script assumes OpenAI-compatible endpoints. Anthropic-style
pagination (cursor-based, 20 models/page) is not yet supported — a future
version would need to handle `has_more` / `after_id` response fields.

## Usage

```bash
# Sync a specific provider
~/.config/opencode/skills/model-list-updater/scripts/sync-models.py --provider gwdg-ai-academiccloud

# Sync all configured providers
~/.config/opencode/skills/model-list-updater/scripts/sync-models.py --all

# List configured providers
~/.config/opencode/skills/model-list-updater/scripts/sync-models.py --list
```

## Workflow

1. **Identify the provider** — ask the user which provider to sync, or use `--all`
2. **Run the script** — `python ~/.config/opencode/skills/model-list-updater/scripts/sync-models.py --provider <name>`
3. **Report results** — show the diff (added/removed/unchanged models)
4. **Remind to restart** — OpenCode only reads config at startup

## Configuration

Provider configs live in `config/providers.json` inside this skill directory.

The script can also read directly from `opencode.jsonc` if no separate config
exists — it uses the `provider.<name>.options.baseURL` and `apiKey` fields.

### Config format

```json
{
  "providers": {
    "provider-name": {
      "base_url": "https://api.example.com/v1",
      "env_key": "MY_API_KEY",
      "endpoint": "/models",
      "name_field": "id",
      "filter": null
    }
  }
}
```

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `base_url` | Yes | — | Provider API base URL (e.g. `https://api.example.com/v1`) |
| `env_key` | Yes | — | Environment variable name holding the API key (e.g. `MY_API_KEY`) |
| `endpoint` | No | `/models` | Model list endpoint path |
| `name_field` | No | `id` | Which API response field to use as display name |
| `filter` | No | `null` | Regex pattern — models matching this are excluded |
| `comment` | No | — | Human-readable note (ignored by script) |

## Features

- **Disk cache fallback** — saves last successful fetch to `~/.local/share/opencode/model-cache/`
  so models are available even if the API is temporarily down
- **Diff reporting** — shows added, removed, and unchanged models
- **Generic** — works with any OpenAI-compatible provider
- **No dependencies** — uses only Python stdlib (urllib, json)

## Adding a New Provider

There are two ways to add a provider:

### Option A: opencode.jsonc only (minimal)

If the provider is already configured in `opencode.jsonc` with a `baseURL` and `apiKey`,
the script can sync it directly — no separate config needed:

```bash
# 1. Make sure the provider is in opencode.jsonc:
#    "my-provider": {
#      "options": {
#        "baseURL": "https://api.example.com/v1",
#        "apiKey": "{env:MY_API_KEY}"
#      }
#    }

# 2. Set the API key
export MY_API_KEY="sk-..."

# 3. Sync
~/.config/opencode/skills/model-list-updater/scripts/sync-models.py --provider my-provider
```

This uses the default settings: fetches from `/v1/models`, uses `id` as display name, no filtering.

### Option B: config/providers.json (advanced)

For custom settings (display name field, exclusion filters, non-standard endpoints),
add an entry to `config/providers.json` inside this skill directory:

```json
{
  "providers": {
    "my-provider": {
      "base_url": "https://api.example.com/v1",
      "env_key": "MY_API_KEY",
      "endpoint": "/models",
      "name_field": "id",
      "filter": "^(embed|rerank)-",
      "comment": "My provider — skips embedding/reranking models"
    }
  }
}
```

Then sync:
```bash
~/.config/opencode/skills/model-list-updater/scripts/sync-models.py --provider my-provider
```

### Verifying your setup

```bash
# List all configured providers and where they're defined
~/.config/opencode/skills/model-list-updater/scripts/sync-models.py --list

# Test sync
~/.config/opencode/skills/model-list-updater/scripts/sync-models.py --provider my-provider
```

## File Structure

The `/sync-models` command is installed separately (dotagents `opencode/commands/sync-models.md`).

```
model-list-updater/
├── SKILL.md              # Skill definition
├── scripts/
│   ├── sync-models.py    # The sync script
│   └── jsonc_edit.py     # Reads opencode.jsonc and writes only the model lists back (comments kept)
├── config/
│   └── providers.json    # Provider configs (optional)
└── references/           # (reserved for future docs)
```

Runtime data (cache) goes to the standard data directory:
```
~/.local/share/opencode/model-cache/
└── <provider-name>.json  # Last successful fetch per provider
```

## Installation

Clone or copy this skill to `~/.config/opencode/skills/model-list-updater/`.

### Install the `/sync-models` command

The command file (`sync-models.md`) must be linked or copied into OpenCode's
commands directory to enable the `/sync-models` slash command:

```bash
# Symlink (recommended — stays in sync with the skill repo)
ln -s ~/.config/opencode/skills/model-list-updater/sync-models.md \
      ~/.config/opencode/commands/sync-models.md

# Or copy
cp ~/.config/opencode/skills/model-list-updater/sync-models.md \
   ~/.config/opencode/commands/sync-models.md
```

After installing, restart OpenCode to pick up the new command.

### Adding providers

See [Adding a New Provider](#adding-a-new-provider) above.

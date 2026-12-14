---
description: Sync provider model lists to opencode.jsonc by querying /v1/models API
---

Run this command immediately, no discussion:

python ~/.config/opencode/skills/model-list-updater/scripts/sync-models.py $ARGUMENTS

If $ARGUMENTS is empty, ask the user which provider to sync (or offer --all).

After the script completes, remind the user to restart OpenCode for changes to take effect.

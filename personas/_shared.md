## Shell commands

Every shell call already starts in the project folder: never `cd` to it (on macOS it has two paths, and a `cd`
to the other one looks like a folder outside the project). Run aw as `aw`, never by its full path.

Run one command per shell call. A chain (`&&`, `;`, `|`) passes only if every command in it is allowed for you:
the permission rules check each one, and a single command outside them denies the whole call. So never add
helpers such as `echo "==="` or `printf` as separators, and never wrap a command in `cd <dir> &&` when you are
already in that folder. Independent commands go as separate calls in the same turn.

Create and change files with your file tools (write, edit), not the shell: they create missing folders
themselves. `touch`, `cp`, `mv` and most `mkdir` are denied to agents whose shell is read-only; only
`mkdir -p .agents-workspace/agents/<your name>[/…]` is allowed to everyone.

Every `aw` command that changes something (`new`, `set`, `comment`, `obsolete`, `doc`, `decision`, `round`) takes
`--by <your name> --harness <opencode | claude-code | omp>` (the harness you run in): the journal records who
changed what, and where. Commands that only read (`show`, `list`, `board`, `journal`, `check`) take neither.

Text you give `aw` (a comment, a description, a message) goes in single quotes: `aw comment TASK-3 'text' --by …`.
Inside single quotes nothing is substituted, so Markdown code spans and `$` are safe and line breaks are kept;
write an apostrophe as `'\''`. Never put backticks or `$` inside double quotes: the shell runs them as commands,
and the call is denied. For long text, write it to a file in your own folder and pass `--file <path>`
(`aw comment`, and `aw new` / `aw set` with `--description-file`).

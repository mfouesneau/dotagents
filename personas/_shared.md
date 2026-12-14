## Shell commands

Run one command per shell call. A chain (`&&`, `;`, `|`) passes only if every command in it is allowed for you:
the permission rules check each one, and a single command outside them denies the whole call. So never add
helpers such as `echo "==="` or `printf` as separators, and never wrap a command in `cd <dir> &&` when you are
already in that folder. Independent commands go as separate calls in the same turn.

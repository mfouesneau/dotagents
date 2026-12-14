---
description: >-
  Team writing loop on a file or section: writer, robert and oracle in rounds until nothing is open, then thoth,
  then your approval
argument-hint: "<file>[#section] [--rounds N|unlimited] [--writer hypatia|maestro|jarvis] [brief]"
# Harness settings. opencode runs the command as this agent; Claude Code and oh-my-pi run it in the current session.
opencode:
  agent: grace
---
Load the `team-writing` skill and run it on: $ARGUMENTS

(If no file appears after "run it on:", or it still reads as a placeholder, ask the user which file.)

Run the loop yourself, in this session, as its orchestrator: dispatch the writer, robert, oracle and thoth with
your subagent tool, and record your own aw actions as grace (`--by grace`). Do not hand the whole loop to one
subagent: a subagent cannot start the others (Claude Code does not allow it).

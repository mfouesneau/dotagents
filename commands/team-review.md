---
description: >-
  Review a file or section without changing it: robert (and jarvis when asked) review, oracle checks the claims,
  robert writes a referee report, thoth cleans it up
argument-hint: "<file>[#section] [--with jarvis] [brief: venue, purpose, focus]"
# opencode runs the command as this agent; Claude Code and oh-my-pi run it in the current session.
opencode:
  agent: grace
---
Load the `team-review` skill and run it on: $ARGUMENTS

(If no file appears after "run it on:", or it still reads as a placeholder, ask the user which file.)

Run it yourself, in this session, as its organiser: dispatch robert, oracle, jarvis if named, and thoth with your
subagent tool, and record your own aw actions as grace (`--by grace`). Do not hand the whole review to one
subagent: a subagent cannot start the others (Claude Code does not allow it).

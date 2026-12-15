---
description: >-
  Debate a question, a document or both: participants argue in three acts, you get a transcript, a synthesis and
  proposed actions to pick from
argument-hint: "\"<question>\" [--on <file> …] [--with a,b,\"a described persona\"] [--rounds N]  |  <file> [--with …]"
# opencode runs the command as this agent; Claude Code and oh-my-pi run it in the current session.
opencode:
  agent: grace
---
Load the `team-debate` skill and moderate a debate on: $ARGUMENTS

(If nothing appears after "on:", or it still reads as a placeholder, ask the user for the question or the file.)

Moderate it yourself, in this session: dispatch each participant with your subagent tool and record your own aw
actions as grace (`--by grace`). Do not hand the whole debate to one subagent: a subagent cannot start the others
(Claude Code does not allow it).

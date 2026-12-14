---
name: orchestrate-tasks
description: >-
  Plan multi-step work as aw tasks and dispatch it to specialist subagents (jarvis, leonardo, oracle, hypatia,
  robert, maestro, thoth), checking each result before it counts as done. Use when a request needs two or more
  specialists, steps with dependencies, or parallel work. Not for single-step requests: delegate those directly.
version: 3.0.0
---

# Orchestrate tasks

The plan is the project's aw tasks (load the `agents-workspace` skill for the commands). There is no other
tracker: no plan file, no kanban, no second list. Every aw command takes `--by <you> --harness <harness>`.

```mermaid
flowchart LR
  R[aw round] --> P[plan: aw new]
  P --> D[dispatch ready tasks]
  D --> C{result meets<br/>acceptance?}
  C -- yes --> F[aw set ... -s Done]
  C -- no --> X[one follow-up, or Blocked / Help Needed]
  F --> R
  X --> R
```

## 1. Round

Start every round with `aw round --by <you> --harness <harness>`. Tasks change between rounds: the user and
other agents add, edit, reassign or finish them. Their change wins; adapt the plan to it, never undo it.

## 2. Plan

Break the request into tasks, one `aw new` each:

```
aw new "<goal in a few words>" -a <owner> --ac "<check 1>" --ac "<check 2>" [-p <parent>] [--dep <ids>] -d "<inputs, context>"
```

- `owner`: one agent from the delegation table in your agent prompt.
- Acceptance criteria are how you will check the result; write them so a yes/no answer is possible.
- Use `-p` to group the steps of one request under a parent task, `--dep` for order.
- Check for cycles: every task must be reachable from one with no dependencies.

## 3. Dispatch

For each task whose dependencies are Done, call your harness's subagent tool with the owner as the agent
(`subagent` in opencode; `Agent` with `subagent_type: <owner>` in Claude Code; `task` with `agent: "<owner>"` in each
item of `tasks` in oh-my-pi, where leaving it out starts a generic worker instead) and a prompt that stands on its
own; subagents do not see this conversation:

```
Task: <TASK-ID> <title>
Goal: <one sentence>
Context and inputs: <what it needs: files, data, earlier results>
Acceptance criteria: <the task's criteria>
Record your work with aw as yourself: claim the task (aw set <TASK-ID> -a <you> -s "In Progress"),
comment on progress, tick criteria you met (--check-ac N) and write --summary (what, files, commits).
Leave the status In Progress: the orchestrator checks the result and sets Done.
Return: <exact shape of the answer you want back>
```

Launch independent tasks in the same turn so they run in parallel.

## 4. Check and record

When a subagent returns:

1. Check the result against the acceptance criteria yourself (read the files, run the check). Never set Done on
   a summary alone.
2. Meets them: `aw set <id> -s Done -m "checked: <how>"`. aw refuses Done until every criterion is ticked and a
   summary exists; tick or summarise only what you verified.
3. Falls short: one focused follow-up to the same agent, then `-s Blocked` (waiting on something) or
   `-s "Help Needed"` (waiting on the user, with the question in `-m`).
4. Dispatch the tasks that are now unblocked, then start the next round.

## 5. Report

When every task is Done, Blocked or Help Needed, reply: the overall result first, one line per task (ID, owner,
outcome), then what needs the user. `aw board` shows the same state to anyone later.

Before the session ends, hand off (`aw handoff`), so the next session can continue from the workspace alone.

## Do not

- Do the work yourself instead of dispatching it.
- Edit task files or the journal by hand.
- Set Done on a result you did not check.
- Keep plan state anywhere but aw tasks.

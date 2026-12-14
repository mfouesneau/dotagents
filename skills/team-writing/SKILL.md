---
name: team-writing
description: >-
  Run the team writing loop on a piece of prose (a file, or one section of it): a writer drafts or revises, robert
  reviews and oracle fact-checks in parallel, round after round until nothing is open, then thoth does a final pass
  and the user approves once. Every review issue and every claim is an aw subtask of the piece. Use when the user
  runs /team-writing or asks the team to write, revise or check a piece together. For grace.
version: 0.2.0
---

# Team writing

You run the loop; you do not write, review or check the text yourself. The `agents-workspace` skill has the aw
commands; every one takes `--by grace --harness <harness>`. Dispatch with your harness's subagent tool, as in
`orchestrate-tasks` (prompts that stand on their own: subagents do not see this conversation).

```mermaid
flowchart TD
  S["1. set up: piece task, writer, start commit"] --> E{"text exists?"}
  E -- no --> D["writer: first draft"]
  D --> R
  E -- yes --> R["2a. robert: issues ∥ oracle: claims"]
  R --> C{"2b. open items?"}
  C -- "yes, rounds left" --> W["2c. writer: answer every open item"]
  W --> R
  C -- "yes, last round" --> U["3. disputes to the user"]
  C -- no --> T["4. thoth final pass"]
  T --> A["5. user approves"]
```

## Input

`/team-writing <file>[#<section heading>] [--rounds N|unlimited] [--writer hypatia|maestro|jarvis] [brief]`

- No file: ask for it. A section: every agent works inside that section only.
- Rounds: 3 by default. Brief: what the user wants (new draft, revision, audience, length); none means "revise for
  correctness and clarity".

## 1. Set up

1. `aw round`.
2. Writer, unless given: hypatia for papers, proposals and astronomy prose; maestro for explanations, guides and
   teaching text; jarvis for methods, data and code descriptions. Reviewers are always robert and oracle; thoth
   does the last pass.
3. Note the start point: `git log -1 --format=%H` and `git status --short <file>` (uncommitted changes in the file:
   tell the user and ask whether to go on).
4. The piece task, owned by you:
   ```
   aw new "Team writing: <file>[#section]" -a grace -l team-writing \
     --ac "Every subtask of this task (its issues and claims) is Done" --ac "Thoth final pass done" \
     -d "Brief: <brief>. Writer: <writer>. Rounds: <N>. Start: <commit>"
   aw set <PIECE> -s "In Progress"
   ```

## 2. One round (k = 1, 2, …)

A round is one review of the text (2a), then, if items are open and rounds are left, one writer pass that
answers them (2c). Existing text: round 1 starts with the review. No text yet (an empty file or a new one):
the writer writes a first draft before round 1, with the brief and no items.

Items are subtasks of the piece (`<PIECE>.1`, `<PIECE>.2`, …), labelled `issue` (robert) or `claim` (oracle),
plus `round-<k>` for the round that raised them. Their status is the state of the discussion:

| Status | Means | Set by |
|---|---|---|
| To Do | open, the writer must act | robert, oracle |
| In Progress | the writer changed the text or answered; the reviewer must judge | writer |
| Done | the reviewer accepts | robert, oracle |
| Help Needed | still disputed after the last round: the user decides | you |

### 2a. Review: robert and oracle, in parallel

Before dispatching oracle, list the claims yourself: read the text (round 1: all of it, or the section; later rounds: what the writer
changed since the last review, `git diff`) and pick each sentence that states a checkable fact: a number, a result, a
citation, a property of the code or data, a statement about the literature. One subtask per claim, no judgement:

```
aw new "Claim: <few words>" -p <PIECE> -a oracle -l claim,round-<k> \
  -d "<file>, section <heading>: \"<the sentence, quoted>\""
```

Then dispatch both in the same turn.

Robert:
```
Piece: <PIECE> <file>[#section]. Round <k> of <N>. Review the current text (argument, method, clarity, what is
missing) with your astro-peer-review framework. Issues are aw subtasks, not a review thread file.
1. Items waiting on you (In Progress, label issue): <ids>. Read the writer's comment and the text. Accept:
   aw set <id> -s Done -m "<why>" --by robert. Not resolved: aw comment <id> "<why not>" --by robert, then
   aw set <id> -s "To Do" --by robert.
2. New issues, one subtask each, only what matters:
   aw new "<issue in a few words>" -p <PIECE> -a <writer> -l issue,round-<k> --priority high|medium|low \
     -d "Where: <section>, \"<quoted words>\". Problem: <…>. Suggested change: <…>" --by robert
Do not edit the file. Return: counts (accepted, reopened, new) and the new ids.
```

Oracle (impartial: it gets the claims and where they are, never the writer's reasoning or comments):
```
Check these claims: <ids>. Read each with aw show <id>; the claim and its place are in the description.
Check against the sources it depends on: project files (data, results, code), references, the literature.
Supported: aw set <id> -s Done -m "<source: file and line, or reference>" --by oracle.
Not supported or wrong: aw comment <id> "<what the source says, with the source>" --by oracle, then
  aw set <id> -a <writer> -s "To Do" --by oracle.
Cannot be checked: same as not supported, saying what source is missing.
Also judge the writer's answers on claims waiting on you (In Progress, label claim): <ids>.
Do not edit the file. Return: one line per claim (id, verdict, source).
```

### 2b. Open items?

`aw list --json`, keep only this piece's subtasks: ids that start with `<PIECE>.`. Other tasks in the project,
whatever their status, do not count. Open = any status but Done.

- Nothing open: go to 4.
- Open and k < N: 2c, then the next round (2a).
- Open and k = N: go to 3.

### 2c. Writer

Dispatch the writer with the open items (for the first draft, before round 1: the brief, items "none (first
draft)"):

```
Piece: <PIECE> <file>[#section]. Round <k> of <N>. Brief: <brief>.
Write directly in the file[, inside section "<section>" only]. Follow writing-style-guardrails.
Open items for you: <ids, or "none (first draft)">. Read each: aw show <id>.
For each: change the text, or argue that it should stay. Then
  aw comment <id> "<what you changed, quoting the new sentence; or why it stays>" --by <you>
  aw set <id> -s "In Progress" --by <you>
Do not create, close or reassign items. Do not commit.
Return: the items you handled (one line each) and any section you rewrote.
```

## 3. Disputes to the user

For each item still open after the last round, `aw comment <id>`, then `aw set <id> -s "Help Needed" -m "decide:
<the question>"`. The comment depends on the item:

- answered by the writer and not accepted (a dispute): both positions side by side, the writer's last answer and
  the reviewer's last reason, one line each;
- raised in the last review, never seen by the writer: "new in round <N>, not answered", with the reviewer's
  reason. Set the piece `Help Needed` too and tell the user which items wait on them. When the user has decided
(Done, or a comment saying what to do), run one more writer pass and review for the items they sent back, then go on.

## 4. Thoth final pass

```
Piece: <PIECE> <file>[#section]. Final pass: apply writing-style-guardrails and any journal or house rules the
brief names, directly in the file. Change wording only, never a number, claim, citation or meaning.
Record: aw comment <PIECE> "<what you changed>" --by thoth. Do not commit.
Return: the kinds of change and how many.
```

Check that no number or citation changed (`git diff` on the thoth pass), then tick both criteria with
`aw set <PIECE> --check-ac 1 --check-ac 2`.

## 5. The user approves

```
aw set <PIECE> -s "Help Needed" --summary "<rounds run; items raised, accepted, decided by you; files>" \
  -m "ready for your approval: git diff <start> -- <file>"
```

Reply to the user: the result, rounds used, items by kind and outcome, and how to see the change (the diff
command). The user approves by setting the piece Done, or sends it back with a comment; then run another round.
Never commit for the user.

## Do not

- Write, review or fact-check yourself; list claims without judging them.
- Give oracle the writer's reasoning or robert's review.
- Close an item that its reviewer did not accept; set Help Needed instead, after the last round.
- Run more rounds than the user set, or keep loop state anywhere but aw.

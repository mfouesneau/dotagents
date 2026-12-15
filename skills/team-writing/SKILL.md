---
name: team-writing
description: >-
  Run the team writing loop on a piece of prose (a file, or one section of it): a writer drafts or revises, robert
  reviews and oracle fact-checks in parallel, round after round until nothing is open, then thoth does a final pass
  and the user approves once. Every review issue and every claim is an aw subtask of the piece. Use when the user
  runs /team-writing or asks the team to write, revise or check a piece together. For grace.
version: 0.6.0
---

# Team writing

You run the loop; you do not write, review or check the text yourself. The `agents-workspace` skill has the aw
commands; every one takes `--by grace --harness <harness>`. Dispatch with your harness's subagent tool, as in
`orchestrate-tasks`: each agent as itself (in oh-my-pi, `agent: "<name>"` in each `task` item), with prompts that
stand on their own, since subagents do not see this conversation. Run the loop in one go, from set-up to the user's
approval; stop only to wait for agents or for the user.

```mermaid
flowchart TD
  S["1. set up: piece task, writer, start commit"] --> F{"--from a review?"}
  F -- "yes: its points are the first items" --> W
  F -- no --> E{"text exists?"}
  E -- no --> D["writer: first draft"]
  D --> R
  E -- yes --> R["2a. robert: issues ∥ oracle: claims"]
  R --> C{"2b. open items?"}
  C -- "yes, rounds left" --> W["2c. writer: answer every open item"]
  W --> R
  C -- "yes, last round" --> U["3. items for the user,<br/>high priority first"]
  C -- no --> T["4. thoth final pass"]
  T --> A["5. user approves"]
```

## Input

`/team-writing <file>[#<section heading>] [--rounds N|unlimited] [--writer hypatia|maestro|jarvis]
[--from <review task | file>] [brief]`

- No file: ask for it. A section: every agent works inside that section only.
- Rounds: 3 by default. Brief: what the user wants (new draft, revision, audience, length); none means "revise for
  correctness and clarity".
- `--from`: start from a review that already exists, so the writer answers it first (set-up step 5):
  - a review task (`/team-review` made it): its open issues and claims;
  - a file with an outside review (a journal's referee report, co-authors' comments): its points.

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
     -d 'Team writing piece.
   **Brief**: <brief>
   **Writer**: <writer>; reviewers robert (issues) and oracle (claims); final pass thoth
   **Rounds**: <N>
   **Start**: <commit>'
   aw set <PIECE> -s "In Progress"
   ```
5. With `--from`, the given review becomes the writer's first items, and the loop starts with the writer (2c)
   instead of a review; rounds count from the review that follows.
   - A review task `<REVIEW>`: every open subtask (not Done) is taken over: `aw set <id> -a <writer> -s "To Do"`
     and `aw comment <id> 'Taken into team writing <PIECE>.'`. Write `**From**: <REVIEW>` into the piece
     description. These items count as the piece's own from now on (2b); robert judges the answers on issues,
     oracle on claims, as usual.
   - A file: one issue subtask under the piece per point of the outside review, quoted, no judgement:
     `aw new '<point in a few words>' -p <PIECE> -a <writer> -l issue,external -d 'Outside review point.
     **Source**: <file>, point <n>
     **Text**: "<the point, quoted>"'`. Robert judges the writer's answers to them.

## 2. One round (k = 1, 2, …)

A round is one review of the text (2a), then, if items are open and rounds are left, one writer pass that
answers them (2c). Existing text: round 1 starts with the review. No text yet (an empty file or a new one):
the writer writes a first draft before round 1, with the brief and no items.

Items are subtasks of the piece (`<PIECE>.1`, `<PIECE>.2`, …), labelled `issue` (robert) or `claim` (oracle),
plus `round-<k>` for the round that raised them. The assignee is who must act next; the status says whether they
are on it. An item is handed over by reassigning it.

| Status | Means |
|---|---|
| To Do | waiting on its assignee: the writer (to change or answer) or the reviewer (to judge the answer) |
| In Progress | its assignee is working on it now; every agent sets this before it starts on an item |
| Done | the reviewer accepts it |
| Help Needed | open after the last round: the user decides (3) |

The reviewer of an issue is robert, of a claim oracle.

**Readable records.** Every description and comment is Markdown with one field per line, in one quoted argument
(line breaks inside the quotes). The first line is a plain sentence: aw puts the harness name in front of it, so
never start with a heading or a list.

**Progress on the piece.** Comment on `<PIECE>` when each phase starts and ends, one or two lines, so the user can
follow from the piece alone, for example:
`aw comment <PIECE> 'Round 2 review started: robert (issues .7, .8), oracle (claims .13 to .15).'` and
`aw comment <PIECE> 'Round 2 review done: 3 accepted, 1 reopened, 2 new (.16, .17).'`

### 2a. Review: robert and oracle, in parallel

Before dispatching oracle, list the claims yourself: read the text (round 1: all of it, or the section; later
rounds: what the writer changed since the last review, `git diff`) and pick each sentence that states a checkable
fact: a number, a result, a citation, a property of the code or data, a statement about the literature. One
subtask per claim, no judgement:

```
aw new "Claim: <few words>" -p <PIECE> -a oracle -l claim,round-<k> -d 'Claim to check.
**Where**: <file>, section <heading>
**Text**: "<the sentence, quoted>"'
```

Then dispatch both in the same turn.

Robert:
```
Piece: <PIECE> <file>[#section]. Round <k> of <N>. Review the current text (argument, method, clarity, what is
missing) with your astro-peer-review framework. Issues are aw subtasks, not a review thread file.
Write every description and comment with one field per line, starting with a plain sentence.
1. Answers to judge (assigned to you, To Do, label issue): <ids>. For each: aw set <id> -s "In Progress"
   --by robert, read the writer's comment and the text, then
   - accepted: aw set <id> -s Done -m '<why>' --by robert
   - not resolved: aw comment <id> 'Not resolved.
     **Why**: <…>
     **Still needed**: <…>' --by robert, then aw set <id> -a <writer> -s "To Do" --by robert
2. New issues, one subtask each, only what matters:
   aw new "<issue in a few words>" -p <PIECE> -a <writer> -l issue,round-<k> --priority high|medium|low \
     -d 'Review issue.
   **Where**: <section>, "<quoted words>"
   **Problem**: <…>
   **Suggested change**: <…>' --by robert
   Same question as an open item: comment on that item instead of opening a new one.
Do not edit the file. Return: counts (accepted, reopened, new) and the new ids.
```

Oracle (impartial: it gets the claims and where they are, never the writer's reasoning or robert's review):
```
Claims to check (assigned to you, To Do, label claim): <ids>. For each: aw set <id> -s "In Progress"
--by oracle, then read it with aw show <id> (the claim and its place are in the description; for a claim the
writer answered, judge the answer too). Check against the sources it depends on: project files (data,
results, code), references, the literature. Write every comment with one field per line, starting with a
plain sentence.
- Supported: aw set <id> -s Done -m 'Supported. Source: <file and line, or reference>' --by oracle
- Wrong, not supported, or cannot be checked: aw comment <id> 'Claim <wrong | not supported | not checkable>.
  **Source**: <file and line, or reference; or the source that is missing>
  **Source says**: <…>' --by oracle, then
  aw set <id> -a <writer> -s "To Do" --priority <high if wrong, medium otherwise> --by oracle
Do not edit the file. Return: one line per claim (id, verdict, source).
```

### 2b. Open items?

`aw list --json`, keep only this piece's subtasks: ids that start with `<PIECE>.`, plus, with `--from <REVIEW>`,
the review subtasks taken over in set-up step 5. Other tasks in the project, whatever their status, do not count.
Open = any status but Done.

- Nothing open: go to 4.
- Open and k < N: 2c, then the next round (2a).
- Open and k = N: go to 3.

### 2c. Writer

Dispatch the writer with the open items assigned to it (for the first draft, before round 1: the brief, items
"none (first draft)"):

```
Piece: <PIECE> <file>[#section]. Round <k> of <N>. Brief: <brief>.
Write directly in the file[, inside section "<section>" only]. Follow writing-style-guardrails.
Items for you (assigned to you, To Do): <ids, or "none (first draft)">. Read each: aw show <id>.
For each: aw set <id> -s "In Progress" --by <you>, then change the text or argue that it should stay, then
  aw comment <id> '<Changed. | Kept.>
  **New text**: "<the new sentence, quoted>"   (or **Why it stays**: <…>)' --by <you>
  aw set <id> -a <robert for an issue, oracle for a claim> -s "To Do" --by <you>
Do not create or close items. Do not commit.
Return: the items you handled (one line each) and any section you rewrote.
```

## 3. Items for the user

After the last round, every item still open goes to the user, whether the writer answered it or not.

1. Group items that ask the same question: keep the first as the one to answer; on each other one, comment
   "Same question as <id>; answer there." and set it Done.
2. On each remaining item, `aw comment <id>` with the two positions, one field per line:
   ```
   Open after round <N>.
   **Writer**: <last answer; or "not seen: raised in the last review">
   **Reviewer**: <last reason>
   ```
   then `aw set <id> -s "Help Needed" -m 'decide: <the question>'`.
3. One comment on the piece that lists what needs the user, highest priority first (high, medium, low, none).
   Write it to `.agents-workspace/agents/grace/decisions-<PIECE>.md` with your file tool, then
   `aw comment <PIECE> --file <that path> --by grace`:
   ```
   Your decision is needed on <n> items; round limit (<N>) reached.
   Answer each, then tell grace: continue <PIECE>.

   **1. <the question in plain words>** (<priority>; <ids>)
   - Context: <where in the text, what is at stake, one or two sentences>
   - Writer: <position, or not seen>
   - Reviewer: <position>
   - Options: (a) <option>: <what happens next>; (b) <option>: <what happens next>
   - Answer: aw comment <id> '<a or b, and any note>' --by user

   **2. …**

   Done so far: <rounds run>; <n> items accepted, <n> merged as duplicates.
   ```
4. `aw set <PIECE> -s "Help Needed" -m '<n> decisions listed in the last comment'`, and give the same list in
   your reply.

When the user asks to continue: read their answers (comments on the items, or items they set Done), reassign the
items that need a change to the writer (To Do), and run one more writer pass and review for those items only,
whatever the round limit. Items still open after it go back to the user the same way.

## 4. Thoth final pass

```
Piece: <PIECE> <file>[#section]. Final pass: apply writing-style-guardrails and any journal or house rules the
brief names, directly in the file. Change wording only, never a number, claim, citation or meaning.
Record: aw comment <PIECE> 'Thoth final pass.
**Changes**: <kinds of change and how many>' --by thoth. Do not commit.
Return: the kinds of change and how many.
```

Check that no number or citation changed (`git diff` on the thoth pass), then tick both criteria with
`aw set <PIECE> --check-ac 1 --check-ac 2`.

## 5. The user approves

```
aw set <PIECE> -s "Help Needed" --summary 'Team writing done.
**Rounds**: <n>
**Items**: <n> issues, <n> claims; <n> accepted, <n> decided by you, <n> merged
**Change**: git diff <start> -- <file>' -m 'ready for your approval'
```

Reply to the user: the result, rounds used, items by kind and outcome, and how to see the change (the diff
command). The user approves by setting the piece Done, or sends it back with a comment; then run another round.
Never commit for the user.

## Do not

- Write, review or fact-check yourself; list claims without judging them.
- Give oracle the writer's reasoning or robert's review.
- Close an item that its reviewer did not accept (a duplicate merged in 3 is the one exception); after the
  last round it goes to the user.
- Run more rounds than the user set, or keep loop state anywhere but aw.

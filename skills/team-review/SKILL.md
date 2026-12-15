---
name: team-review
description: >-
  Review a piece of text once, without changing it: robert reviews (jarvis too when asked), oracle checks the
  claims, robert writes a referee report and thoth cleans it up. Every issue and claim is an aw subtask of the
  review task, so /team-writing --from <review> can act on them later. Use when the user runs /team-review or asks
  for a review, a referee report or a list of suggested changes without edits. For grace.
version: 1.0.0
---

# Team review

You run the review; you do not review, check or write the report yourself. Nothing in the reviewed file changes.
The `agents-workspace` skill has the aw commands; record your own actions as `--by grace --harness <harness>`.
Dispatch each agent as itself, as in `orchestrate-tasks` (in oh-my-pi, `agent: "<name>"` in each `task` item),
with prompts that stand on their own. Run it in one go, from set-up to the report; stop only to wait for agents.

```mermaid
flowchart LR
  S["1. set up"] --> C["2. you list the claims"]
  C --> R["3. robert: issues<br/>(jarvis: technical issues, when asked)<br/>oracle: claims"]
  R --> P["4. robert: referee report"]
  P --> T["5. thoth: clean-up"]
  T --> U["6. to the user, with<br/>other reviews worth having"]
```

## Input

`/team-review <file>[#<section heading>] [--with jarvis] [brief]`

- No file: ask for it. A section: everyone works inside that section only.
- Reviewers: robert and oracle always; jarvis only when named with `--with`.
- Brief: what the review is for (a journal and its criteria, a guide for new users, an internal check); none means
  "a referee's review: correctness, clarity, what is missing".

## 1. Set up

1. `aw round` (earlier reviews in its output are not this review's business).
2. The review task, owned by you; nothing is assigned to the user yet:
   ```
   aw new "Review: <file>[#section]" -a grace -l team-review -d 'Team review.
   **Brief**: <brief>
   **Reviewers**: robert (issues)[, jarvis (technical issues)], oracle (claims); report by robert, clean-up by thoth
   **Text at**: <git log -1 --format=%H>' --by grace --harness <harness>
   aw set <REVIEW> -s "In Progress"
   ```
3. Comment on the task when each step starts and ends, one line.

## 2. Claims

Read the text and pick each sentence that states a checkable fact: a number, a result, a citation, a property of
the code or data, a statement about the literature. One subtask per claim, no judgement, unassigned except to
oracle:

```
aw new "Claim: <few words>" -p <REVIEW> -a oracle -l claim -d 'Claim to check.
**Where**: <file>, section <heading>
**Text**: "<the sentence, quoted>"'
```

## 3. Review, in parallel

Dispatch robert, jarvis if named, and oracle in the same turn.

Robert (and jarvis, with "technical: methods, code, data, numbers" instead of the framework):
```
Review <REVIEW>: <file>[#section]. Brief: <brief>. Review the current text with your astro-peer-review framework
(argument, method, clarity, what is missing). Do not edit the file. Issues are aw subtasks, not a review thread.
One subtask per issue that matters, unassigned (a writer is chosen later):
  aw new '<issue in a few words>' -p <REVIEW> -l issue --priority high|medium|low -d 'Review issue.
  **Where**: <section>, "<quoted words>"
  **Problem**: <…>
  **Suggested change**: <…>' --by <you> --harness <harness>
Text for aw in single quotes; write an apostrophe as '\''. Return: the new ids with their priority.
```

Oracle:
```
Claims to check (assigned to you, To Do, label claim): <ids>. For each: aw set <id> -s "In Progress" --by oracle,
read it with aw show <id>, check it against its sources (project files, references, the literature).
- Supported: aw set <id> -s Done -m 'Supported. Source: <file and line, or reference>' --by oracle
- Wrong, not supported, or not checkable: aw comment <id> 'Claim <wrong | not supported | not checkable>.
  **Source**: <…>
  **Source says**: <…>' --by oracle, then aw set <id> -a "" -s "To Do" --priority <high if wrong, medium
  otherwise> --by oracle (unassigned: it becomes an open finding)
Do not edit the file. Return: one line per claim (id, verdict, source).
```

## 4. Referee report (robert)

```
Write the referee report for <REVIEW> (<file>[#section]; brief: <brief>). Read the review's subtasks
(aw list --json, ids starting with <REVIEW>.) and the text. Write it to
.agents-workspace/agents/robert/report-<REVIEW>.md with your file tool:
  # Referee report: <file>[#section]
  **Summary**: what the text does and your overall assessment, 2 to 4 sentences
  **Recommendation**: <accept as is | minor revision | major revision | reject> (for a guide or internal text:
  <ready | needs changes | needs rework>)
  ## Major issues      numbered; each: the issue, where, why it matters, suggested change, its subtask id
  ## Minor issues      the same, shorter
  ## Claims checked    each claim subtask: supported, or what the source says, with oracle's source
Every point in the report has its subtask id; raise nothing that has no subtask (create it first, as in your
review). Then aw doc 'Referee report: <file>[#section]' --file <that path> --by robert --harness <harness>.
Return: the doc id.
```

## 5. Clean-up (thoth)

```
Line-edit the referee report <doc id> (robert's file .agents-workspace/agents/robert/report-<REVIEW>.md): apply
writing-style-guardrails. Change wording only: never a finding, priority, number, quote, recommendation or
subtask id. Write your version to .agents-workspace/agents/thoth/report-<REVIEW>.md, then
aw doc <doc id> --file <that path> -m 'line edit' --by thoth --harness <harness>. Return: the kinds of change.
```

## 6. To the user

Set the description and the status:
```
aw set <REVIEW> -s "Help Needed" --summary 'Review done.
**Report**: <doc id>
**Open items**: <n> issues (<n> high), <n> claims not supported; <n> claims supported
**To act on it**: /team-writing <file>[#section] --from <REVIEW>' -m 'report ready' --by grace --harness <harness>
```

Reply: the recommendation, the major issues in one line each with their ids, the report's doc id, and how to act
on it (`/team-writing … --from <REVIEW>`). Then, from the report, say which other reviews would be worth having and
why, as suggestions only: for example jarvis when methods, code or data drew issues robert could not judge
(`/team-review <file> --with jarvis`), or a `/team-debate` on a disputed design choice. Start nothing yourself.

## Do not

- Edit the reviewed file, review, check claims, or write or change the report yourself.
- Assign findings to the user or to a writer: they stay unassigned until /team-writing takes them.
- Open earlier reviews' files, or reuse their findings.

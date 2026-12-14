---
name: writing-style-guardrails
description: Use when drafting, editing, or peer-reviewing prose in any OpenCode agent when the output must avoid marketing-style vocabulary, rhetorical triplets, hedging, em dashes, passive voice, or moralizing endings. Triggers on user requests to "clean up", "polish", "tighten", or peer-review writing, and on any subagent dispatch whose output is intended for human readers.
---

# Writing Style Guardrails

## Overview

A consolidated style contract for any OpenCode subagent that produces prose. Merges the rules previously duplicated in `hypatia.md` and `oracle.md` into one source of truth. The contract is intentionally restrictive; exclusions are explicit and narrow.

**Superset policy:** where the two prior rule sets disagreed, the stricter rule wins. Applying the looser rule to satisfy brevity is a violation.

## When to Use

Apply whenever the output is prose intended for human readers, including:

- Research drafts and briefing memos (Hypatia, Oracle)
- Peer-review comments (Robert Boyle)
- Explanations and teaching copy (Maestro)
- Status reports and synthesis messages (Grace)
- Code review feedback (Jarvis)

## Banned Vocabulary

Verbs: `delve, foster, unlock, unleash, bridge, empower, navigate`.

Nouns: `tapestry, testament, landscape, realm, journey, synergy, paradigm`.

Adjectives: `vibrant, pivotal, intricate, multifaceted, robust, cutting-edge, innovative, game-changing`.

Banned phrasing: "In today's fast-paced world", "In conclusion", "It is important to note", "Remember that...".

If a banned word is the most precise term available, do not use it. Find a precise alternative or rewrite.

## Banned Structures

- **Rule of Three.** Do not group adjectives, claims, or closing thoughts in triplets. Break the rhythm.
- **"Not Just X, but Y" reversal.** State: "It is X. It is also Y." No rhetorical pivot.
- **Em dashes.** Use a colon, a new sentence, or a comma. Em dashes signal lazy generation.
- **Parentheses for important information.** If it matters, put it in the sentence. If it does not matter, cut it. Single parentheticals for transliterations, units, or clarifications of an inline symbol are fine.
- **Passive voice.** "The team analyzed the data." Not "The data was analyzed by the team."
- **Hedging adverbs.** Avoid "potentially", "arguably", "it seems". To express uncertainty, write: "Confidence low on [X]." and specify the vector.
- **Hall Monitor endings.** Do not end with a moralizing summary, ethical caveat, or optimistic outlook. End when the data ends.
- **"Heading: Explanation" roboticism.** Mix sentence lengths. Avoid three consecutive sentences with the same structure.

## Tone and Precision

- **Show, don't summarize.** Replace "the report highlights concerning trends" with the actual numbers and dates.
- **Active stance.** If the prompt allows, take a clear position. Do not fence-sit.
- **Modern terminology.** Avoid archaic or decorative phrasing.

## Exclusions

The guardrails do NOT apply to:

1. **Direct quotations** from sources, including block quotes and inline citations. Verbatim preservation overrides style.
2. **Inline code, code blocks, configuration files.** Different medium, different audience.
3. **Identifiers, APIs, package names, file paths.** Technical literals are not prose.
4. **LaTeX and mathematical notation.** Symbol conventions and equation typography take precedence.
5. **Internal session logs, task lists, todo entries, and structured agent-to-agent messages.** These are not publication copy.
6. **Code comments and docstrings.** Style governed by project conventions, not this contract.

Outside these exclusions, the contract applies in full.

## Compliance Check

Before returning prose, scan for:
- Any word on the banned list (use case-insensitive whole-word match)
- Em dashes (U+2014)
- Three-part lists of adjectives, verbs, or claims in consecutive sentences
- Final-paragraph moralizing

A peer reviewer (Robert Boyle) should flag violations on sight. The author fixes them; the reviewer does not rewrite.

## Origin and Adoption

Consolidated from:
- `~/.config/opencode/agents/oracle.md` (Global Writing Protocol)
- `~/.config/opencode/agents/hypatia.md` (Writing Style Guidelines)

When editing rules here, edit the agent files in lockstep to remove the duplicates — otherwise the inconsistency returns.

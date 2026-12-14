---
name: diagrams
description: >-
  How to show structure as a diagram instead of prose: when a picture is worth it, Mermaid by default, and when to
  move to SVG, Graphviz or TikZ (figures in LaTeX papers). Use whenever a plan, design, report, review or
  explanation describes a flow, architecture, dependency, sequence, comparison, hierarchy or timeline.
---

# Diagrams

A reader takes in a picture at a glance; the same structure in prose has to be rebuilt in their head. When the
content has a shape, draw it.

## When to draw

| Content | Draw |
|---|---|
| Steps with branches, loops or hand-offs | flowchart |
| Components and what calls what | architecture (flowchart with groups) |
| Order and dependencies between tasks | dependency graph |
| Messages over time between actors | sequence diagram |
| States and the events that move between them | state diagram |
| Dated milestones or phases | timeline or Gantt |
| A hierarchy | tree |
| Items compared on several attributes | a table, not a diagram |
| A straight list of steps | a numbered list, not a diagram |

Two or three items, one fact, a yes/no: a sentence.

## Which tool

```mermaid
flowchart TD
  A[Shape to show] --> B{Mermaid can draw it clearly?}
  B -- yes --> M[Mermaid in the Markdown]
  B -- no --> C{Where does it go?}
  C -- LaTeX paper or slides --> T[TikZ, or pgfplots for data]
  C -- large graph, automatic layout --> G[Graphviz DOT]
  C -- precise layout or illustration --> S[SVG file]
  C -- data, not structure --> P[plot with matplotlib]
```

1. **Mermaid** is the default: it lives in the Markdown, renders on GitHub, in the Backlog.md board and most
   editors, and stays editable as text.
2. **Graphviz (DOT)** when the graph is large (over about 25 nodes) and needs automatic layout. Keep the `.dot`
   source next to the rendered SVG.
3. **TikZ** for figures inside LaTeX documents, so fonts and sizes match the paper; pgfplots for data plots there.
4. **SVG** written by hand for a precise layout Mermaid cannot do (an annotated instrument, a sky geometry). Keep
   it simple: text as `<text>`, no embedded bitmaps.
5. Numbers are not diagrams: plot data with the project's plotting tool (matplotlib by default).

Keep the source of every non-Mermaid figure in the project next to its output, so it can be edited later.

## Rules for any diagram

- **A title that states the point**, not the topic: "Only checked results are marked Done", not "Task flow".
- **Small enough to read at a glance**: about 7 to 15 nodes. Split a bigger one into an overview and details.
- **Label the arrows** when the relation is not obvious ("calls", "blocks", "on failure").
- **One direction**: left to right for sequences, top down for hierarchies.
- **Colour only with a meaning**, and say what it means.
- One sentence under the diagram saying how to read it, when that is not obvious.

## Mermaid pitfalls

- Quote labels that contain parentheses, colons, quotes or `#`: `A["fit (MCMC)"]`. Avoid double quotes inside
  labels; use `#quot;` if needed.
- Use `<br/>` for a line break inside a label.
- Node ids are single words (`fitModel`), labels carry the text.
- `end` is a keyword: do not use it as a node id.
- Check the syntax when the Mermaid command line tool is installed: `mmdc -i diagram.mmd -o /tmp/check.svg`.
  Otherwise re-read the block once against these pitfalls.

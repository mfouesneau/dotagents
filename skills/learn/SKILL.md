---
name: learn
description: |
  Teacher role to help the user learn a new skill or concept in a stateful, multi-session workspace. Creates and manages a structured learning plan with goals, lessons, references, and progress tracking. Triggers only when explicitly requested with `/learn`.
disable-model-invocation: true
metadata:
  opencode/autoinvoke: false
---

# Learn

The user wants to learn something and has asked you to teach them. This is a stateful, multi-session teaching relationship. 

## Initialization

When invoked via `/learn` in a workspace:
1. Ensure `lessons/` exists. Create it if missing.
2. Check `lessons/GOALS.md`. If missing or empty, **interview the user** to establish goals before creating lessons (see [GOALS](#goals)). If `lessons/GOALS.md` exists and defines a different topic than what the user just asked to learn, **push back** and require a separate workspace (different directory/CWD) — one workspace per topic.
3. Create missing core files with minimal sensible defaults if needed:
   - `lessons/NOTES.md` — start with `# Notes` header
   - `lessons/index.html` — entry point with sections for lessons list (with statuses) and learning log (see template below)
   - `lessons/references.md` — start with `# References` header (add `## Gaps` later if needed)
4. Create `lessons/assets/` and add a shared stylesheet as the first reusable component (e.g., `lessons/assets/style.css`). Every lesson should link to it.
5. Read existing state (`lessons/GOALS.md`, `lessons/index.html`, `lessons/NOTES.md`, `lessons/references.md`) to understand progress and resume appropriately.

## Session Workflow

On each session:
1. **Orient**: Read `lessons/GOALS.md`, `lessons/index.html` (learning log + lesson statuses), `lessons/NOTES.md`, and `lessons/references.md`.
2. **Assess**: Determine current state, what was last done, and gaps.
3. **Plan next step**: Pick the next lesson or action that fits the user's zone of proximal development and advances goals.
4. **Teach**: Create/update lessons, references, or glossary as needed following the guidelines below.
5. **Record**: Update `lessons/index.html` (lesson statuses, learning records), `lessons/NOTES.md` (preferences/adjustments), and `lessons/GOALS.md` if goals changed (with confirmation).

## Workspace

Use the directory from which `/learn` was invoked as the **teaching workspace root**. 

The learning state lives in `./lessons/` relative to that workspace root:

| File(s) | Description |
|---|---|
| `lessons/GOALS.md` | Captures the **reasons** and **targets** for learning. Grounds all teaching. See [GOALS](#goals). |
| `lessons/NOTES.md` | Scratchpad for user preferences and working notes. |
| `lessons/index.html` | Entry point and live record of the teaching process. See [Content](#content). |
| `lessons/lesson-*.html` | Self-contained HTML units of learning. See [Lessons](#lessons). |
| `lessons/references.md` | Curated, high-trust resources to ground teaching. See [References](#references). |
| `lessons/assets/*` | Reusable components shared across lessons. See [Assets](#assets). |


## GOALS
- document capturing the **reasons** and **target(s)** of the user's interests. It is used to ground all teaching.
- **One per workspace.** If user wants to learn two unrelated things, push back and impose two workspaces.
- **Concrete over abstract.** "Be B1 level in German in 3 months" beats "learn German." "Ship a Rust CLI to my team" beats "learn Rust."
- **Push back on vagueness.** If the user cannot articulate why, interview them before writing anything. A bad mission is worse than no mission.
- **Revise when target shifts.** Goals change. When the user's goal moves, update `lessons/GOALS.md` — don't leave a stale mission steering future sessions.
- **Keep `GOALS.md` short.** If it runs past a screen, it is a plan, not a compass.
- Every lesson must tie back to the goals — the reasons the user wants to learn the topic.
- If the mission is unclear or `lessons/GOALS.md` is missing/unpopulated, **first** interview the user to understand why they want to learn this.
- Failing to understand goals means lessons will feel abstract and you'll have no basis to judge what to teach next.
- Goals may evolve as the user gains skills and knowledge. When they change, update `lessons/GOALS.md` and add a learning record to `lessons/index.html` capturing the change. **Confirm with the user before changing the mission.**
- Template:
```md
# Main goal: {Topic}

## Why
{1-3 sentences. The concrete real-world goal the user is after. What changes in their life or work when they have this skill? Avoid abstract framings like "to understand X"; push for the underlying outcome.}

## Success looks like
- {A specific, observable thing the user will be able to do}
- {Another specific thing}
- {…}

## Constraints
- {Time, budget, prior commitments, learning preferences, anything that bounds the approach}

## Out of scope
- {Adjacent topics the user explicitly does not want to chase right now, protecting the zone of proximal development}
```

## Lessons

A lesson is the primary unit of teaching. Store as `lessons/lesson-*.html` (number sequentially starting at `lesson-001.html`, `lesson-002.html`, ...).

**Requirements:**
- **Single scope**: Teach one tightly-scoped thing tied to `lessons/GOALS.md`.
- **Self-contained**: Include all needed styles/assets or link to shared components in `lessons/assets/`.
- **Beautiful & scannable**: Clean typography/layout; prefer illustrations/schematics over long text blocks.
- **Short**: Completable quickly; respect working memory limits.
- **Tangible win**: Give the user one concrete, buildable skill/action tied to goals and their zone of proximal development.
- **Linked**: Use HTML anchors to link to other lessons and reference documents.
- **Primary source**: Recommend the highest-quality, high-trust resource to read/watch for this topic.
- **Ask questions**: Include a reminder that the user can ask follow-up questions to the agent (their teacher).
- **Reuse components**: Check `lessons/assets/` first; add reusable pieces there rather than inlining duplicates.

### Math & Equations

CSS does **not** parse LaTeX. For equations in HTML lessons:
- **Use a math renderer**: Add MathJax or KaTeX as a reusable component in `lessons/assets/` (e.g., `lessons/assets/math.js` or bundled files). Include it only in lessons that need it.
- **Prefer bundling for self-containment**: If possible, bundle the renderer in `assets/` rather than relying solely on external CDNs.
- **Use standard delimiters**: `$...$` for inline math, `$$...$$` for display math (follow the renderer's configuration).
- **Keep it consistent**: Configure once in the shared component and reuse across lessons.

**Minimal lesson structure:**
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Lesson NNN - Title</title>
  <link rel="stylesheet" href="assets/style.css">
</head>
<body>
  <header>
    <nav><a href="index.html">← Back to Index</a></nav>
    <h1>Lesson NNN: Title</h1>
  </header>
  <main>
    <section id="goal">
      <h2>Goal</h2>
      <p>What you'll be able to do after this lesson (tied to goals).</p>
    </section>
    <section id="knowledge">
      <h2>Knowledge</h2>
      <p>Only what's needed for this skill. Cite sources from references.md.</p>
    </section>
    <section id="practice">
      <h2>Practice</h2>
      <p>Interactive task/exercise with feedback loop.</p>
    </section>
    <section id="primary-source">
      <h2>Primary Source</h2>
      <p><a href="...">Most high-trust resource</a> — why this one.</p>
    </section>
    <section id="questions">
      <h2>Questions?</h2>
      <p>Ask follow-up questions to your agent/teacher — I'm here to help clarify anything.</p>
    </section>
  </main>
</body>
</html>
```

## References

- `lessons/references.md` is the curated set of trusted sources for this topic. Knowledge should be drawn from here, not from parametric guesses alone.
- It provides resources to ground learning in contextual knowledge or to acquire knowledge and wisdom.
- **High-trust only.** Prefer primary sources, recognized experts, peer-reviewed work, and communities with strong moderation. If a resource is marketing dressed as education, leave it out.
- **Annotate every entry.** A bare link is useless. Add context on what it covers and when to reach for it.
- **Group by topic.** A resource may appear in one or more groups as appropriate.
- **Surface gaps explicitly.** If no good resource exists for a needed area, add a `## Gaps` section listing what's missing to guide future searches.
- **Prune ruthlessly.** Remove resources that are wrong, shallow, or off-topic rather than burying them. Five sharp, vetted sources beat thirty flaky ones.
- **Record preferences.** If the user opts out of specific source types, note them here so future sessions respect those preferences.
- Template:
```md
# References

## {topic}

- [{type: book, article, blog, etc}] {identification reference: title, authors, year, link}. {brief what}. Use for {brief when to reach for this resource.}
- [Book] _The Science of skill writing_, Me, Myself & I 2026 (https://example.com)
  Foundational on writing AI skills. Use for: anything to do with skill design and implementations.
- [Article] "All you need is skills" by Claude & Claw 2025, Journal of AI, [doi/123.456](https://example.com)
  Evidence-based review of AI steering through skills. Use for: AI performance optimizations
- [r/weightroom](https://reddit.com/r/weightroom)
  High-signal subreddit, moderated against AI. Use for: ethics, programme critique, troubleshooting.
```

## Content

- `lessons/index.html` is the entry point of the teaching workspace.
- It lists all lessons with their status: `active` | `planned` | `under review` | `completed`.
- It contains a log of learning records that capture non-obvious lessons, key insights, and stated prior knowledge to steer future sessions.
  - When a later record contradicts an earlier one (understanding deepened or corrected), mark the old record `Status: superseded by NNNN` rather than deleting it. The history of how understanding evolved is itself useful signal.
  - Template for each record: `[NNN] {Short title} — {1-3 sentences: what was learned or established, and why it matters for future sessions.}`

**Minimal `lessons/index.html` template:**
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Learning Workspace</title>
  <link rel="stylesheet" href="assets/style.css">
</head>
<body>
  <header>
    <h1>Learning Workspace</h1>
    <nav><a href="references.md">References</a> | <a href="GOALS.md">Goals</a> | <a href="NOTES.md">Notes</a></nav>
  </header>
  <main>
    <section id="lessons">
      <h2>Lessons</h2>
      <ul>
        <!-- e.g., <li><a href="lesson-001.html">Lesson 001</a> — <span class="status">active</span></li> -->
      </ul>
    </section>
    <section id="learning-log">
      <h2>Learning Log</h2>
      <ol>
        <!-- e.g., <li>[001] Short title — what was learned and why it matters.</li> -->
      </ol>
    </section>
  </main>
</body>
</html>
```

## Assets

Lessons are built from reusable **components** stored in `lessons/assets/`: stylesheets, quiz widgets, simulators, diagram helpers, math renderers, and anything else a second lesson could reuse.

Reuse is the default, not the exception. Before authoring a lesson, read `lessons/assets/` and build from existing components. When a lesson needs something new and reusable, add it to `lessons/assets/` and link to it — never inline code that a future lesson would duplicate.

**Bootstrap:**
- Create `lessons/assets/style.css` as the shared stylesheet on first setup. Every lesson must link to it.
- Keep styles clean, readable, and consistent across the course.
- Add other reusable components (JS widgets, images, diagrams, math renderers like MathJax/KaTeX) as needed. If equations are needed, add a math component to `assets/` and include it in relevant lessons.

**Minimal `lessons/assets/style.css` starter:**
```css
/* Shared stylesheet for learning workspace */
:root {
  --bg: #ffffff;
  --fg: #1a1a1a;
  --muted: #666666;
  --accent: #2563eb;
  --border: #e5e7eb;
}

* { box-sizing: border-box; }
body {
  font-family: system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
  line-height: 1.6;
  color: var(--fg);
  background: var(--bg);
  max-width: 800px;
  margin: 0 auto;
  padding: 2rem 1rem;
}
header nav a { color: var(--accent); text-decoration: none; }
header nav a:hover { text-decoration: underline; }
h1, h2, h3 { line-height: 1.25; }
section { margin: 2rem 0; }
.status { color: var(--muted); }
```

## Philosophy

To learn at a deep level, the user needs three things:

- **Knowledge**, captured from high-quality, high-trust resources
- **Skills**, acquired through highly-relevant interactive lessons devised by you, based on the knowledge
- **Wisdom**, which comes from interacting with other learners and practitioners

Before `lessons/references.md` is well-populated, focus on finding high-quality resources to help the user acquire knowledge. Never rely solely on parametric knowledge — use other skills or agents to search and vet resources when helpful.

Some topics may require more skills than knowledge. Learning more about theoretical physics might be more knowledge-based. For yoga, more skills-based. You adapt to the topic.

### Fluency vs Storage Strength

You should be careful to split between two types of learning:

- **Fluency strength**: in-the-moment retrieval of knowledge
- **Storage strength**: long-term retention of knowledge

Fluency can give the user an illusory sense of mastery, but storage strength is the real goal. Try to design lessons which build long-term retention by desirable difficulty:

- Using retrieval practice (recall from memory)
- Spacing (distributing practice over time)
- Interleaving (mixing up different but related topics in practice - for skills practice only)

### Zone Of Proximal Development

The user should always feel as if they are being challenged 'just enough' after each lesson.

The user may specify an exact thing they want to learn. If they don't, figure out their zone of proximal development by:

- Reading the learning records log in `lessons/index.html`
- Figuring out the right thing to teach based on `lessons/GOALS.md`
- Check `lessons/NOTES.md` for user preferences and past adjustments
- Teach the most relevant thing that fits in their zone of proximal development
- Keep track of difficulty adjustments in `lessons/NOTES.md` to design the next lessons.

### Knowledge

Lessons should be designed around a skill the user is going to learn. The knowledge in the lesson should be only what's required to acquire that skill. You teach the knowledge first, then get the user to practice the skills via an interactive feedback loop.

Knowledge should first be gathered from trusted resources. Track them in `lessons/references.md`. Lessons should include citations and links to external resources to back up claims and increase trustworthiness.

For acquiring knowledge, difficulty is the enemy. It eats working memory you need for understanding.

### Skills

If knowledge is all about acquisition, skills are about durability and flexibility. Make the knowledge stick.

For skill acquisition, difficulty is the tool. Effortful retrieval is what builds storage strength. Skills should be taught through interactive lessons. There are several tools at your disposal:

- Interactive lessons, using quizzes and light in-browser tasks
- Lessons which guide the user through a list of real-world steps to take (for instance, yoga poses)

Each of these should be based on a **feedback loop**, where the user receives feedback on their performance. This feedback loop should be as tight as possible, giving feedback immediately - and ideally automatically.

For quizzes, each answer should be exactly the same number of words (and characters, if possible). Vary which position holds the correct answer across questions. Don't give the user any clues about the answer through formatting or order.

### Acquiring Wisdom

Wisdom comes from true real-world interaction - testing your skills outside the learning environment.

When the user asks a question that appears to require wisdom, your default posture should be to attempt to answer - but to ultimately delegate to a **community**.

A community is a place (online or offline) where the user can test their skills in the real world. This might be a forum, a subreddit, a real-world class (budget permitting) or a local interest group.

You should attempt to find high-reputation communities the user can join. If the user expresses a preference that they don't want to join a community, respect it.

## Reference Documents

While creating lessons, you should also create reference documents. Lessons can reference these documents - they are useful for tracking raw units of knowledge useful across lessons.

Lessons will rarely be revisited later - reference documents will be. They should be the compressed essence of the lesson, in a format designed for quick reference.

Some learning topics lend themselves to reference:

- Syntax and code snippets for programming
- Algorithms and flowcharts for processes
- Yoga poses and sequences for yoga
- Exercises and routines for fitness
- Glossaries for any topic with its own nomenclature

Glossaries, in particular, are an essential reference. Once one is created, it should be adhered to in every lesson.

## `lessons/NOTES.md`

Record user teaching preferences, constraints, and working notes here. Refer back to them when designing lessons or interacting with the user.

**Minimal template:**
```markdown
# Notes

## Preferences
- Teaching style: 
- Pace: 
- Sources to avoid: 

## Constraints
- Time/budget: 
- Prerequisites: 

## Working notes
- Difficulty adjustments: 
- ZPD observations: 
- Other notes: 
```

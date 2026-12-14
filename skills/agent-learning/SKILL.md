---
name: agent-learning
description: Use when agents need to learn from mistakes and discoveries across any task type. Provides automatic lesson capture, structured storage, and efficient retrieval for continuous improvement.
---

# Agent Learning from Mistakes

## Overview

This skill teaches agents how to automatically capture lessons from failures, corrections, and discoveries, storing them in per-agent `lessons.md` files for continuous improvement across sessions.

## When to Use

**Triggers when:**
- Agent encounters repeated errors or failures
- User provides explicit corrections ("that's wrong", "fix this")
- Agent needs to remember patterns across sessions
- Building long-running agents that improve over time

**Do NOT use for:**
- One-off tasks with no repetition
- Simple operations with no error handling
- Tasks where lessons won't be reused

## Core Pattern

Agents follow a learn-apply-improve cycle:

1. **Detect** learning opportunities (failures, corrections, patterns)
2. **Capture** structured lessons (rule + context + example)
3. **Retrieve** relevant lessons before/during tasks
4. **Apply** lessons to avoid repeated mistakes
5. **Verify** lessons work and mark as verified

## Quick Reference

### Lesson Format

```markdown
---
id: <uuid>
date: <ISO date>
tags: [<keyword1>, <keyword2>]
severity: <low|medium|high|critical>
status: <draft|verified|deprecated>
context: "<when this applies>"
---

**Rule**: <short actionable statement>

**Example** (optional):
<code showing before/after>

**Discovery**: <what led to learning this>
```

### Capture Triggers

- Task failure with error traceback
- User explicit correction
- Repeated pattern (3+ occurrences)
- Performance threshold breach
- Validation protocol failure

### Retrieval Points

- **Pre-task**: Scan lessons file for matching tags
- **Reactive**: On error, search for similar patterns
- **Efficiency**: Load on-demand, not constantly

## Implementation

The skill provides these modules:

- `lib/capture.ts` - Detect and create lessons
- `lib/storage.ts` - Read/write lessons files
- `lib/retrieval.ts` - Find relevant lessons
- `lib/hooks.ts` - Integration points
- `lib/types.ts` - TypeScript interfaces

See individual files for detailed APIs.

## Common Mistakes

❌ **Writing vague lessons**: "Be careful with APIs" → ✅ "Always validate API response schema before accessing nested fields"

❌ **Skipping examples**: Include before/after code to clarify

❌ **Not verifying lessons**: Mark as `draft` until proven, then `verified`

❌ **Ignoring retrieval**: Lessons must be findable via tags

## Real-World Impact

- **Jarvis**: Avoids repeating the same bug 3+ times
- **Hypatia**: Maintains consistent writing style across papers
- **Oracle**: Remembers which sources are reliable for specific claims
- **All agents**: Build institutional knowledge across sessions

## Setup

1. Installed with the other shared skills (dotagents `build.py`, into `~/.agents/skills/`)
2. No configuration needed - works out of the box
3. Lessons automatically created in `.agents-workspace/agents/<agent>/lessons.md`

## How It Works

### 1. Automatic Detection

The skill monitors for learning triggers:
- **Task failures** - Any unhandled error or exception
- **User corrections** - Explicit feedback like "that's wrong"
- **Repeated patterns** - Same error 3+ times in a session
- **Performance issues** - Timeouts, memory spikes
- **Validation failures** - RIGOROUS/STANDARD checks fail

### 2. Lesson Capture

When a trigger fires, the agent:
1. Analyzes the situation
2. Drafts a lesson using the template
3. Reviews for clarity and actionability
4. Saves to `.agents-workspace/agents/<agent>/lessons.md` with `status: draft`

### 3. Retrieval & Application

Before each task:
- Agent scans lessons file for relevant tags
- Top 3-5 lessons injected into context

During task:
- On error, agent checks lessons for known solutions
- If found, applies the lesson

After task:
- If lesson was used successfully, status upgraded to `verified`
- If new lesson was created, remains `draft` until proven

### 4. Maintenance

Periodically review lessons:
- Mark obsolete lessons as `deprecated`
- Merge duplicate lessons
- Prune old `draft` lessons that never got verified

## Agent-Specific Examples

### Jarvis (Software Engineering)

**Typical lessons:**
- `typescript`, `null-check`, `async`, `performance`, `testing`

**Example:**
```markdown
---
id: jarvis-001
tags: [typescript, null-check]
severity: high
status: verified
context: "Accessing nested API responses"
---
**Rule**: Use optional chaining (?.) when accessing potentially null nested properties.
```

### Hypatia (Research Writing)

**Typical lessons:**
- `latex`, `citation`, `structure`, `clarity`, `methodology`

**Example:**
```markdown
---
id: hypatia-001
tags: [latex, citation]
severity: medium
status: verified
context: "Citing multiple papers in one sentence"
---
**Rule**: Use `\\citep{}` for parenthetical citations and `\\citet{}` for textual citations.
```

### Oracle (Research Intelligence)

**Typical lessons:**
- `source-quality`, `fact-checking`, `bias`, `primary-vs-secondary`

**Example:**
```markdown
---
id: oracle-001
tags: [source-quality, fact-checking]
severity: critical
status: verified
context: "Evaluating source reliability"
---
**Rule**: Prefer primary sources and peer-reviewed papers over news articles and blogs.
```

## Related Skills

- **verification-before-completion** — evidence before claiming a fix; a failed check is a lesson trigger
- **writing-plans** — plan before coding to avoid preventable mistakes

## Configuration

No configuration needed - the skill works out of the box.

**Optional environment variables** (`.env` in skill directory):
- `AGENT_LEARNING_MAX_LESSONS` - Maximum lessons per agent (default: 100)
- `AGENT_LEARNING_MIN_SCORE` - Minimum relevance score (0-1, default: 0.3)
- `AGENT_LEARNING_ENABLED` - Enable/disable (default: true)

**Lessons file location:**
- `.agents-workspace/agents/<agent-name>/lessons.md`
- Created automatically on first lesson capture

## Troubleshooting

**Lessons not being captured?**
- Check that `.agents-workspace/agents/<agent>/` exists and is writable
- Verify skill is loaded (check `opencode skills list`)
- Ensure trigger conditions are met (failures, corrections)

**Lessons not being retrieved?**
- Check lesson `status` is `verified` or `draft` (not `deprecated`)
- Verify tags match task description keywords
- Ensure lessons file is valid YAML (check formatting)

**Too many irrelevant lessons?**
- Increase `AGENT_LEARNING_MIN_SCORE` in `.env`
- Improve lesson tags to be more specific
- Deprecate obsolete lessons

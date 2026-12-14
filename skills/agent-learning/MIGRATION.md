# Migrating Existing Agents to Use Agent Learning

## Step 1: Install Skill

Copy `.opencode/skills/agent-learning/` directory to your workspace's `.opencode/skills/` directory.

## Step 2: Update Agent Configuration

In your agent's configuration file (`.opencode/agents/<name>.md` or `.agents-workspace/agents/<name>/context.md`), add:

```markdown
## Learning System

This agent uses the agent-learning skill to capture lessons from mistakes.
Lessons are stored in `.agents-workspace/<agent>/lessons.md`.
```

## Step 3: Add Hook Calls

In your agent's task execution logic, add these integration points:

**Before task:**
```
Check .agents-workspace/<agent>/lessons.md for relevant lessons
```

**On error:**
```
Search lessons for similar error patterns
```

**After task:**
```
If task failed or was corrected, consider adding a lesson
```

## Step 4: Seed Initial Lessons

Copy example lessons from `agent-learning/lesson-template.md` or create initial lessons based on your agent's common patterns.

## Step 5: Verify

Run a task that triggers a known error pattern. Verify:
1. Lesson is captured automatically (or manually added)
2. Lesson appears in `.agents-workspace/<agent>/lessons.md`
3. Similar future tasks retrieve the lesson

## Optional: Configure Environment Variables

Create `.opencode/skills/agent-learning/.env`:

```bash
AGENT_LEARNING_MAX_LESSONS=100
AGENT_LEARNING_MIN_SCORE=0.3
AGENT_LEARNING_ENABLED=true
```

## Support

See `USAGE.md` for detailed API documentation and examples.

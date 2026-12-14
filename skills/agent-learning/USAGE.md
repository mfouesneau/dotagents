# Agent Learning Skill - Usage Guide

## Quick Start

1. Install skill in `.opencode/skills/agent-learning/`
2. No configuration needed
3. Lessons automatically stored in `.agents-workspace/<agent>/lessons.md`

## For Agents: How to Use This Skill

### Before Starting a Task

```typescript
// Import hooks
import { preTaskHook } from '.opencode/skills/agent-learning/lib/hooks';

// Get relevant lessons
const lessonsContext = preTaskHook({
  agentName: 'jarvis',
  taskDescription: 'Fix bug in user authentication',
  lessonsPath: '.agents-workspace/jarvis/lessons.md'
});

if (lessonsContext) {
  // Inject into your system prompt or context
  console.log('Past lessons to consider:', lessonsContext);
}
```

### When You Encounter an Error

```typescript
import { onErrorHook } from '.opencode/skills/agent-learning/lib/hooks';

const suggestion = onErrorHook({
  agentName: 'jarvis',
  error: new Error('TypeError: x is undefined'),
  taskDescription: 'Process user data',
  lessonsPath: '.agents-workspace/jarvis/lessons.md'
});

if (suggestion) {
  // Apply suggested lesson
  console.log('Consider this solution:', suggestion);
}
```

### After Completing a Task

```typescript
import { postTaskHook, buildLesson, writeLesson } from '.opencode/skills/agent-learning/lib';

// Check if you should capture a lesson
const suggestion = postTaskHook({
  agentName: 'jarvis',
  taskSucceeded: false,
  hadCorrections: true,
  userFeedback: "You forgot to validate the input",
  lessonsPath: '.agents-workspace/jarvis/lessons.md',
  existingLessons: []
});

if (suggestion) {
  // Build and save lesson
  const lesson = buildLesson(
    'user_correction',
    'Always validate user input before processing',
    'When handling form submissions',
    {
      tags: ['validation', 'security'],
      severity: 'high',
      example: 'if (!input) throw new Error("Input required");'
    }
  );
  writeLesson({ lessonsPath }, lesson);
}
```

## Manual Lesson Management

### List all lessons

```bash
cat .agents-workspace/<agent>/lessons.md
```

### Update lesson status

```typescript
import { updateLesson } from '.opencode/skills/agent-learning/lib/storage';

updateLesson(
  { lessonsPath: '.agents-workspace/jarvis/lessons.md' },
  'lesson-id-here',
  { status: 'verified' }
);
```

### Search lessons

```typescript
import { readLessons, findRelevantLessons } from '.opencode/skills/agent-learning/lib';

const lessons = readLessons({ lessonsPath: '.agents-workspace/jarvis/lessons.md' });
const results = findRelevantLessons(lessons, 'api validation', {
  maxResults: 5,
  statusFilter: ['verified']
});

results.forEach(r => console.log(r.lesson.rule));
```

## Best Practices

1. **Keep lessons concise** - Rule should be one clear sentence
2. **Include examples** - Show before/after when possible
3. **Use specific tags** - `typescript-null-check` better than just `bug`
4. **Verify lessons** - Mark as `verified` only after successful application
5. **Deprecate obsolete** - Clean up old lessons regularly
6. **Review periodically** - Monthly review of draft lessons

## Troubleshooting

**Lessons file not created?**
- Check write permissions on `.agents-workspace/<agent>/`
- Skill must be loaded in your agent configuration

**Lessons not matching?**
- Improve tag specificity
- Check lesson status (deprecated lessons excluded)
- Verify YAML formatting is correct

**Performance issues?**
- Lessons file is loaded on-demand, not constantly
- For 100 lessons, retrieval is < 100ms
- Consider archiving old lessons if file grows large

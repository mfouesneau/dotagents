# Lesson Template

## Basic Lesson (Rule Only)

```markdown
---
id: abc123...
date: 2026-04-27
tags: [validation, input]
severity: medium
status: draft
context: "Validating user input before processing"
---

**Rule**: Always validate and sanitize user input before processing.
```

## Lesson with Example

```markdown
---
id: def456...
date: 2026-04-27
tags: [api, null-check, typescript]
severity: high
status: verified
context: "Accessing nested API response fields"
---

**Rule**: Validate nested object properties with optional chaining before access.

**Example**:
```typescript
// ❌ Wrong - crashes if user is null
const userId = response.data.user.id;

// ✅ Right - safe navigation
const userId = response.data?.user?.id;
```

**Discovery**: Got `TypeError: Cannot read property 'id' of undefined` when API returned `{data: {}}`.
```

## Lesson Categories

### Code Errors
Tags: `bug`, `typescript`, `python`, `null-check`, `validation`

### Performance
Tags: `performance`, `timeout`, `memory`, `optimization`

### Process
Tags: `workflow`, `testing`, `debugging`, `git`

### Domain-Specific
Tags: `api`, `database`, `frontend`, `research`, `writing`

## Severity Guide

- **critical**: System crashes, data loss, security issues
- **high**: Major functionality broken, blocking progress
- **medium**: Important but workaround exists
- **low**: Minor inconvenience, cosmetic issues

## Status Lifecycle

1. **draft** - Newly captured, unproven
2. **verified** - Successfully applied at least once
3. **deprecated** - No longer relevant or superseded

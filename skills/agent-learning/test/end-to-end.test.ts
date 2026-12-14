import { describe, it, beforeEach, afterEach } from 'node:test';
import assert from 'node:assert';
import { tmpdir } from 'os';
import { join } from 'path';
import { writeFileSync, unlinkSync, existsSync, mkdirSync, rmdirSync } from 'fs';
import {
  readLessons,
  writeLesson,
  buildLesson,
  detectTrigger,
  findRelevantLessons,
  preTaskHook,
  onErrorHook,
  postTaskHook
} from '../lib/index';
import { Lesson } from '../lib/types';

describe('End-to-End Agent Learning', () => {
  let lessonsPath: string;
  let agentDir: string;

  beforeEach(() => {
    agentDir = join(tmpdir(), `agent-${Date.now()}`);
    mkdirSync(agentDir, { recursive: true });
    lessonsPath = join(agentDir, 'lessons.md');
  });

  afterEach(() => {
    if (existsSync(lessonsPath)) unlinkSync(lessonsPath);
    try { rmdirSync(agentDir); } catch {}
  });

  it('should capture, retrieve, and verify a lesson in full cycle', () => {
    // Phase 1: Initial state - no lessons
    let lessons = readLessons({ lessonsPath });
    assert.strictEqual(lessons.length, 0);

    // Phase 2: Task fails - capture lesson
    const error = new Error('TypeError: Cannot read property \'id\' of undefined');
    const trigger = detectTrigger(error);
    assert.strictEqual(trigger, 'task_failure');

    const lesson = buildLesson(trigger,
      'Always validate nested object properties with optional chaining',
      'When accessing API response data',
      {
        tags: ['api', 'validation', 'typescript'],
        severity: 'high',
        example: 'const id = response?.data?.user?.id;'
      }
    );

    writeLesson({ lessonsPath }, lesson);
    lessons = readLessons({ lessonsPath });
    assert.strictEqual(lessons.length, 1);
    assert.strictEqual(lessons[0].status, 'draft');

    // Phase 3: Pre-task retrieval - lesson found but not yet verified
    const preTask = preTaskHook({
      agentName: 'jarvis',
      taskDescription: 'Process API response and extract user ID',
      lessonsPath
    });

    assert.ok(preTask);
    assert.ok(preTask!.includes('optional chaining'));

    // Phase 4: Apply lesson (simulated) - task succeeds
    // In real scenario, agent would use the lesson
    // Manually mark as verified for test
    const updatedLesson = { ...lesson, status: 'verified' as const };
    writeLesson({ lessonsPath }, updatedLesson);

    lessons = readLessons({ lessonsPath });
    assert.strictEqual(lessons[0].status, 'verified');

    // Phase 5: Future task retrieves verified lesson
    const laterTask = preTaskHook({
      agentName: 'jarvis',
      taskDescription: 'Fetch user profile from API',
      lessonsPath
    });

    assert.ok(laterTask);
    assert.ok(laterTask!.includes('optional chaining'));
  });

  it('should suggest lesson on repeated error pattern', () => {
    // Simulate 3 similar errors
    const errors = [
      'TypeError: Cannot read property \'id\' of undefined',
      'TypeError: Cannot read property \'name\' of undefined',
      'TypeError: Cannot read property \'email\' of undefined'
    ];

    const trigger = detectTrigger(undefined, undefined, errors);
    assert.strictEqual(trigger, 'repeated_pattern');

    const suggestion = postTaskHook({
      agentName: 'jarvis',
      taskSucceeded: false,
      hadCorrections: false,
      error: new Error(errors[0]),
      lessonsPath,
      existingLessons: []
    });

    assert.ok(suggestion);
    assert.ok(suggestion!.includes('repeated'));
  });
});

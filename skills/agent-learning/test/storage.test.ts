import { describe, it, beforeEach, afterEach } from 'node:test';
import assert from 'node:assert';
import { tmpdir } from 'os';
import { join } from 'path';
import { writeFileSync, unlinkSync, existsSync } from 'fs';
import { readLessons, writeLesson, updateLesson, parseLessonsFile, serializeLesson } from '../lib/storage';
import { Lesson } from '../lib/types';

describe('Storage Manager', () => {
  let testPath: string;

  beforeEach(() => {
    testPath = join(tmpdir(), `test-lessons-${Date.now()}.md`);
  });

  afterEach(() => {
    if (existsSync(testPath)) {
      unlinkSync(testPath);
    }
  });

  it('should return empty array for missing file', () => {
    const lessons = readLessons({ lessonsPath: testPath });
    assert.strictEqual(lessons.length, 0);
  });

  it('should parse single lesson from file', () => {
    const content = `---
id: test-1
date: 2026-04-27
tags: ['test']
severity: medium
status: draft
context: "Test context"
---

**Rule**: Test rule

**Example**: test example
`;
    writeFileSync(testPath, content);
    const lessons = readLessons({ lessonsPath: testPath });

    assert.strictEqual(lessons.length, 1);
    assert.strictEqual(lessons[0].id, 'test-1');
    assert.strictEqual(lessons[0].rule, 'Test rule');
  });

  it('should append new lessons', () => {
    const lesson1: Lesson = {
      id: '1', date: '2026-04-27', tags: ['a'], severity: 'low',
      status: 'draft', context: 'c1', rule: 'Rule 1'
    };
    writeLesson({ lessonsPath: testPath }, lesson1);

    const lesson2: Lesson = {
      id: '2', date: '2026-04-27', tags: ['b'], severity: 'low',
      status: 'draft', context: 'c2', rule: 'Rule 2'
    };
    writeLesson({ lessonsPath: testPath }, lesson2);

    const lessons = readLessons({ lessonsPath: testPath });
    assert.strictEqual(lessons.length, 2);
  });

  it('should update existing lesson', () => {
    const lesson: Lesson = {
      id: 'update-1', date: '2026-04-27', tags: ['test'],
      severity: 'medium', status: 'draft', context: 'original',
      rule: 'Original rule'
    };
    writeLesson({ lessonsPath: testPath }, lesson);

    updateLesson({ lessonsPath: testPath }, 'update-1', {
      status: 'verified',
      rule: 'Updated rule'
    });

    const lessons = readLessons({ lessonsPath: testPath });
    const updated = lessons.find(l => l.id === 'update-1');
    assert.strictEqual(updated?.status, 'verified');
    assert.strictEqual(updated?.rule, 'Updated rule');
  });
});

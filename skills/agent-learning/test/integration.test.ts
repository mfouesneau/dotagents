import { describe, it, beforeEach, afterEach } from 'node:test';
import assert from 'node:assert';
import { tmpdir } from 'os';
import { join } from 'path';
import { writeFileSync, unlinkSync, existsSync } from 'fs';
import { preTaskHook, onErrorHook, postTaskHook } from '../lib/hooks';
import { Lesson } from '../lib/types';

describe('Integration Hooks', () => {
  let testPath: string;
  let sampleLessons: Lesson[];

  beforeEach(() => {
    testPath = join(tmpdir(), `test-hooks-${Date.now()}.md`);
    sampleLessons = [
      {
        id: '1',
        date: '2026-04-27',
        tags: ['api', 'validation'],
        severity: 'high',
        status: 'verified',
        context: 'API responses',
        rule: 'Always validate API response schema before accessing nested fields'
      }
    ];
    // Write sample lessons
    const content = sampleLessons.map(l => `
---
id: ${l.id}
date: ${l.date}
tags: [${l.tags.map(t => `'${t}'`).join(', ')}]
severity: ${l.severity}
status: ${l.status}
context: "${l.context}"
---
**Rule**: ${l.rule}
`).join('\n');
    writeFileSync(testPath, content);
  });

  afterEach(() => {
    if (existsSync(testPath)) {
      unlinkSync(testPath);
    }
  });

  describe('preTaskHook', () => {
    it('should return relevant lessons for matching task', () => {
      const result = preTaskHook({
        agentName: 'jarvis',
        taskDescription: 'Validate API response data',
        lessonsPath: testPath
      });

      assert.ok(result);
      assert.ok(result!.includes('Always validate API response schema'));
    });

    it('should return null when no relevant lessons', () => {
      const result = preTaskHook({
        agentName: 'jarvis',
        taskDescription: 'Write documentation',
        lessonsPath: testPath
      });

      assert.strictEqual(result, null);
    });
  });

  describe('onErrorHook', () => {
    it('should suggest lessons on error', () => {
      const result = onErrorHook({
        agentName: 'jarvis',
        error: new Error('TypeError: Cannot read property \'id\' of undefined'),
        taskDescription: 'Process API response',
        lessonsPath: testPath
      });

      assert.ok(result);
      assert.ok(result!.includes('Similar issue found in lessons'));
      assert.ok(result!.includes('Known solutions'));
    });

    it('should handle string errors', () => {
      const result = onErrorHook({
        agentName: 'jarvis',
        error: 'division by zero',
        taskDescription: 'Calculate metrics',
        lessonsPath: testPath
      });

      // No matching lesson for 'division by zero' so expect null
      assert.strictEqual(result, null);
    });
  });

  describe('postTaskHook', () => {
    it('should suggest lesson after failure', () => {
      const result = postTaskHook({
        agentName: 'jarvis',
        taskSucceeded: false,
        hadCorrections: false,
        error: new Error('boom'),
        lessonsPath: testPath,
        existingLessons: sampleLessons
      });

      assert.ok(result);
      assert.ok(result!.includes('Learning opportunity detected'));
      assert.ok(result!.includes('task_failure'));
    });

    it('should suggest lesson after user correction', () => {
      const result = postTaskHook({
        agentName: 'jarvis',
        taskSucceeded: true,
        hadCorrections: true,
        userFeedback: "That's wrong, you need to validate first",
        lessonsPath: testPath,
        existingLessons: sampleLessons
      });

      assert.ok(result);
      assert.ok(result!.includes('User corrected you'));
      assert.ok(result!.includes('user_correction'));
    });

    it('should return null for clean success', () => {
      const result = postTaskHook({
        agentName: 'jarvis',
        taskSucceeded: true,
        hadCorrections: false,
        lessonsPath: testPath,
        existingLessons: sampleLessons
      });

      assert.strictEqual(result, null);
    });

    it('should return null when no trigger detected', () => {
      const result = postTaskHook({
        agentName: 'jarvis',
        taskSucceeded: true,
        hadCorrections: false,
        userFeedback: 'great job',
        lessonsPath: testPath,
        existingLessons: sampleLessons
      });

      assert.strictEqual(result, null);
    });
  });
});

import { describe, it } from 'node:test';
import assert from 'node:assert';
import { detectTrigger, buildLesson, shouldCapture } from '../lib/capture';
import { Lesson } from '../lib/types';

describe('Lesson Capture', () => {
  describe('detectTrigger', () => {
    it('should detect user correction', () => {
      const trigger = detectTrigger(undefined, "That's wrong, fix it");
      assert.strictEqual(trigger, 'user_correction');
    });

    it('should detect task failure', () => {
      const trigger = detectTrigger(new Error('boom'));
      assert.strictEqual(trigger, 'task_failure');
    });

    it('should detect repeated pattern', () => {
      const history = ['TypeError: x', 'TypeError: y', 'TypeError: z'];
      const trigger = detectTrigger(undefined, undefined, history);
      assert.strictEqual(trigger, 'repeated_pattern');
    });

    it('should detect performance issue', () => {
      const trigger = detectTrigger(undefined, undefined, undefined, { duration: 35000, memory: 1000 });
      assert.strictEqual(trigger, 'performance_issue');
    });

    it('should return null when no trigger detected', () => {
      const trigger = detectTrigger();
      assert.strictEqual(trigger, null);
    });

    it('should detect correction phrases case-insensitive', () => {
      const trigger = detectTrigger(undefined, 'THAT IS INCORRECT');
      assert.strictEqual(trigger, 'user_correction');
    });
  });

  describe('buildLesson', () => {
    it('should create lesson with required fields', () => {
      const lesson = buildLesson('task_failure', 'Always validate input', 'When processing user data');

      assert.ok(lesson.id);
      assert.ok(lesson.date);
      assert.ok(lesson.tags.length > 0);
      assert.strictEqual(lesson.rule, 'Always validate input');
      assert.strictEqual(lesson.context, 'When processing user data');
      assert.strictEqual(lesson.status, 'draft');
    });

    it('should include custom tags when provided', () => {
      const lesson = buildLesson('user_correction', 'Use optional chaining', 'Accessing nested props', {
        tags: ['typescript', 'null-check']
      });

      assert.deepStrictEqual(lesson.tags, ['typescript', 'null-check']);
    });

    it('should infer tags from rule and context', () => {
      const lesson = buildLesson('task_failure', 'Validate all API inputs', 'When handling REST endpoints');

      assert.ok(lesson.tags.includes('api') || lesson.tags.includes('validation'));
    });

    it('should set high severity for task_failure', () => {
      const lesson = buildLesson('task_failure', 'test rule', 'test context');
      assert.strictEqual(lesson.severity, 'high');
    });

    it('should set critical severity for repeated_pattern', () => {
      const lesson = buildLesson('repeated_pattern', 'test rule', 'test context');
      assert.strictEqual(lesson.severity, 'critical');
    });

    it('should include custom example when provided', () => {
      const lesson = buildLesson('task_failure', 'Use try-catch', 'For async operations', {
        example: 'try { await fn() } catch (e) {}'
      });

      assert.strictEqual(lesson.example, 'try { await fn() } catch (e) {}');
    });

    it('should include custom discovery when provided', () => {
      const lesson = buildLesson('task_failure', 'test rule', 'test context', {
        discovery: 'Discovered during testing'
      });

      assert.strictEqual(lesson.discovery, 'Discovered during testing');
    });
  });

  describe('shouldCapture', () => {
    it('should reject vague rules', () => {
      const result = shouldCapture('manual', 'Be careful', []);
      assert.strictEqual(result, false);
    });

    it('should reject rules with fewer than 4 words', () => {
      const result = shouldCapture('manual', 'Check input', []);
      assert.strictEqual(result, false);
    });

    it('should reject duplicate lessons', () => {
      const existing: Lesson[] = [{
        id: '1', date: '2026-04-27', tags: [], severity: 'medium',
        status: 'verified', context: '', rule: 'Always validate user input before processing'
      }];
      const result = shouldCapture('task_failure', 'Always validate input before processing', existing);
      assert.strictEqual(result, false);
    });

    it('should accept unique, well-formed lessons', () => {
      const existing: Lesson[] = [];
      const result = shouldCapture('task_failure', 'Always sanitize user input before database queries', existing);
      assert.strictEqual(result, true);
    });

    it('should reject trivial manual lessons', () => {
      const existing: Lesson[] = [];
      const result = shouldCapture('manual', 'Make sure to handle errors', []);
      assert.strictEqual(result, false);
    });

    it('should accept non-trivial manual lessons', () => {
      const existing: Lesson[] = [];
      const result = shouldCapture('manual', 'Always use parameterized queries to prevent SQL injection', []);
      assert.strictEqual(result, true);
    });
  });
});

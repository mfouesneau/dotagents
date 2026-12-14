import { describe, it } from 'node:test';
import assert from 'node:assert';
import { findRelevantLessons, getLessonById, filterByStatus } from '../lib/retrieval';
import { Lesson } from '../lib/types';

describe('Retrieval Engine', () => {
  const sampleLessons: Lesson[] = [
    {
      id: '1', date: '2026-04-27', tags: ['api', 'validation'],
      severity: 'high', status: 'verified', context: 'API responses',
      rule: 'Always validate API response schema before accessing nested fields'
    },
    {
      id: '2', date: '2026-04-27', tags: ['performance', 'timeout'],
      severity: 'medium', status: 'verified', context: 'Long-running operations',
      rule: 'Set timeout on all network requests to prevent hanging'
    },
    {
      id: '3', date: '2026-04-27', tags: ['database', 'connection'],
      severity: 'high', status: 'draft', context: 'Database operations',
      rule: 'Always close database connections in finally block'
    }
  ];

  describe('findRelevantLessons', () => {
    it('should find lessons by tag match', () => {
      const results = findRelevantLessons(sampleLessons, 'api validation');
      assert.strictEqual(results.length, 1);
      assert.strictEqual(results[0].lesson.id, '1');
    });

    it('should filter by status', () => {
      const results = findRelevantLessons(sampleLessons, 'database', {
        statusFilter: ['verified']
      });
      assert.strictEqual(results.length, 0); // lesson 3 is draft
    });

    it('should respect maxResults', () => {
      const results = findRelevantLessons(sampleLessons, 'api', { maxResults: 1 });
      assert.strictEqual(results.length, 1);
    });

    it('should return empty for no matches', () => {
      const results = findRelevantLessons(sampleLessons, 'unrelated topic');
      assert.strictEqual(results.length, 0);
    });
  });

  describe('getLessonById', () => {
    it('should find lesson by ID', () => {
      const lesson = getLessonById(sampleLessons, '2');
      assert.strictEqual(lesson?.rule, 'Set timeout on all network requests');
    });

    it('should return undefined for missing ID', () => {
      const lesson = getLessonById(sampleLessons, 'nonexistent');
      assert.strictEqual(lesson, undefined);
    });
  });

  describe('filterByStatus', () => {
    it('should filter by single status', () => {
      const verified = filterByStatus(sampleLessons, 'verified');
      assert.strictEqual(verified.length, 2);
    });

    it('should filter by multiple statuses', () => {
      const filtered = filterByStatus(sampleLessons, ['verified', 'draft']);
      assert.strictEqual(filtered.length, 3);
    });
  });
});

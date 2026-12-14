import { describe, it } from 'node:test';
import { Lesson } from '../lib/types';

describe('Lesson type', () => {
  it('should accept valid lesson', () => {
    const lesson: Lesson = {
      id: '123e4567-e89b-12d3-a456-426614174000',
      date: '2026-04-27T10:30:00Z',
      tags: ['validation', 'api'],
      severity: 'high',
      status: 'draft',
      context: 'API response validation',
      rule: 'Always validate before access',
      example: 'if (data?.user?.id)',
      discovery: 'Got TypeError'
    };
    // Should not throw
  });
});

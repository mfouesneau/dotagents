import { Lesson, RetrievalResult } from './types';

export function findRelevantLessons(
  lessons: Lesson[],
  query: string,
  options: {
    maxResults?: number;
    minScore?: number;
    statusFilter?: Lesson['status'][];
  } = {}
): RetrievalResult[] {
  const {
    maxResults = 5,
    minScore = 0.3,
    statusFilter = ['verified', 'draft']
  } = options;

  // Filter by status
  const filtered = lessons.filter(l => statusFilter.includes(l.status));

  // Score each lesson
  const scored: Array<{ lesson: Lesson; score: number; reason: string }> = filtered.map(lesson => {
    const { score, reason } = scoreLesson(lesson, query);
    return { lesson, score, reason };
  });

  // Sort by score descending
  scored.sort((a, b) => b.score - a.score);

  // Return top results above threshold
  return scored
    .filter(r => r.score >= minScore)
    .slice(0, maxResults)
    .map(r => ({
      lesson: r.lesson,
      relevanceScore: r.score,
      matchReason: r.reason
    }));
}

function scoreLesson(lesson: Lesson, query: string): { score: number; reason: string } {
  const queryLower = query.toLowerCase();
  const scoreComponents: Array<{ score: number; reason: string }> = [];

  // 1. Tag match (highest weight)
  const tagMatches = lesson.tags.filter(tag =>
    queryLower.includes(tag.toLowerCase())
  ).length;
  if (tagMatches > 0) {
    scoreComponents.push({
      score: 0.6,
      reason: `Matched tags: ${tagMatches}`
    });
  }

  // 2. Rule keyword match
  const ruleWords = lesson.rule.toLowerCase().split(/\s+/);
  const queryWords = queryLower.split(/\s+/);
  const matches = queryWords.filter(qw => ruleWords.some(rw => rw.includes(qw) || qw.includes(rw)));
  if (matches.length > 0) {
    scoreComponents.push({
      score: matches.length * 0.1,
      reason: `Rule keyword matches: ${matches.join(', ')}`
    });
  }

  // 3. Context match
  if (lesson.context.toLowerCase().includes(queryLower)) {
    scoreComponents.push({
      score: 0.2,
      reason: 'Context phrase match'
    });
  }

  const totalScore = Math.min(1, scoreComponents.reduce((sum, c) => sum + c.score, 0));
  const reason = scoreComponents.map(c => c.reason).join('; ');

  return { score: totalScore, reason };
}

export function getLessonById(lessons: Lesson[], id: string): Lesson | undefined {
  return lessons.find(l => l.id === id);
}

export function filterByStatus(
  lessons: Lesson[],
  status: Lesson['status'] | Lesson['status'][]
): Lesson[] {
  const statuses = Array.isArray(status) ? status : [status];
  return lessons.filter(l => statuses.includes(l.status));
}

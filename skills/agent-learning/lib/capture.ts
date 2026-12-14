import { CaptureTrigger, Lesson } from './types';
import { generateUuid } from './storage';

export function detectTrigger(
  error?: Error | string,
  userMessage?: string,
  errorHistory?: string[],
  performanceMetrics?: { duration: number; memory: number }
): CaptureTrigger | null {
  // Check for explicit user correction
  if (userMessage) {
    const correctionPhrases = [
      'that\'s wrong', 'incorrect', 'fix this', 'not right',
      'error', 'bug', 'mistake', 'wrong'
    ];
    if (correctionPhrases.some(phrase => userMessage.toLowerCase().includes(phrase))) {
      return 'user_correction';
    }
  }

  // Check for task failure
  if (error) {
    return 'task_failure';
  }

  // Check for repeated pattern (3+ similar errors)
  if (errorHistory && errorHistory.length >= 3) {
    const recent = errorHistory.slice(-3);
    if (areErrorsSimilar(recent)) {
      return 'repeated_pattern';
    }
  }

  // Check performance thresholds
  if (performanceMetrics) {
    if (performanceMetrics.duration > 30000) { // 30s timeout
      return 'performance_issue';
    }
  }

  return null;
}

function areErrorsSimilar(errors: string[]): boolean {
  // Simple similarity: check if error types match
  const types = errors.map(e => e.split(':')[0]);
  const firstType = types[0];
  return types.slice(1).every(t => t === firstType);
}

export function buildLesson(
  trigger: CaptureTrigger,
  rule: string,
  context: string,
  options: {
    tags?: string[];
    severity?: Lesson['severity'];
    example?: string;
    discovery?: string;
  } = {}
): Lesson {
  const now = new Date().toISOString();

  // Infer tags from context and rule
  const inferredTags = inferTags(rule, context);
  const tags = options.tags || inferredTags;

  // Infer severity from trigger
  const severity = options.severity || inferSeverity(trigger);

  return {
    id: generateUuid(),
    date: now,
    tags,
    severity,
    status: 'draft',
    context,
    rule,
    example: options.example,
    discovery: options.discovery || `Triggered by ${trigger}`
  };
}

function inferTags(rule: string, context: string): string[] {
  const tags: string[] = [];

  // Keyword matching
  const keywordMap: Record<string, string[]> = {
    'api': ['api', 'endpoint', 'request', 'response'],
    'validation': ['validate', 'check', 'verify', 'sanitize'],
    'null': ['null', 'undefined', 'optional'],
    'performance': ['slow', 'timeout', 'memory', 'optimize'],
    'database': ['query', 'database', 'sql', 'nosql'],
    'typescript': ['typescript', 'type', 'interface'],
  };

  const combined = `${rule} ${context}`.toLowerCase();
  for (const [tag, keywords] of Object.entries(keywordMap)) {
    if (keywords.some(k => combined.includes(k))) {
      tags.push(tag);
    }
  }

  return tags;
}

function inferSeverity(trigger: CaptureTrigger): Lesson['severity'] {
  switch (trigger) {
    case 'task_failure':
    case 'validation_failure':
      return 'high';
    case 'performance_issue':
      return 'medium';
    case 'user_correction':
      return 'high';
    case 'repeated_pattern':
      return 'critical';
    default:
      return 'medium';
  }
}

export function shouldCapture(
  trigger: CaptureTrigger,
  rule: string,
  existingLessons: Lesson[]
): boolean {
  // Don't capture if rule is too vague
  if (rule.length < 10 || rule.split(' ').length < 4) {
    return false;
  }

  // Don't capture if we already have a very similar lesson
  const similarityThreshold = 0.8;
  for (const lesson of existingLessons) {
    if (similarity(rule, lesson.rule) > similarityThreshold) {
      return false;
    }
  }

  // Don't capture trivial lessons
  const trivialPatterns = [
    /^always/i, /^never/i, /^make sure/i, /^check/i
  ];
  const isTrivial = trivialPatterns.some(p => p.test(rule));
  if (isTrivial && trigger === 'manual') {
    return false;
  }

  return true;
}

function similarity(a: string, b: string): number {
  const wordsA = new Set(a.toLowerCase().split(/\s+/));
  const wordsB = new Set(b.toLowerCase().split(/\s+/));
  const intersection = new Set([...wordsA].filter(x => wordsB.has(x)));
  const union = new Set([...wordsA, ...wordsB]);
  return intersection.size / union.size;
}

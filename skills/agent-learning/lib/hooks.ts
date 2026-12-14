import { readLessons } from './storage';
import { findRelevantLessons } from './retrieval';
import { Lesson } from './types';

export interface PreTaskContext {
  agentName: string;
  taskDescription: string;
  lessonsPath: string;
}

export function preTaskHook(context: PreTaskContext): string | null {
  const lessons = readLessons({ lessonsPath: context.lessonsPath });

  if (lessons.length === 0) {
    return null;
  }

  const relevant = findRelevantLessons(lessons, context.taskDescription, {
    maxResults: 3,
    minScore: 0.4,
    statusFilter: ['verified']
  });

  if (relevant.length === 0) {
    return null;
  }

  // Format as context injection
  const lines = ['\n[Relevant lessons from past experience:]'];
  for (const result of relevant) {
    lines.push(`- ${result.lesson.rule} (${result.matchReason})`);
  }
  lines.push('');

  return lines.join('\n');
}

export interface ErrorContext {
  agentName: string;
  error: Error | string;
  taskDescription: string;
  lessonsPath: string;
}

export function onErrorHook(context: ErrorContext): string | null {
  const lessons = readLessons({ lessonsPath: context.lessonsPath });

  if (lessons.length === 0) {
    return null;
  }

  const errorStr = typeof context.error === 'string' ? context.error : context.error.message;
  const relevant = findRelevantLessons(lessons, errorStr, {
    maxResults: 2,
    minScore: 0.3,
    statusFilter: ['verified']
  });

  if (relevant.length === 0) {
    return null;
  }

  const lines = [
    '\n[Similar issue found in lessons:]',
    'Consider these known solutions:'
  ];

  for (const result of relevant) {
    lines.push(`- ${result.lesson.rule}`);
    if (result.lesson.example) {
      lines.push(`  Example: ${result.lesson.example.split('\n')[0]}`);
    }
  }
  lines.push('');

  return lines.join('\n');
}

export interface PostTaskContext {
  agentName: string;
  taskSucceeded: boolean;
  hadCorrections: boolean;
  error?: Error | string;
  userFeedback?: string;
  lessonsPath: string;
  existingLessons: Lesson[];
}

export function postTaskHook(context: PostTaskContext): string | null {
  if (context.taskSucceeded && !context.hadCorrections) {
    return null; // No lesson needed for successful, clean tasks
  }

  const trigger = detectTrigger(
    context.error,
    context.userFeedback,
    undefined,
    undefined
  );

  if (!trigger) {
    return null;
  }

  // Suggest lesson topics based on what happened
  const suggestions: string[] = [];

  if (trigger === 'task_failure') {
    suggestions.push(`Consider capturing: what caused the failure and how you fixed it`);
  }

  if (trigger === 'user_correction') {
    suggestions.push(`User corrected you - capture the correct approach`);
  }

  if (trigger === 'repeated_pattern') {
    suggestions.push(`This error pattern repeated - create a lesson to remember the fix`);
  }

  return `\n[Learning opportunity detected: ${trigger}]\n` +
    `Suggestions:\n` +
    suggestions.map(s => `- ${s}`).join('\n') +
    `\nUse the lesson capture format from SKILL.md to record this.\n`;
}

// Reuse detectTrigger from capture module
function detectTrigger(
  error?: Error | string,
  userMessage?: string,
  errorHistory?: string[],
  performanceMetrics?: { duration: number; memory: number }
): string | null {
  // Simplified version - reuse from capture.ts in production
  if (userMessage) {
    const corrections = ['that\'s wrong', 'incorrect', 'fix this', 'not right', 'error', 'bug'];
    if (corrections.some(c => userMessage.toLowerCase().includes(c))) {
      return 'user_correction';
    }
  }
  if (error) return 'task_failure';
  return null;
}

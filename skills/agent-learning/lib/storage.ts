import { readFileSync, writeFileSync, existsSync } from 'fs';
import { Lesson } from './types';

export function parseLessonsFile(content: string): Lesson[] {
  const lessons: Lesson[] = [];
  const blocks = content.split(/^---$/m).filter(b => b.trim());

  for (const block of blocks) {
    try {
      const parts = block.split('---');
      if (parts.length >= 2) {
        const frontmatter = parseYamlFrontmatter(parts[0]);
        const body = parts.slice(1).join('---').trim();

        const lesson: Lesson = {
          id: frontmatter.id || generateUuid(),
          date: frontmatter.date || new Date().toISOString(),
          tags: frontmatter.tags || [],
          severity: frontmatter.severity || 'medium',
          status: frontmatter.status || 'draft',
          context: frontmatter.context || '',
          rule: extractRule(body),
          example: extractSection(body, 'Example'),
          discovery: extractSection(body, 'Discovery')
        };
        lessons.push(lesson);
      }
    } catch (error) {
      console.warn('Failed to parse lesson block:', error);
    }
  }

  return lessons;
}

function parseYamlFrontmatter(fm: string): Record<string, unknown> {
  const result: Record<string, unknown> = {};
  for (const line of fm.split('\n')) {
    const match = line.match(/^(\w+):\s*(.*)$/);
    if (match) {
      const key = match[1];
      let value = match[2].trim();

      // Parse arrays
      if (value.startsWith('[') && value.endsWith(']')) {
        value = JSON.parse(value.replace(/'/g, '"'));
      }
      result[key] = value;
    }
  }
  return result;
}

function extractRule(body: string): string {
  const ruleMatch = body.match(/\*\*Rule\*\*:\s*(.+)/);
  return ruleMatch ? ruleMatch[1].trim() : '';
}

function extractSection(body: string, section: string): string | undefined {
  const regex = new RegExp(`\\*\\*${section}\\*\\*:\\s*\\n?([\\s\\S]*?)(?=\\n\\n|$)`);
  const match = body.match(regex);
  return match ? match[1].trim() : undefined;
}

export function generateUuid(): string {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
    const r = Math.random() * 16 | 0;
    const v = c === 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
}

export function serializeLesson(lesson: Lesson): string {
  const frontmatter = `---
id: ${lesson.id}
date: ${lesson.date}
tags: [${lesson.tags.map(t => `'${t}'`).join(', ')}]
severity: ${lesson.severity}
status: ${lesson.status}
context: "${lesson.context}"
---`;

  let body = `\n\n**Rule**: ${lesson.rule}`;

  if (lesson.example) {
    body += `\n\n**Example**:\n${lesson.example}`;
  }

  if (lesson.discovery) {
    body += `\n\n**Discovery**: ${lesson.discovery}`;
  }

  return frontmatter + body + '\n';
}

export function readLessons(config: { lessonsPath: string }): Lesson[] {
  if (!existsSync(config.lessonsPath)) {
    return [];
  }

  const content = readFileSync(config.lessonsPath, 'utf-8');
  return parseLessonsFile(content);
}

export function writeLesson(config: { lessonsPath: string }, lesson: Lesson): void {
  const serialized = serializeLesson(lesson);

  if (existsSync(config.lessonsPath)) {
    // Append with separator
    writeFileSync(config.lessonsPath, serialized, { flag: 'a' });
  } else {
    // Create new file
    writeFileSync(config.lessonsPath, serialized);
  }
}

export function updateLesson(
  config: { lessonsPath: string },
  lessonId: string,
  updates: Partial<Omit<Lesson, 'id'>>
): void {
  const lessons = readLessons(config);
  const index = lessons.findIndex(l => l.id === lessonId);

  if (index === -1) {
    throw new Error(`Lesson ${lessonId} not found`);
  }

  lessons[index] = { ...lessons[index], ...updates };
  rewriteAllLessons(config, lessons);
}

function rewriteAllLessons(config: { lessonsPath: string }, lessons: Lesson[]): void {
  const content = lessons.map(l => serializeLesson(l)).join('\n');
  writeFileSync(config.lessonsPath, content);
}

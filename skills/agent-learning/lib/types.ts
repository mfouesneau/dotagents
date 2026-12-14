export interface Lesson {
  id: string;                    // UUID v4
  date: string;                  // ISO 8601 date
  tags: string[];                // Keywords for matching
  severity: 'low' | 'medium' | 'high' | 'critical';
  status: 'draft' | 'verified' | 'deprecated';
  context: string;               // When this applies
  rule: string;                  // Short actionable statement (required)
  example?: string;              // Code snippet (optional)
  discovery?: string;            // What led to learning (optional)
}

export type CaptureTrigger =
  | 'task_failure'
  | 'user_correction'
  | 'repeated_pattern'
  | 'performance_issue'
  | 'validation_failure'
  | 'manual';

export interface RetrievalResult {
  lesson: Lesson;
  relevanceScore: number;        // 0-1 score
  matchReason: string;           // Why this lesson matched
}

export interface StorageConfig {
  lessonsPath: string;           // Path to lessons.md
  maxLessons?: number;           // Optional limit
  createIfMissing?: boolean;
}

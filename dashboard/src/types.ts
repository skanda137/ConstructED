export type Hit = { id: string; name: string | null; confidence: number };
export type Diagnosis = {
  misconceptions: Hit[];
  is_correct: boolean;
  explanation: string;
  socratic_followup: string;
};
export type Result = { session_id: string; diagnosis: Diagnosis };
export type Concept = {
  id: string;
  name: string;
  description: string;
  fci_code: string;
  fci_items: string;
};
export type Question = { id: string; prompt: string };
export type Student = {
  student_id: string;
  question_id: string;
  misconceptions: string[];
  is_correct: boolean;
};
export type Bootstrap = {
  ready: boolean;
  provider: string;
  model: string;
  questions: Question[];
  taxonomy: Concept[];
  classroom: {
    n_students: number;
    per_student: Student[];
    misconception_frequency: Record<string, number>;
    model?: string;
  } | null;
};

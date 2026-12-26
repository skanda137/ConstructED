export type Hit = {
  id: string;
  name: string | null;
  confidence: number;
  evidence_quote: string;
};
export type Diagnosis = {
  misconceptions: Hit[];
  is_correct: boolean | null;
  needs_clarification: boolean;
  clarification_question: string;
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
  answer: string;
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

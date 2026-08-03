export type InterviewType = "technical" | "behavioral" | "mixed";
export type Difficulty = "easy" | "medium" | "hard" | "adaptive";
export type InterviewStatus = "in_progress" | "completed";

export interface Question {
  id: string;
  text: string;
  category: string;
  difficulty: string;
  is_followup: boolean;
  order_index: number;
}

export interface AnswerScores {
  technical_knowledge: number;
  communication: number;
  confidence: number;
  problem_solving: number;
  accuracy: number;
  depth: number;
  clarity: number;
  vocabulary: number;
  overall: number;
}

export interface StartInterviewRequest {
  interview_type: InterviewType;
  difficulty: Difficulty;
  duration_minutes: number;
  topics: string[];
  resume_id?: string | null;
  job_description_id?: string | null;
}

export interface StartInterviewResponse {
  interview_id: string;
  status: InterviewStatus;
  first_question: Question;
}

export interface SubmitAnswerResponse {
  evaluation: AnswerScores;
  evaluation_reasoning: string;
  interview_status: InterviewStatus;
  next_question: Question | null;
}

export interface EndInterviewResponse {
  interview_id: string;
  status: InterviewStatus;
  report_ready: boolean;
}

export interface TranscriptEntry {
  question: string;
  category: string;
  is_followup: boolean;
  answer: string;
  scores: AnswerScores;
  reasoning: string;
}

// Phase 2: voice WebSocket protocol (see backend/app/websocket/interview_ws.py)
export type WsServerMessage =
  | { type: "question"; question: Question; audio_base64: string | null }
  | { type: "transcript"; text: string }
  | { type: "evaluation"; evaluation: AnswerScores; reasoning: string }
  | { type: "completed"; interview_id: string }
  | { type: "error"; detail: string };

export interface InterviewReport {
  interview_id: string;
  overall_score: number;
  radar_data: Record<string, number>;
  strengths: string[];
  weaknesses: string[];
  summary: string;
  learning_roadmap: string[];
  recommended_leetcode_topics: string[];
  recommended_resources: string[];
  transcript: TranscriptEntry[];
  created_at: string;
}

// Phase 3: coding interviews
export type CodingLanguage = "python" | "javascript" | "java" | "cpp" | "go" | "rust";

export interface VisibleTestCase {
  input: string;
  expected_output: string;
}

export interface CodingProblem {
  id: string;
  title: string;
  description: string;
  category: string;
  difficulty: string;
  languages: CodingLanguage[];
  starter_code: Record<string, string>;
  visible_test_cases: VisibleTestCase[];
  created_at: string;
}

export interface GenerateProblemRequest {
  category: string;
  difficulty: string;
  topics: string[];
  interview_id?: string | null;
}

export interface TestResult {
  is_hidden: boolean;
  passed: boolean;
  status_description: string;
  actual_output: string | null;
  stderr: string | null;
  time_seconds: number | null;
}

export interface AIEvaluation {
  correctness: number | null;
  complexity: string | null;
  code_quality: number | null;
  edge_cases: string[];
  explanation: string | null;
}

export interface CodingSubmissionResult {
  id: string;
  problem_id: string;
  language: string;
  status: "pending" | "passed" | "partial" | "failed" | "error";
  passed_count: number;
  total_count: number;
  test_results: TestResult[];
  ai_evaluation: AIEvaluation;
  created_at: string;
}

// Phase 4: resume / job description
export interface ResumeProject {
  name: string;
  description: string;
  technologies: string[];
}

export interface ResumeExperience {
  company: string;
  role: string;
  duration: string;
  highlights: string[];
}

export interface ResumeEducation {
  institution: string;
  degree: string;
  years: string;
}

export interface ResumeExtractedData {
  projects: ResumeProject[];
  skills: string[];
  education: ResumeEducation[];
  experience: ResumeExperience[];
  certifications: string[];
  achievements: string[];
}

export interface ResumeOut {
  id: string;
  filename: string;
  extracted_data: ResumeExtractedData;
  created_at: string;
}

export interface JobDescriptionExtractedData {
  role_title: string;
  seniority: string;
  required_skills: string[];
  responsibilities: string[];
  keywords: string[];
}

export interface JobDescriptionOut {
  id: string;
  extracted_data: JobDescriptionExtractedData;
  created_at: string;
}

// Phase 5: vision coaching (coaching-only, never used in hiring decisions)
export interface CoachingSummaryRequest {
  interview_id: string;
  face_visible_pct: number;
  eye_contact_pct: number;
  head_direction_breakdown: Record<string, number>;
  speaking_seconds: number;
  silence_seconds: number;
}

export interface CoachingSummaryOut extends CoachingSummaryRequest {
  created_at: string;
}

import type {
  CoachingSummaryOut,
  CoachingSummaryRequest,
  CodingProblem,
  CodingSubmissionResult,
  EndInterviewResponse,
  GenerateProblemRequest,
  InterviewReport,
  JobDescriptionOut,
  ResumeOut,
  StartInterviewRequest,
  StartInterviewResponse,
  SubmitAnswerResponse,
} from "@/lib/types";

const BASE_URL = process.env.NEXT_PUBLIC_AI_INTERVIEW_API_URL ?? "http://localhost:8000";

class ApiError extends Error {
  constructor(
    message: string,
    public status: number
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      // response had no JSON body
    }
    throw new ApiError(detail, res.status);
  }

  return res.json() as Promise<T>;
}

async function requestForm<T>(path: string, formData: FormData): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, { method: "POST", body: formData });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      // response had no JSON body
    }
    throw new ApiError(detail, res.status);
  }

  return res.json() as Promise<T>;
}

export const interviewClient = {
  start: (req: StartInterviewRequest) =>
    request<StartInterviewResponse>("/api/ai-interview/start", {
      method: "POST",
      body: JSON.stringify(req),
    }),

  submitAnswer: (interview_id: string, question_id: string, answer_text: string) =>
    request<SubmitAnswerResponse>("/api/ai-interview/answer", {
      method: "POST",
      body: JSON.stringify({ interview_id, question_id, answer_text }),
    }),

  end: (interview_id: string) =>
    request<EndInterviewResponse>("/api/ai-interview/end", {
      method: "POST",
      body: JSON.stringify({ interview_id }),
    }),

  getReport: (interview_id: string) => request<InterviewReport>(`/api/ai-interview/report/${interview_id}`),

  generateCodingProblem: (req: GenerateProblemRequest) =>
    request<CodingProblem>("/api/ai-interview/coding/problem", {
      method: "POST",
      body: JSON.stringify(req),
    }),

  submitCode: (problem_id: string, language: string, source_code: string) =>
    request<CodingSubmissionResult>("/api/ai-interview/coding/submit", {
      method: "POST",
      body: JSON.stringify({ problem_id, language, source_code }),
    }),

  uploadResume: (file: File, interviewId?: string | null) => {
    const formData = new FormData();
    formData.append("file", file);
    if (interviewId) formData.append("interview_id", interviewId);
    return requestForm<ResumeOut>("/api/ai-interview/resume/upload", formData);
  },

  submitJobDescription: (text: string, interviewId?: string | null) =>
    request<JobDescriptionOut>("/api/ai-interview/job-description", {
      method: "POST",
      body: JSON.stringify({ text, interview_id: interviewId ?? null }),
    }),

  submitCoachingSummary: (req: CoachingSummaryRequest) =>
    request<CoachingSummaryOut>("/api/ai-interview/coaching/summary", {
      method: "POST",
      body: JSON.stringify(req),
    }),
};

export { ApiError };

"use client";

import { useCallback, useState } from "react";

import { ApiError, interviewClient } from "@/api/interviewClient";
import type {
  AnswerScores,
  Difficulty,
  InterviewReport,
  InterviewType,
  Question,
} from "@/lib/types";

export interface TimelineEntry {
  question: Question;
  answerText: string;
  evaluation: AnswerScores;
  reasoning: string;
}

export type InterviewPhase = "setup" | "in_progress" | "ending" | "completed";

interface StartConfig {
  interviewType: InterviewType;
  difficulty: Difficulty;
  durationMinutes: number;
  topics: string[];
  resumeId?: string | null;
  jobDescriptionId?: string | null;
}

export function useInterview() {
  const [phase, setPhase] = useState<InterviewPhase>("setup");
  const [interviewId, setInterviewId] = useState<string | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState<Question | null>(null);
  const [timeline, setTimeline] = useState<TimelineEntry[]>([]);
  const [report, setReport] = useState<InterviewReport | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const start = useCallback(async (config: StartConfig) => {
    setError(null);
    setIsSubmitting(true);
    try {
      const res = await interviewClient.start({
        interview_type: config.interviewType,
        difficulty: config.difficulty,
        duration_minutes: config.durationMinutes,
        topics: config.topics,
        resume_id: config.resumeId,
        job_description_id: config.jobDescriptionId,
      });
      setInterviewId(res.interview_id);
      setCurrentQuestion(res.first_question);
      setTimeline([]);
      setReport(null);
      setPhase("in_progress");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to start interview");
    } finally {
      setIsSubmitting(false);
    }
  }, []);

  const submitAnswer = useCallback(
    async (answerText: string) => {
      if (!interviewId || !currentQuestion) return;
      setError(null);
      setIsSubmitting(true);
      try {
        const res = await interviewClient.submitAnswer(interviewId, currentQuestion.id, answerText);
        setTimeline((prev) => [
          ...prev,
          {
            question: currentQuestion,
            answerText,
            evaluation: res.evaluation,
            reasoning: res.evaluation_reasoning,
          },
        ]);

        if (res.interview_status === "completed" || !res.next_question) {
          setCurrentQuestion(null);
          setPhase("ending");
          const rep = await interviewClient.getReport(interviewId);
          setReport(rep);
          setPhase("completed");
        } else {
          setCurrentQuestion(res.next_question);
        }
      } catch (err) {
        setError(err instanceof ApiError ? err.message : "Failed to submit answer");
      } finally {
        setIsSubmitting(false);
      }
    },
    [interviewId, currentQuestion]
  );

  const endEarly = useCallback(async () => {
    if (!interviewId) return;
    setError(null);
    setIsSubmitting(true);
    setPhase("ending");
    try {
      await interviewClient.end(interviewId);
      const rep = await interviewClient.getReport(interviewId);
      setReport(rep);
      setPhase("completed");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to end interview");
      setPhase("in_progress");
    } finally {
      setIsSubmitting(false);
    }
  }, [interviewId]);

  const reset = useCallback(() => {
    setPhase("setup");
    setInterviewId(null);
    setCurrentQuestion(null);
    setTimeline([]);
    setReport(null);
    setError(null);
  }, []);

  return {
    phase,
    interviewId,
    currentQuestion,
    timeline,
    report,
    isSubmitting,
    error,
    start,
    submitAnswer,
    endEarly,
    reset,
  };
}

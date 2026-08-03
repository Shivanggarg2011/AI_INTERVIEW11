"use client";

import { useCallback, useState } from "react";

import { ApiError, interviewClient } from "@/api/interviewClient";
import type { CodingLanguage, CodingProblem, CodingSubmissionResult } from "@/lib/types";

export function useCodingInterview() {
  const [problem, setProblem] = useState<CodingProblem | null>(null);
  const [language, setLanguage] = useState<CodingLanguage>("python");
  const [codeByLanguage, setCodeByLanguage] = useState<Record<string, string>>({});
  const [result, setResult] = useState<CodingSubmissionResult | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const generate = useCallback(async (category: string, difficulty: string, topics: string[] = []) => {
    setError(null);
    setIsGenerating(true);
    setResult(null);
    try {
      const p = await interviewClient.generateCodingProblem({ category, difficulty, topics });
      setProblem(p);
      setCodeByLanguage(p.starter_code);
      setLanguage((p.languages[0] as CodingLanguage) ?? "python");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to generate coding problem");
    } finally {
      setIsGenerating(false);
    }
  }, []);

  const setCode = useCallback(
    (code: string) => {
      setCodeByLanguage((prev) => ({ ...prev, [language]: code }));
    },
    [language]
  );

  const submit = useCallback(async () => {
    if (!problem) return;
    setError(null);
    setIsSubmitting(true);
    try {
      const res = await interviewClient.submitCode(problem.id, language, codeByLanguage[language] ?? "");
      setResult(res);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to submit code");
    } finally {
      setIsSubmitting(false);
    }
  }, [problem, language, codeByLanguage]);

  return {
    problem,
    language,
    setLanguage,
    code: codeByLanguage[language] ?? "",
    setCode,
    result,
    isGenerating,
    isSubmitting,
    error,
    generate,
    submit,
  };
}

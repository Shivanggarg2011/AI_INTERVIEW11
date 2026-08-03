"use client";

import { useState } from "react";

import { ApiError, interviewClient } from "@/api/interviewClient";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import type { JobDescriptionOut } from "@/lib/types";

export function JobDescriptionInput({ onSubmitted }: { onSubmitted: (jd: JobDescriptionOut) => void }) {
  const [text, setText] = useState("");
  const [submitted, setSubmitted] = useState<JobDescriptionOut | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async () => {
    if (text.trim().length < 20) {
      setError("Paste a bit more of the job description (at least 20 characters).");
      return;
    }
    setError(null);
    setIsSubmitting(true);
    try {
      const jd = await interviewClient.submitJobDescription(text.trim());
      setSubmitted(jd);
      onSubmitted(jd);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to process job description");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="flex flex-col gap-2">
      <label className="text-sm font-medium">Job Description (optional)</label>
      <Textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Paste the job description here..."
        disabled={isSubmitting || !!submitted}
      />
      {error && <p className="text-xs text-red-500">{error}</p>}
      {!submitted && (
        <Button size="sm" variant="outline" onClick={handleSubmit} disabled={isSubmitting || !text.trim()}>
          {isSubmitting ? "Processing..." : "Use This Job Description"}
        </Button>
      )}
      {submitted && (
        <p className="text-xs text-green-600">
          {submitted.extracted_data.role_title || "Job description"} processed
          {submitted.extracted_data.required_skills.length > 0 &&
            ` — ${submitted.extracted_data.required_skills.slice(0, 6).join(", ")}`}
        </p>
      )}
    </div>
  );
}

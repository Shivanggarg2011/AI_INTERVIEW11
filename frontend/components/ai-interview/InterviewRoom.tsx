"use client";

import { useState } from "react";

import { AnswerInput } from "@/components/ai-interview/AnswerInput";
import { AnswerTimeline } from "@/components/ai-interview/AnswerTimeline";
import { JobDescriptionInput } from "@/components/ai-interview/JobDescriptionInput";
import { ProgressIndicator } from "@/components/ai-interview/ProgressIndicator";
import { QuestionCard } from "@/components/ai-interview/QuestionCard";
import { ReportViewer } from "@/components/ai-interview/ReportViewer";
import { ResumeUpload } from "@/components/ai-interview/ResumeUpload";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useInterview } from "@/hooks/useInterview";
import type { Difficulty, InterviewType } from "@/lib/types";

const INTERVIEW_TYPES: InterviewType[] = ["technical", "behavioral", "mixed"];
const DIFFICULTIES: Difficulty[] = ["easy", "medium", "hard", "adaptive"];
const DURATIONS = [15, 30, 45, 60];
const MAX_QUESTIONS = 20;

export function InterviewRoom() {
  const { phase, currentQuestion, timeline, report, isSubmitting, error, start, submitAnswer, endEarly, reset } =
    useInterview();

  const [interviewType, setInterviewType] = useState<InterviewType>("technical");
  const [difficulty, setDifficulty] = useState<Difficulty>("adaptive");
  const [duration, setDuration] = useState(30);
  const [resumeId, setResumeId] = useState<string | null>(null);
  const [jobDescriptionId, setJobDescriptionId] = useState<string | null>(null);

  if (phase === "setup") {
    return (
      <Card className="mx-auto max-w-lg">
        <CardHeader>
          <CardTitle>Start Interview</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-5">
          <div className="flex flex-col gap-2">
            <label className="text-sm font-medium">Interview Type</label>
            <div className="flex gap-2">
              {INTERVIEW_TYPES.map((t) => (
                <Button
                  key={t}
                  variant={interviewType === t ? "default" : "outline"}
                  size="sm"
                  onClick={() => setInterviewType(t)}
                >
                  {t}
                </Button>
              ))}
            </div>
          </div>

          <div className="flex flex-col gap-2">
            <label className="text-sm font-medium">Difficulty</label>
            <div className="flex gap-2">
              {DIFFICULTIES.map((d) => (
                <Button
                  key={d}
                  variant={difficulty === d ? "default" : "outline"}
                  size="sm"
                  onClick={() => setDifficulty(d)}
                >
                  {d}
                </Button>
              ))}
            </div>
          </div>

          <div className="flex flex-col gap-2">
            <label className="text-sm font-medium">Duration</label>
            <div className="flex gap-2">
              {DURATIONS.map((d) => (
                <Button
                  key={d}
                  variant={duration === d ? "default" : "outline"}
                  size="sm"
                  onClick={() => setDuration(d)}
                >
                  {d} min
                </Button>
              ))}
            </div>
          </div>

          <ResumeUpload onUploaded={(resume) => setResumeId(resume.id)} />
          <JobDescriptionInput onSubmitted={(jd) => setJobDescriptionId(jd.id)} />

          {error && <p className="text-sm text-red-500">{error}</p>}

          <Button
            disabled={isSubmitting}
            onClick={() =>
              start({
                interviewType,
                difficulty,
                durationMinutes: duration,
                topics: [],
                resumeId,
                jobDescriptionId,
              })
            }
          >
            {isSubmitting ? "Starting..." : "Start Interview"}
          </Button>
        </CardContent>
      </Card>
    );
  }

  if (phase === "completed" && report) {
    return (
      <div className="mx-auto flex max-w-2xl flex-col gap-4">
        <ReportViewer report={report} />
        <Button variant="outline" onClick={reset}>
          Start New Interview
        </Button>
      </div>
    );
  }

  return (
    <div className="mx-auto flex max-w-2xl flex-col gap-5">
      <ProgressIndicator questionsAsked={timeline.length} maxQuestions={MAX_QUESTIONS} />

      {currentQuestion && phase === "in_progress" && (
        <>
          <QuestionCard question={currentQuestion} />
          <AnswerInput onSubmit={submitAnswer} disabled={isSubmitting} />
        </>
      )}

      {phase === "ending" && <p className="text-sm text-muted-foreground">Generating your report...</p>}

      {error && <p className="text-sm text-red-500">{error}</p>}

      <AnswerTimeline entries={[...timeline].reverse()} />

      {phase === "in_progress" && (
        <Button variant="ghost" size="sm" onClick={endEarly} disabled={isSubmitting} className="self-start">
          End Interview Now
        </Button>
      )}
    </div>
  );
}

"use client";

import { useEffect, useRef, useState } from "react";

import { CameraPreview } from "@/components/ai-interview/CameraPreview";
import { CoachingPanel } from "@/components/ai-interview/CoachingPanel";
import { MicrophoneIndicator } from "@/components/ai-interview/MicrophoneIndicator";
import { PermissionGate } from "@/components/ai-interview/PermissionGate";
import { QuestionCard } from "@/components/ai-interview/QuestionCard";
import { ReportViewer } from "@/components/ai-interview/ReportViewer";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { interviewClient } from "@/api/interviewClient";
import { useVisionCoaching } from "@/hooks/useVisionCoaching";
import { useVoiceInterview } from "@/hooks/useVoiceInterview";
import type { Difficulty, InterviewReport, InterviewType } from "@/lib/types";

const INTERVIEW_TYPES: InterviewType[] = ["technical", "behavioral", "mixed"];
const DIFFICULTIES: Difficulty[] = ["easy", "medium", "hard", "adaptive"];
const DURATIONS = [15, 30, 45, 60];

type SetupPhase = "setup" | "permissions" | "live" | "fetching_report" | "report";

export function VoiceInterviewRoom() {
  const [setupPhase, setSetupPhase] = useState<SetupPhase>("setup");
  const [interviewType, setInterviewType] = useState<InterviewType>("technical");
  const [difficulty, setDifficulty] = useState<Difficulty>("adaptive");
  const [duration, setDuration] = useState(30);
  const [interviewId, setInterviewId] = useState<string | null>(null);
  const [mediaStream, setMediaStream] = useState<MediaStream | null>(null);
  const [startError, setStartError] = useState<string | null>(null);
  const [report, setReport] = useState<InterviewReport | null>(null);

  const audioRef = useRef<HTMLAudioElement>(null);

  const voice = useVoiceInterview(setupPhase === "live" ? interviewId : null, mediaStream);
  const coaching = useVisionCoaching(mediaStream, setupPhase === "live");
  const coachingRef = useRef(coaching);
  coachingRef.current = coaching;

  useEffect(() => {
    if (voice.questionAudioUrl && audioRef.current) {
      audioRef.current.src = voice.questionAudioUrl;
      audioRef.current.play().catch(() => {
        // Autoplay can be blocked until the user interacts with the page once; the
        // candidate can still read the question text and start recording manually.
      });
    }
  }, [voice.questionAudioUrl]);

  useEffect(() => {
    if (voice.phase === "completed" && interviewId) {
      setSetupPhase("fetching_report");
      const m = coachingRef.current;
      interviewClient
        .submitCoachingSummary({
          interview_id: interviewId,
          face_visible_pct: m.faceVisiblePct,
          eye_contact_pct: m.eyeContactPct,
          head_direction_breakdown: m.headDirectionBreakdown,
          speaking_seconds: m.speakingSeconds,
          silence_seconds: m.silenceSeconds,
        })
        .catch(() => {
          // Coaching metrics are non-essential — never block report delivery on this.
        });
      interviewClient.getReport(interviewId).then((r) => {
        setReport(r);
        setSetupPhase("report");
      });
    }
  }, [voice.phase, interviewId]);

  const handleStart = async () => {
    setStartError(null);
    try {
      const res = await interviewClient.start({
        interview_type: interviewType,
        difficulty,
        duration_minutes: duration,
        topics: [],
      });
      setInterviewId(res.interview_id);
      setSetupPhase("permissions");
    } catch (err) {
      setStartError(err instanceof Error ? err.message : "Failed to start interview");
    }
  };

  if (setupPhase === "setup") {
    return (
      <Card className="mx-auto max-w-lg">
        <CardHeader>
          <CardTitle>Start Voice Interview</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-5">
          <div className="flex flex-col gap-2">
            <label className="text-sm font-medium">Interview Type</label>
            <div className="flex gap-2">
              {INTERVIEW_TYPES.map((t) => (
                <Button key={t} variant={interviewType === t ? "default" : "outline"} size="sm" onClick={() => setInterviewType(t)}>
                  {t}
                </Button>
              ))}
            </div>
          </div>
          <div className="flex flex-col gap-2">
            <label className="text-sm font-medium">Difficulty</label>
            <div className="flex gap-2">
              {DIFFICULTIES.map((d) => (
                <Button key={d} variant={difficulty === d ? "default" : "outline"} size="sm" onClick={() => setDifficulty(d)}>
                  {d}
                </Button>
              ))}
            </div>
          </div>
          <div className="flex flex-col gap-2">
            <label className="text-sm font-medium">Duration</label>
            <div className="flex gap-2">
              {DURATIONS.map((d) => (
                <Button key={d} variant={duration === d ? "default" : "outline"} size="sm" onClick={() => setDuration(d)}>
                  {d} min
                </Button>
              ))}
            </div>
          </div>
          {startError && <p className="text-sm text-red-500">{startError}</p>}
          <Button onClick={handleStart}>Continue to Device Check</Button>
        </CardContent>
      </Card>
    );
  }

  if (setupPhase === "permissions") {
    return (
      <PermissionGate
        onReady={(stream) => {
          setMediaStream(stream);
          setSetupPhase("live");
        }}
      />
    );
  }

  if (setupPhase === "fetching_report") {
    return <p className="text-center text-sm text-muted-foreground">Generating your report...</p>;
  }

  if (setupPhase === "report" && report) {
    return <ReportViewer report={report} />;
  }

  // live voice interview
  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-5">
      <audio ref={audioRef} onEnded={voice.onQuestionAudioEnded} hidden />

      <div className="flex items-start justify-between gap-4">
        <div className="flex flex-1 flex-col gap-4">
          {voice.currentQuestion && <QuestionCard question={voice.currentQuestion} />}

          <div className="flex items-center gap-3">
            <MicrophoneIndicator
              active={voice.phase === "listening"}
              label={
                voice.phase === "ai_speaking"
                  ? "AI is speaking..."
                  : voice.phase === "listening"
                    ? "Your turn — press Record"
                    : voice.phase === "processing"
                      ? "Processing your answer..."
                      : "Connecting..."
              }
            />
          </div>

          {voice.liveTranscript && (
            <Card className="bg-muted/40">
              <CardContent className="p-4 text-sm">
                <span className="text-xs text-muted-foreground">You said: </span>
                {voice.liveTranscript}
              </CardContent>
            </Card>
          )}

          <div className="flex gap-2">
            <Button
              onClick={voice.startRecording}
              disabled={voice.phase !== "listening"}
              variant={voice.phase === "listening" ? "default" : "outline"}
            >
              Start Recording
            </Button>
            <Button onClick={voice.stopRecording} variant="outline">
              Stop & Submit
            </Button>
            <Button onClick={voice.endEarly} variant="ghost" size="sm">
              End Interview Now
            </Button>
          </div>

          {voice.error && <p className="text-sm text-red-500">{voice.error}</p>}
        </div>

        <div className="flex flex-col items-center gap-2">
          <CameraPreview stream={mediaStream} />
          <Badge variant="muted">{voice.timeline.length} answered</Badge>
          <CoachingPanel metrics={coaching} />
        </div>
      </div>
    </div>
  );
}

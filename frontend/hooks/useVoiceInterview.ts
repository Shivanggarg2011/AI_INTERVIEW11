"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import type { AnswerScores, Question, WsServerMessage } from "@/lib/types";

export interface VoiceTimelineEntry {
  question: Question;
  transcript: string;
  evaluation: AnswerScores;
  reasoning: string;
}

export type VoicePhase = "connecting" | "ai_speaking" | "listening" | "processing" | "completed" | "error";

function wsUrlFor(interviewId: string): string {
  const httpBase = process.env.NEXT_PUBLIC_AI_INTERVIEW_API_URL ?? "http://localhost:8000";
  const wsBase = httpBase.replace(/^http/, "ws");
  return `${wsBase}/ws/ai-interview/${interviewId}`;
}

export function useVoiceInterview(interviewId: string | null, micStream: MediaStream | null) {
  const [phase, setPhase] = useState<VoicePhase>("connecting");
  const [currentQuestion, setCurrentQuestion] = useState<Question | null>(null);
  const [questionAudioUrl, setQuestionAudioUrl] = useState<string | null>(null);
  const [liveTranscript, setLiveTranscript] = useState<string | null>(null);
  const [timeline, setTimeline] = useState<VoiceTimelineEntry[]>([]);
  const [error, setError] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const pendingQuestionRef = useRef<Question | null>(null);
  const liveTranscriptRef = useRef<string | null>(null);

  useEffect(() => {
    if (!interviewId) return;

    const ws = new WebSocket(wsUrlFor(interviewId));
    ws.binaryType = "arraybuffer";
    wsRef.current = ws;

    ws.onopen = () => setPhase("ai_speaking");

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data) as WsServerMessage;

      switch (msg.type) {
        case "question": {
          pendingQuestionRef.current = msg.question;
          setCurrentQuestion(msg.question);
          liveTranscriptRef.current = null;
          setLiveTranscript(null);
          if (msg.audio_base64) {
            const audioUrl = `data:audio/wav;base64,${msg.audio_base64}`;
            setQuestionAudioUrl(audioUrl);
            setPhase("ai_speaking");
          } else {
            setPhase("listening");
          }
          break;
        }
        case "transcript": {
          liveTranscriptRef.current = msg.text;
          setLiveTranscript(msg.text);
          setPhase("processing");
          break;
        }
        case "evaluation": {
          const question = pendingQuestionRef.current;
          if (question) {
            setTimeline((prev) => [
              ...prev,
              {
                question,
                transcript: liveTranscriptRef.current ?? "",
                evaluation: msg.evaluation,
                reasoning: msg.reasoning,
              },
            ]);
          }
          break;
        }
        case "completed": {
          setPhase("completed");
          ws.close();
          break;
        }
        case "error": {
          setError(msg.detail);
          setPhase("listening");
          break;
        }
      }
    };

    ws.onerror = () => {
      setError("Connection to the interview voice channel failed.");
      setPhase("error");
    };

    return () => {
      ws.close();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [interviewId]);

  const onQuestionAudioEnded = useCallback(() => {
    setPhase("listening");
  }, []);

  const startRecording = useCallback(() => {
    if (!micStream || phase !== "listening") return;
    chunksRef.current = [];
    const audioOnlyStream = new MediaStream(micStream.getAudioTracks());
    const recorder = new MediaRecorder(audioOnlyStream, { mimeType: "audio/webm;codecs=opus" });
    recorder.ondataavailable = (e) => {
      if (e.data.size > 0) chunksRef.current.push(e.data);
    };
    recorder.onstop = async () => {
      const blob = new Blob(chunksRef.current, { type: "audio/webm" });
      const buffer = await blob.arrayBuffer();
      wsRef.current?.send(buffer);
      setPhase("processing");
    };
    recorder.start(250);
    recorderRef.current = recorder;
  }, [micStream, phase]);

  const stopRecording = useCallback(() => {
    recorderRef.current?.stop();
  }, []);

  const endEarly = useCallback(() => {
    wsRef.current?.send(JSON.stringify({ type: "end" }));
  }, []);

  return {
    phase,
    currentQuestion,
    questionAudioUrl,
    liveTranscript,
    timeline,
    error,
    startRecording,
    stopRecording,
    endEarly,
    onQuestionAudioEnded,
  };
}

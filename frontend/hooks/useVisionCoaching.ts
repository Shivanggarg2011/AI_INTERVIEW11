"use client";

import { useEffect, useRef, useState } from "react";

export type HeadDirection = "center" | "left" | "right" | "up" | "down";

export interface CoachingMetrics {
  isReady: boolean;
  faceVisible: boolean;
  headDirection: HeadDirection;
  faceVisiblePct: number;
  eyeContactPct: number;
  headDirectionBreakdown: Record<HeadDirection, number>;
  speakingSeconds: number;
  silenceSeconds: number;
}

const YAW_CENTER_THRESHOLD = 0.12; // fraction of face width the nose can drift and still count as "center"
const PITCH_CENTER_THRESHOLD = 0.12;
const AUDIO_SPEAKING_THRESHOLD = 8; // RMS (0-100 scale) above which we count as "speaking"

const EMPTY_BREAKDOWN: Record<HeadDirection, number> = { center: 0, left: 0, right: 0, up: 0, down: 0 };

/**
 * Coaching-only client-side analysis of the candidate's camera/mic feed:
 * face visibility, an approximate head-direction/eye-contact heuristic (via
 * MediaPipe Face Landmarker's nose/eye landmark positions — not clinical-grade
 * gaze tracking), and speaking vs. silence duration (via mic RMS level).
 *
 * These metrics must never be used for hiring decisions — coaching feedback only.
 */
export function useVisionCoaching(stream: MediaStream | null, active: boolean) {
  const [metrics, setMetrics] = useState<CoachingMetrics>({
    isReady: false,
    faceVisible: false,
    headDirection: "center",
    faceVisiblePct: 0,
    eyeContactPct: 0,
    headDirectionBreakdown: { ...EMPTY_BREAKDOWN },
    speakingSeconds: 0,
    silenceSeconds: 0,
  });

  const videoRef = useRef<HTMLVideoElement | null>(null);
  const rafRef = useRef<number | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const lastTickRef = useRef<number>(performance.now());

  const totalSamplesRef = useRef(0);
  const faceVisibleSamplesRef = useRef(0);
  const eyeContactSamplesRef = useRef(0);
  const directionCountsRef = useRef<Record<HeadDirection, number>>({ ...EMPTY_BREAKDOWN });
  const speakingSecondsRef = useRef(0);
  const silenceSecondsRef = useRef(0);

  useEffect(() => {
    if (!stream || !active) return;

    let cancelled = false;
    let faceLandmarker: import("@mediapipe/tasks-vision").FaceLandmarker | null = null;

    const video = document.createElement("video");
    video.muted = true;
    video.playsInline = true;
    video.srcObject = stream;
    video.play().catch(() => {});
    videoRef.current = video;

    const audioCtx = new AudioContext();
    const source = audioCtx.createMediaStreamSource(stream);
    const analyser = audioCtx.createAnalyser();
    analyser.fftSize = 512;
    source.connect(analyser);
    audioCtxRef.current = audioCtx;
    analyserRef.current = analyser;

    async function setup() {
      const { FaceLandmarker, FilesetResolver } = await import("@mediapipe/tasks-vision");
      const filesetResolver = await FilesetResolver.forVisionTasks(
        "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.17/wasm"
      );
      faceLandmarker = await FaceLandmarker.createFromOptions(filesetResolver, {
        baseOptions: {
          modelAssetPath:
            "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
          delegate: "GPU",
        },
        runningMode: "VIDEO",
        numFaces: 1,
      });

      if (cancelled) return;
      setMetrics((m) => ({ ...m, isReady: true }));
      lastTickRef.current = performance.now();
      tick();
    }

    function classifyDirection(landmarks: { x: number; y: number }[]): HeadDirection {
      // 1 = nose tip, 33/263 = left/right eye outer corners, 10/152 = forehead/chin (MediaPipe face mesh indices)
      const nose = landmarks[1];
      const leftEye = landmarks[33];
      const rightEye = landmarks[263];
      const forehead = landmarks[10];
      const chin = landmarks[152];
      if (!nose || !leftEye || !rightEye || !forehead || !chin) return "center";

      const faceWidth = Math.abs(rightEye.x - leftEye.x) || 0.2;
      const faceHeight = Math.abs(chin.y - forehead.y) || 0.3;
      const eyeMidX = (leftEye.x + rightEye.x) / 2;
      const eyeMidY = (leftEye.y + rightEye.y) / 2;

      const yawOffset = (nose.x - eyeMidX) / faceWidth;
      const pitchOffset = (nose.y - eyeMidY) / faceHeight;

      if (Math.abs(yawOffset) > YAW_CENTER_THRESHOLD) return yawOffset > 0 ? "right" : "left";
      if (Math.abs(pitchOffset) > PITCH_CENTER_THRESHOLD) return pitchOffset > 0 ? "down" : "up";
      return "center";
    }

    function sampleAudio(deltaSeconds: number) {
      if (!analyserRef.current) return;
      const data = new Uint8Array(analyserRef.current.frequencyBinCount);
      analyserRef.current.getByteTimeDomainData(data);
      const rms = Math.sqrt(data.reduce((sum, v) => sum + (v - 128) ** 2, 0) / data.length);
      if (rms > AUDIO_SPEAKING_THRESHOLD) {
        speakingSecondsRef.current += deltaSeconds;
      } else {
        silenceSecondsRef.current += deltaSeconds;
      }
    }

    function tick() {
      if (cancelled || !faceLandmarker || !videoRef.current) return;

      const now = performance.now();
      const deltaSeconds = (now - lastTickRef.current) / 1000;
      lastTickRef.current = now;
      sampleAudio(deltaSeconds);

      if (videoRef.current.readyState >= 2) {
        const result = faceLandmarker.detectForVideo(videoRef.current, now);
        totalSamplesRef.current += 1;

        const landmarks = result.faceLandmarks?.[0];
        const faceVisible = !!landmarks;
        let direction: HeadDirection = "center";

        if (faceVisible) {
          faceVisibleSamplesRef.current += 1;
          direction = classifyDirection(landmarks);
          directionCountsRef.current[direction] += 1;
          if (direction === "center") eyeContactSamplesRef.current += 1;
        }

        const total = totalSamplesRef.current;
        const visible = faceVisibleSamplesRef.current;
        const breakdown = { ...EMPTY_BREAKDOWN };
        (Object.keys(breakdown) as HeadDirection[]).forEach((k) => {
          breakdown[k] = visible > 0 ? (directionCountsRef.current[k] / visible) * 100 : 0;
        });

        setMetrics({
          isReady: true,
          faceVisible,
          headDirection: direction,
          faceVisiblePct: total > 0 ? (visible / total) * 100 : 0,
          eyeContactPct: visible > 0 ? (eyeContactSamplesRef.current / visible) * 100 : 0,
          headDirectionBreakdown: breakdown,
          speakingSeconds: speakingSecondsRef.current,
          silenceSeconds: silenceSecondsRef.current,
        });
      }

      rafRef.current = requestAnimationFrame(tick);
    }

    setup().catch((err) => {
      console.error("Vision coaching setup failed:", err);
    });

    return () => {
      cancelled = true;
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      faceLandmarker?.close();
      audioCtx.close();
      video.srcObject = null;
    };
  }, [stream, active]);

  return metrics;
}

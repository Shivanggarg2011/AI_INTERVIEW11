"use client";

import { useRef, useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

type Step = "idle" | "requesting" | "granted" | "denied";

export function PermissionGate({
  onReady,
}: {
  onReady: (stream: MediaStream) => void;
}) {
  const [step, setStep] = useState<Step>("idle");
  const [error, setError] = useState<string | null>(null);
  const [audioCheckPassed, setAudioCheckPassed] = useState(false);
  const [isRecordingCheck, setIsRecordingCheck] = useState(false);
  const streamRef = useRef<MediaStream | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const rafRef = useRef<number | null>(null);
  const [level, setLevel] = useState(0);

  const requestPermissions = async () => {
    setStep("requesting");
    setError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: true });
      streamRef.current = stream;
      setStep("granted");
    } catch (err) {
      setError(
        err instanceof Error
          ? `Could not access microphone/camera: ${err.message}`
          : "Could not access microphone/camera."
      );
      setStep("denied");
    }
  };

  const runAudioCheck = () => {
    const stream = streamRef.current;
    if (!stream) return;
    setIsRecordingCheck(true);

    const audioCtx = new AudioContext();
    const source = audioCtx.createMediaStreamSource(stream);
    const analyser = audioCtx.createAnalyser();
    analyser.fftSize = 512;
    source.connect(analyser);
    analyserRef.current = analyser;

    const data = new Uint8Array(analyser.frequencyBinCount);
    let peak = 0;
    const start = performance.now();

    const tick = () => {
      analyser.getByteTimeDomainData(data);
      const rms = Math.sqrt(data.reduce((sum, v) => sum + (v - 128) ** 2, 0) / data.length);
      peak = Math.max(peak, rms);
      setLevel(Math.min(100, (rms / 40) * 100));

      if (performance.now() - start < 3000) {
        rafRef.current = requestAnimationFrame(tick);
      } else {
        setIsRecordingCheck(false);
        setAudioCheckPassed(peak > 2);
        audioCtx.close();
      }
    };
    tick();
  };

  const finish = () => {
    if (streamRef.current) onReady(streamRef.current);
  };

  return (
    <Card className="mx-auto max-w-lg">
      <CardHeader>
        <CardTitle>Device Check</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        {step !== "granted" && (
          <>
            <p className="text-sm text-muted-foreground">
              This interview needs microphone and camera access. Camera is used only for a live
              preview and (later) coaching feedback — never for hiring decisions.
            </p>
            <Button onClick={requestPermissions} disabled={step === "requesting"}>
              {step === "requesting" ? "Requesting..." : "Grant Microphone & Camera Access"}
            </Button>
            {error && <p className="text-sm text-red-500">{error}</p>}
          </>
        )}

        {step === "granted" && (
          <>
            <p className="text-sm text-muted-foreground">
              Speak for a moment so we can confirm your microphone is picking up audio.
            </p>
            <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
              <div
                className="h-full bg-primary transition-all"
                style={{ width: `${level}%` }}
              />
            </div>
            <Button onClick={runAudioCheck} disabled={isRecordingCheck} variant="outline">
              {isRecordingCheck ? "Listening... (3s)" : "Run Audio Check"}
            </Button>
            {audioCheckPassed && (
              <p className="text-sm text-green-600">Microphone check passed.</p>
            )}
            {!audioCheckPassed && !isRecordingCheck && level === 0 && (
              <p className="text-xs text-muted-foreground">No audio detected yet — try again.</p>
            )}
            <Button onClick={finish} disabled={!audioCheckPassed}>
              Continue to Interview
            </Button>
          </>
        )}
      </CardContent>
    </Card>
  );
}

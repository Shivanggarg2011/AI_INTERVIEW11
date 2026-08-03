import { Eye, EyeOff } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { CoachingMetrics } from "@/hooks/useVisionCoaching";

export function CoachingPanel({ metrics }: { metrics: CoachingMetrics }) {
  const speakingTotal = metrics.speakingSeconds + metrics.silenceSeconds;
  const speakingPct = speakingTotal > 0 ? (metrics.speakingSeconds / speakingTotal) * 100 : 0;

  return (
    <Card className="bg-muted/30">
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm">Coaching Feedback (live)</CardTitle>
          {metrics.faceVisible ? (
            <Eye className="h-4 w-4 text-green-600" />
          ) : (
            <EyeOff className="h-4 w-4 text-muted-foreground" />
          )}
        </div>
      </CardHeader>
      <CardContent className="flex flex-col gap-2 text-xs">
        <Badge variant="outline" className="w-fit">
          Coaching only — never used in hiring decisions
        </Badge>
        {!metrics.isReady && <p className="text-muted-foreground">Loading vision model...</p>}
        {metrics.isReady && (
          <>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Face visible</span>
              <span>{Math.round(metrics.faceVisiblePct)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Eye contact (approx.)</span>
              <span>{Math.round(metrics.eyeContactPct)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Head direction</span>
              <span className="capitalize">{metrics.headDirection}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Speaking / silence</span>
              <span>
                {metrics.speakingSeconds.toFixed(0)}s / {metrics.silenceSeconds.toFixed(0)}s ({Math.round(speakingPct)}%
                talking)
              </span>
            </div>
          </>
        )}
      </CardContent>
    </Card>
  );
}

"use client";

import {
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
} from "recharts";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { InterviewReport } from "@/lib/types";

function formatDimension(key: string): string {
  return key
    .split("_")
    .map((w) => w[0].toUpperCase() + w.slice(1))
    .join(" ");
}

export function ReportViewer({ report }: { report: InterviewReport }) {
  const radarData = Object.entries(report.radar_data).map(([key, value]) => ({
    dimension: formatDimension(key),
    score: Math.round(value),
  }));

  return (
    <div className="flex flex-col gap-6">
      <Card>
        <CardHeader>
          <CardTitle>Overall Score: {Math.round(report.overall_score)}/100</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">{report.summary}</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Performance Breakdown</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 11 }} />
                <Radar dataKey="score" stroke="hsl(var(--primary))" fill="hsl(var(--primary))" fillOpacity={0.35} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Strengths</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="flex flex-col gap-2 text-sm">
              {report.strengths.map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ul>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Weaknesses</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="flex flex-col gap-2 text-sm">
              {report.weaknesses.map((w, i) => (
                <li key={i}>{w}</li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>

      {(report.learning_roadmap.length > 0 ||
        report.recommended_leetcode_topics.length > 0 ||
        report.recommended_resources.length > 0) && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          {report.learning_roadmap.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Learning Roadmap</CardTitle>
              </CardHeader>
              <CardContent>
                <ol className="flex list-inside list-decimal flex-col gap-2 text-sm">
                  {report.learning_roadmap.map((s, i) => (
                    <li key={i}>{s}</li>
                  ))}
                </ol>
              </CardContent>
            </Card>
          )}
          {report.recommended_leetcode_topics.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Recommended LeetCode Topics</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex flex-wrap gap-1.5">
                  {report.recommended_leetcode_topics.map((t, i) => (
                    <Badge key={i} variant="muted">
                      {t}
                    </Badge>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
          {report.recommended_resources.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Recommended Resources</CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="flex flex-col gap-2 text-sm">
                  {report.recommended_resources.map((r, i) => (
                    <li key={i}>{r}</li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          )}
        </div>
      )}

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Transcript</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          {report.transcript.map((entry, i) => (
            <div key={i} className="flex flex-col gap-1 border-b border-border pb-4 last:border-none">
              <div className="flex items-center gap-2 text-xs text-muted-foreground">
                <Badge variant="outline">{entry.category}</Badge>
                <span>score {Math.round(entry.scores.overall)}/100</span>
                {entry.is_followup && <Badge variant="muted">follow-up</Badge>}
              </div>
              <p className="text-sm font-medium">{entry.question}</p>
              <p className="text-sm text-muted-foreground">{entry.answer}</p>
              <p className="text-xs italic text-muted-foreground">{entry.reasoning}</p>
            </div>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}

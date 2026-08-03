import { CheckCircle2, XCircle } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import type { CodingSubmissionResult } from "@/lib/types";

const STATUS_LABEL: Record<CodingSubmissionResult["status"], string> = {
  pending: "Pending",
  passed: "All tests passed",
  partial: "Some tests passed",
  failed: "Tests failed",
  error: "Compile/runtime error",
};

export function CodingResultPanel({ result }: { result: CodingSubmissionResult }) {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="text-base">{STATUS_LABEL[result.status]}</CardTitle>
          <Badge variant={result.status === "passed" ? "default" : "outline"}>
            {result.passed_count}/{result.total_count} passed
          </Badge>
        </div>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        <div className="flex flex-col gap-2">
          {result.test_results.map((r, i) => (
            <div key={i} className="flex items-center gap-2 rounded-md bg-muted/40 p-2 text-xs">
              {r.passed ? (
                <CheckCircle2 className="h-4 w-4 shrink-0 text-green-600" />
              ) : (
                <XCircle className="h-4 w-4 shrink-0 text-red-500" />
              )}
              <span>
                {r.is_hidden ? "Hidden case" : "Visible case"} — {r.status_description}
              </span>
              {r.time_seconds != null && (
                <span className={cn("ml-auto text-muted-foreground")}>{r.time_seconds.toFixed(3)}s</span>
              )}
            </div>
          ))}
        </div>

        {result.ai_evaluation.explanation && (
          <div className="flex flex-col gap-2 border-t border-border pt-4">
            <p className="text-xs font-medium uppercase text-muted-foreground">AI Evaluation</p>
            <div className="flex gap-4 text-sm">
              {result.ai_evaluation.correctness != null && (
                <span>Correctness: {Math.round(result.ai_evaluation.correctness)}/100</span>
              )}
              {result.ai_evaluation.code_quality != null && (
                <span>Code Quality: {Math.round(result.ai_evaluation.code_quality)}/100</span>
              )}
            </div>
            {result.ai_evaluation.complexity && (
              <p className="text-sm text-muted-foreground">Complexity: {result.ai_evaluation.complexity}</p>
            )}
            {result.ai_evaluation.edge_cases.length > 0 && (
              <ul className="list-inside list-disc text-sm text-muted-foreground">
                {result.ai_evaluation.edge_cases.map((ec, i) => (
                  <li key={i}>{ec}</li>
                ))}
              </ul>
            )}
            <p className="text-sm">{result.ai_evaluation.explanation}</p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import type { TimelineEntry } from "@/hooks/useInterview";

export function AnswerTimeline({ entries }: { entries: TimelineEntry[] }) {
  if (entries.length === 0) return null;

  return (
    <div className="flex flex-col gap-3">
      {entries.map((entry, i) => (
        <Card key={entry.question.id} className="bg-muted/40">
          <CardContent className="flex flex-col gap-2 p-4">
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <span>Q{i + 1}</span>
              <Badge variant="outline">{entry.question.category}</Badge>
              <Badge variant="muted">score {Math.round(entry.evaluation.overall)}/100</Badge>
            </div>
            <p className="text-sm font-medium">{entry.question.text}</p>
            <p className="text-sm text-muted-foreground">{entry.answerText}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}

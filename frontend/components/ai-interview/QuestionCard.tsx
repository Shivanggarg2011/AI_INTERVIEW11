import { Badge } from "@/components/ui/badge";
import { Card, CardHeader, CardTitle } from "@/components/ui/card";
import type { Question } from "@/lib/types";

export function QuestionCard({ question }: { question: Question }) {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center gap-2">
          <Badge variant="outline">{question.category}</Badge>
          <Badge variant="muted">{question.difficulty}</Badge>
          {question.is_followup && <Badge variant="muted">follow-up</Badge>}
        </div>
        <CardTitle className="text-xl font-normal leading-snug">{question.text}</CardTitle>
      </CardHeader>
    </Card>
  );
}

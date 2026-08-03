import { Progress } from "@/components/ui/progress";

export function ProgressIndicator({
  questionsAsked,
  maxQuestions,
}: {
  questionsAsked: number;
  maxQuestions: number;
}) {
  const pct = (questionsAsked / maxQuestions) * 100;
  return (
    <div className="flex flex-col gap-1">
      <div className="flex justify-between text-xs text-muted-foreground">
        <span>Progress</span>
        <span>
          {questionsAsked} / {maxQuestions} questions
        </span>
      </div>
      <Progress value={pct} />
    </div>
  );
}

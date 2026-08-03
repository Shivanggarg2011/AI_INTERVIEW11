import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { CodingProblem } from "@/lib/types";

export function CodingProblemView({ problem }: { problem: CodingProblem }) {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center gap-2">
          <Badge variant="outline">{problem.category}</Badge>
          <Badge variant="muted">{problem.difficulty}</Badge>
        </div>
        <CardTitle>{problem.title}</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        <p className="whitespace-pre-wrap text-sm text-muted-foreground">{problem.description}</p>

        {problem.visible_test_cases.length > 0 && (
          <div className="flex flex-col gap-2">
            <p className="text-xs font-medium uppercase text-muted-foreground">Example Test Cases</p>
            {problem.visible_test_cases.map((tc, i) => (
              <div key={i} className="rounded-md bg-muted/40 p-3 text-xs">
                <div>
                  <span className="text-muted-foreground">Input: </span>
                  <code className="whitespace-pre-wrap">{tc.input}</code>
                </div>
                <div>
                  <span className="text-muted-foreground">Output: </span>
                  <code className="whitespace-pre-wrap">{tc.expected_output}</code>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}

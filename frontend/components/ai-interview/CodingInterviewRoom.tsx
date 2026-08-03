"use client";

import { useState } from "react";

import { CodingEditor } from "@/components/ai-interview/CodingEditor";
import { CodingProblemView } from "@/components/ai-interview/CodingProblemView";
import { CodingResultPanel } from "@/components/ai-interview/CodingResultPanel";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useCodingInterview } from "@/hooks/useCodingInterview";
import type { CodingLanguage } from "@/lib/types";

const CATEGORIES = ["Arrays", "Strings", "Dynamic Programming", "Graphs", "Trees", "System Design"];
const DIFFICULTIES = ["easy", "medium", "hard"];

export function CodingInterviewRoom() {
  const {
    problem,
    language,
    setLanguage,
    code,
    setCode,
    result,
    isGenerating,
    isSubmitting,
    error,
    generate,
    submit,
  } = useCodingInterview();

  const [category, setCategory] = useState(CATEGORIES[0]);
  const [difficulty, setDifficulty] = useState(DIFFICULTIES[1]);

  if (!problem) {
    return (
      <Card className="mx-auto max-w-lg">
        <CardHeader>
          <CardTitle>Start Coding Interview</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-5">
          <div className="flex flex-col gap-2">
            <label className="text-sm font-medium">Category</label>
            <div className="flex flex-wrap gap-2">
              {CATEGORIES.map((c) => (
                <Button key={c} size="sm" variant={category === c ? "default" : "outline"} onClick={() => setCategory(c)}>
                  {c}
                </Button>
              ))}
            </div>
          </div>
          <div className="flex flex-col gap-2">
            <label className="text-sm font-medium">Difficulty</label>
            <div className="flex gap-2">
              {DIFFICULTIES.map((d) => (
                <Button key={d} size="sm" variant={difficulty === d ? "default" : "outline"} onClick={() => setDifficulty(d)}>
                  {d}
                </Button>
              ))}
            </div>
          </div>
          {error && <p className="text-sm text-red-500">{error}</p>}
          <Button onClick={() => generate(category, difficulty)} disabled={isGenerating}>
            {isGenerating ? "Generating problem..." : "Generate Problem"}
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-4">
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <CodingProblemView problem={problem} />
        <CodingEditor
          languages={problem.languages as CodingLanguage[]}
          language={language}
          onLanguageChange={setLanguage}
          code={code}
          onCodeChange={setCode}
          onSubmit={submit}
          isSubmitting={isSubmitting}
        />
      </div>

      {error && <p className="text-sm text-red-500">{error}</p>}
      {result && <CodingResultPanel result={result} />}
    </div>
  );
}

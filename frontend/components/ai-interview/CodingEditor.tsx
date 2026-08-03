"use client";

import Editor from "@monaco-editor/react";

import { Button } from "@/components/ui/button";
import type { CodingLanguage } from "@/lib/types";

const MONACO_LANGUAGE_MAP: Record<CodingLanguage, string> = {
  python: "python",
  javascript: "javascript",
  java: "java",
  cpp: "cpp",
  go: "go",
  rust: "rust",
};

export function CodingEditor({
  languages,
  language,
  onLanguageChange,
  code,
  onCodeChange,
  onSubmit,
  isSubmitting,
}: {
  languages: CodingLanguage[];
  language: CodingLanguage;
  onLanguageChange: (lang: CodingLanguage) => void;
  code: string;
  onCodeChange: (code: string) => void;
  onSubmit: () => void;
  isSubmitting?: boolean;
}) {
  return (
    <div className="flex h-full flex-col gap-2">
      <div className="flex items-center justify-between">
        <div className="flex gap-2">
          {languages.map((lang) => (
            <Button
              key={lang}
              size="sm"
              variant={lang === language ? "default" : "outline"}
              onClick={() => onLanguageChange(lang)}
            >
              {lang}
            </Button>
          ))}
        </div>
        <Button onClick={onSubmit} disabled={isSubmitting}>
          {isSubmitting ? "Running..." : "Run & Submit"}
        </Button>
      </div>
      <div className="overflow-hidden rounded-md border border-border">
        <Editor
          height="420px"
          language={MONACO_LANGUAGE_MAP[language]}
          theme="vs-dark"
          value={code}
          onChange={(value) => onCodeChange(value ?? "")}
          options={{
            minimap: { enabled: false },
            fontSize: 13,
            scrollBeyondLastLine: false,
          }}
        />
      </div>
    </div>
  );
}

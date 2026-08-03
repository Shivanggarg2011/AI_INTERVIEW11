"use client";

import { useState } from "react";

import { ApiError, interviewClient } from "@/api/interviewClient";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import type { ResumeOut } from "@/lib/types";

export function ResumeUpload({ onUploaded }: { onUploaded: (resume: ResumeOut) => void }) {
  const [resume, setResume] = useState<ResumeOut | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFile = async (file: File) => {
    if (file.type !== "application/pdf") {
      setError("Please upload a PDF file.");
      return;
    }
    setError(null);
    setIsUploading(true);
    try {
      const uploaded = await interviewClient.uploadResume(file);
      setResume(uploaded);
      onUploaded(uploaded);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to upload resume");
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="flex flex-col gap-2">
      <label className="text-sm font-medium">Resume (optional, PDF)</label>
      <input
        type="file"
        accept="application/pdf"
        disabled={isUploading}
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) handleFile(file);
        }}
        className="text-sm"
      />
      {isUploading && <p className="text-xs text-muted-foreground">Parsing resume...</p>}
      {error && <p className="text-xs text-red-500">{error}</p>}
      {resume && (
        <div className="flex flex-col gap-2 rounded-md bg-muted/40 p-3 text-xs">
          <p className="font-medium">{resume.filename} parsed</p>
          {resume.extracted_data.skills.length > 0 && (
            <div className="flex flex-wrap gap-1">
              {resume.extracted_data.skills.slice(0, 12).map((s) => (
                <Badge key={s} variant="muted">
                  {s}
                </Badge>
              ))}
            </div>
          )}
          {resume.extracted_data.projects.length > 0 && (
            <p className="text-muted-foreground">
              {resume.extracted_data.projects.length} project(s) found:{" "}
              {resume.extracted_data.projects.map((p) => p.name).join(", ")}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

import { Mic, MicOff } from "lucide-react";

import { cn } from "@/lib/utils";

export function MicrophoneIndicator({ active, label }: { active: boolean; label: string }) {
  return (
    <div className="flex items-center gap-2 text-sm">
      <span
        className={cn(
          "flex h-8 w-8 items-center justify-center rounded-full border",
          active ? "border-red-500 bg-red-500/10 text-red-500" : "border-border text-muted-foreground"
        )}
      >
        {active ? <Mic className="h-4 w-4 animate-pulse" /> : <MicOff className="h-4 w-4" />}
      </span>
      <span className="text-muted-foreground">{label}</span>
    </div>
  );
}

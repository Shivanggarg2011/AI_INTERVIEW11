import Link from "next/link";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-4 p-8">
      <h1 className="text-2xl font-semibold">AI Interview — Standalone Dev Shell</h1>
      <p className="text-muted-foreground max-w-md text-center">
        This is a temporary route for standalone testing of the AI Interview module. In the main
        project, mount <code>components/ai-interview</code> wherever the interview should live.
      </p>
      <Link href="/interview" className="underline">
        Go to /interview (text-only, Phase 1)
      </Link>
      <Link href="/interview/voice" className="underline">
        Go to /interview/voice (voice, Phase 2)
      </Link>
      <Link href="/interview/coding" className="underline">
        Go to /interview/coding (coding, Phase 3)
      </Link>
    </main>
  );
}

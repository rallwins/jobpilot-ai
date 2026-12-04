import Link from "next/link";
import { Button } from "@/components/ui/button";

export default function HomePage() {
  return (
    <div className="mx-auto flex min-h-screen max-w-5xl flex-col justify-center px-4 py-16">
      <p className="mb-3 text-sm font-medium uppercase tracking-[0.2em] text-brand">
        Asia/Kolkata · Manual apply only
      </p>
      <h1 className="font-display text-5xl leading-tight text-brand-strong md:text-6xl">
        JobPilot AI
      </h1>
      <p className="mt-4 max-w-2xl text-lg text-muted">
        Discover fresh openings, eliminate duplicates, rank matches against your
        resume, and manage applications — without ever submitting one for you.
      </p>
      <div className="mt-8 flex flex-wrap gap-3">
        <Link href="/login">
          <Button>Sign in</Button>
        </Link>
        <Link href="/register">
          <Button variant="secondary">Create account</Button>
        </Link>
      </div>
    </div>
  );
}

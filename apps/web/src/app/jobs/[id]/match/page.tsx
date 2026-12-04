import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { AppShell } from "@/components/app-shell";
import { createClient } from "@/lib/supabase/server";
import type { JobMatchRow, JobRow } from "@/lib/types";

export default async function MatchAnalysisPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const { data: job } = await supabase.from("jobs").select("*").eq("id", id).maybeSingle();
  if (!job) notFound();
  const { data: match } = await supabase
    .from("job_matches")
    .select("*")
    .eq("user_id", user.id)
    .eq("job_id", id)
    .maybeSingle();

  const jobRow = job as JobRow;
  const matchRow = match as JobMatchRow | null;

  return (
    <AppShell email={user.email}>
      <div className="mx-auto max-w-3xl space-y-6">
        <Link href={`/jobs/${id}`} className="text-sm text-brand underline">
          ← Back to job
        </Link>
        <h1 className="font-display text-3xl text-brand-strong">AI match analysis</h1>
        <p className="text-muted">
          {jobRow.title} · {jobRow.company_name}
        </p>
        {matchRow ? (
          <div className="space-y-4 rounded-2xl border border-border bg-card p-6 shadow-sm">
            <p className="text-4xl font-semibold text-brand">
              {Math.round(Number(matchRow.match_score))}%
            </p>
            <p className="text-sm">{matchRow.explanation}</p>
            <div className="grid gap-2 sm:grid-cols-2">
              {Object.entries(matchRow.scoring_breakdown || {}).map(([k, v]) => (
                <div key={k} className="rounded-lg bg-brand-soft/60 px-3 py-2 text-sm">
                  <div className="text-muted">{k.replaceAll("_", " ")}</div>
                  <div className="font-semibold">{v}</div>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <p className="text-sm text-muted">
            No stored match yet. Run scoring via the API (`POST /matching/score`) after resume upload.
          </p>
        )}
      </div>
    </AppShell>
  );
}

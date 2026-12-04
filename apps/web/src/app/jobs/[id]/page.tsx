import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { AppShell } from "@/components/app-shell";
import { createClient } from "@/lib/supabase/server";
import { ApplicationActions } from "@/components/application-actions";
import { AssistPanel } from "@/components/assist-panel";
import type { ApplicationRow, JobMatchRow, JobRow } from "@/lib/types";

export default async function JobDetailPage({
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

  const [{ data: match }, { data: application }] = await Promise.all([
    supabase
      .from("job_matches")
      .select("*")
      .eq("user_id", user.id)
      .eq("job_id", id)
      .maybeSingle(),
    supabase
      .from("applications")
      .select("*")
      .eq("user_id", user.id)
      .eq("job_id", id)
      .maybeSingle(),
  ]);

  const jobRow = job as JobRow;
  const matchRow = match as JobMatchRow | null;
  const appRow = application as ApplicationRow | null;

  return (
    <AppShell email={user.email}>
      <div className="mx-auto max-w-4xl space-y-6">
        <Link href="/jobs" className="text-sm text-brand underline">
          ← Back to discover
        </Link>
        <div className="rounded-2xl border border-border bg-card p-6 shadow-sm">
          <h1 className="font-display text-3xl text-brand-strong">{jobRow.title}</h1>
          <p className="mt-2 text-muted">
            {jobRow.company_name}
            {jobRow.location_raw ? ` · ${jobRow.location_raw}` : ""}
            {jobRow.work_arrangement ? ` · ${jobRow.work_arrangement}` : ""}
          </p>
          <div className="mt-4 flex flex-wrap gap-4 text-sm text-muted">
            <span>Source: {jobRow.primary_source_code ?? "—"}</span>
            <span>Freshness: {jobRow.freshness_class}</span>
            <a
              href={jobRow.canonical_url}
              target="_blank"
              rel="noreferrer"
              className="text-brand underline"
            >
              Original listing
            </a>
          </div>
        </div>

        {matchRow ? (
          <div className="rounded-2xl border border-border bg-card p-6 shadow-sm">
            <h2 className="font-display text-2xl text-brand-strong">AI match analysis</h2>
            <p className="mt-2 text-3xl font-semibold text-brand">
              {Math.round(Number(matchRow.match_score))}%
            </p>
            <p className="mt-2 text-sm text-muted">
              Recommendation: {matchRow.recommendation ?? "—"} · Experience:{" "}
              {matchRow.experience_match ?? "—"} · Location: {matchRow.location_match ?? "—"} ·
              Seniority: {matchRow.seniority_match ?? "—"}
            </p>
            <p className="mt-4 text-sm leading-relaxed">{matchRow.explanation}</p>
            {matchRow.risk_factors?.length ? (
              <ul className="mt-3 list-disc pl-5 text-sm text-warning">
                {matchRow.risk_factors.map((r) => (
                  <li key={r}>{r}</li>
                ))}
              </ul>
            ) : null}
            <Link href={`/jobs/${id}/match`} className="mt-4 inline-block text-sm text-brand underline">
              Full scoring breakdown
            </Link>
          </div>
        ) : (
          <div className="rounded-2xl border border-dashed border-border bg-white/70 p-5 text-sm text-muted">
            No match score yet. Matching runs after resume upload / discovery (Phase 4).
          </div>
        )}

        <ApplicationActions
          jobId={id}
          application={appRow}
        />

        <AssistPanel
          jobId={id}
          jobTitle={jobRow.title}
          companyName={jobRow.company_name}
          description={jobRow.description}
          locationRaw={jobRow.location_raw}
          workArrangement={jobRow.work_arrangement}
          freshnessClass={jobRow.freshness_class}
        />

        {jobRow.description ? (
          <div className="rounded-2xl border border-border bg-card p-6 shadow-sm">
            <h2 className="font-display text-2xl text-brand-strong">Job description</h2>
            <pre className="mt-4 whitespace-pre-wrap font-sans text-sm leading-relaxed text-foreground/90">
              {jobRow.description}
            </pre>
          </div>
        ) : null}
      </div>
    </AppShell>
  );
}

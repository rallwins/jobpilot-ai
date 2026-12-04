import { redirect } from "next/navigation";
import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { JobCard } from "@/components/job-card";
import { createClient } from "@/lib/supabase/server";
import type { ApplicationRow, JobMatchRow, JobRow } from "@/lib/types";

const SAVED_STATUSES = [
  "Interested",
  "Resume Prepared",
  "Ready for Review",
  "Recommended",
];

export default async function SavedJobsPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const { data: apps } = await supabase
    .from("applications")
    .select("*, jobs(*)")
    .eq("user_id", user.id)
    .in("status", SAVED_STATUSES)
    .order("status_changed_at", { ascending: false });

  const rows = (apps ?? []) as ApplicationRow[];
  const jobIds = rows.map((r) => r.job_id).filter(Boolean);
  const { data: matches } = jobIds.length
    ? await supabase
        .from("job_matches")
        .select("*")
        .eq("user_id", user.id)
        .in("job_id", jobIds)
    : { data: [] as JobMatchRow[] };

  const matchByJob = new Map(
    ((matches ?? []) as JobMatchRow[]).map((m) => [m.job_id, m]),
  );

  return (
    <AppShell email={user.email}>
      <div className="space-y-6">
        <div>
          <h1 className="font-display text-3xl text-brand-strong">Saved jobs</h1>
          <p className="mt-1 text-sm text-muted">
            Jobs marked Interested / Recommended / Resume Prepared / Ready for Review.
          </p>
        </div>
        {rows.length === 0 ? (
          <p className="rounded-2xl border border-dashed border-border bg-white/70 p-8 text-sm text-muted">
            No saved jobs yet.{" "}
            <Link href="/jobs" className="text-brand underline">
              Discover openings
            </Link>{" "}
            and mark them Interested.
          </p>
        ) : (
          <div className="grid gap-4">
            {rows.map((row) =>
              row.jobs ? (
                <JobCard
                  key={row.id}
                  job={row.jobs as JobRow}
                  match={matchByJob.get(row.job_id)}
                  status={row.status}
                />
              ) : null,
            )}
          </div>
        )}
      </div>
    </AppShell>
  );
}

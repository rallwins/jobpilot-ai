import { redirect } from "next/navigation";
import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { JobCard } from "@/components/job-card";
import { createClient } from "@/lib/supabase/server";
import type { ApplicationStatus, JobMatchRow, JobRow } from "@/lib/types";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

function first(value: string | string[] | undefined) {
  return Array.isArray(value) ? value[0] : value;
}

export default async function JobsPage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const params = await searchParams;
  const q = first(params.q)?.trim() ?? "";
  const source = first(params.source)?.trim() ?? "";
  const arrangement = first(params.arrangement)?.trim() ?? "";
  const freshness = first(params.freshness)?.trim() ?? "";
  const minScore = Number(first(params.min_score) ?? "0");

  let jobsQuery = supabase
    .from("jobs")
    .select("*")
    .in("freshness_class", ["fresh", "recent", "date_unverified", "older"])
    .order("discovered_at", { ascending: false })
    .limit(100);

  if (q) {
    jobsQuery = jobsQuery.or(
      `title.ilike.%${q}%,company_name.ilike.%${q}%,location_raw.ilike.%${q}%`,
    );
  }
  if (source) jobsQuery = jobsQuery.eq("primary_source_code", source);
  if (arrangement) jobsQuery = jobsQuery.eq("work_arrangement", arrangement);
  if (freshness) jobsQuery = jobsQuery.eq("freshness_class", freshness);

  const { data: jobs } = await jobsQuery;
  const jobRows = (jobs ?? []) as JobRow[];

  const jobIds = jobRows.map((j) => j.id);
  const [{ data: matches }, { data: applications }] = await Promise.all([
    jobIds.length
      ? supabase
          .from("job_matches")
          .select("*")
          .eq("user_id", user.id)
          .in("job_id", jobIds)
      : Promise.resolve({ data: [] as JobMatchRow[] }),
    jobIds.length
      ? supabase
          .from("applications")
          .select("job_id,status")
          .eq("user_id", user.id)
          .in("job_id", jobIds)
      : Promise.resolve({ data: [] as { job_id: string; status: ApplicationStatus }[] }),
  ]);

  const matchByJob = new Map(
    ((matches ?? []) as JobMatchRow[]).map((m) => [m.job_id, m]),
  );
  const statusByJob = new Map(
    ((applications ?? []) as { job_id: string; status: ApplicationStatus }[]).map(
      (a) => [a.job_id, a.status],
    ),
  );

  const filtered = jobRows.filter((job) => {
    const match = matchByJob.get(job.id);
    if (minScore > 0 && (!match || Number(match.match_score) < minScore)) {
      return false;
    }
    return true;
  });

  return (
    <AppShell email={user.email}>
      <div className="space-y-6">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h1 className="font-display text-3xl text-brand-strong">Discover jobs</h1>
            <p className="mt-1 text-sm text-muted">
              Primary recommendations prefer Fresh and Recent listings. Dates are never invented.
            </p>
          </div>
          <Link href="/jobs/ingest" className="text-sm text-brand underline">
            Manual URL ingest
          </Link>
        </div>

        <form className="grid gap-3 rounded-2xl border border-border bg-card p-4 shadow-sm md:grid-cols-5">
          <input
            name="q"
            defaultValue={q}
            placeholder="Title, company, location"
            className="rounded-lg border border-border px-3 py-2 text-sm md:col-span-2"
          />
          <input
            name="source"
            defaultValue={source}
            placeholder="Source"
            className="rounded-lg border border-border px-3 py-2 text-sm"
          />
          <select
            name="arrangement"
            defaultValue={arrangement}
            className="rounded-lg border border-border px-3 py-2 text-sm"
          >
            <option value="">Any arrangement</option>
            <option value="remote">Remote</option>
            <option value="hybrid">Hybrid</option>
            <option value="onsite">Onsite</option>
          </select>
          <select
            name="freshness"
            defaultValue={freshness}
            className="rounded-lg border border-border px-3 py-2 text-sm"
          >
            <option value="">Any freshness</option>
            <option value="fresh">Fresh</option>
            <option value="recent">Recent</option>
            <option value="older">Older</option>
            <option value="date_unverified">Date unverified</option>
          </select>
          <input
            name="min_score"
            type="number"
            min={0}
            max={100}
            defaultValue={minScore || ""}
            placeholder="Min score"
            className="rounded-lg border border-border px-3 py-2 text-sm"
          />
          <button
            type="submit"
            className="rounded-lg bg-brand px-4 py-2 text-sm font-medium text-white md:col-span-5 md:w-fit"
          >
            Apply filters
          </button>
        </form>

        <div className="grid gap-4">
          {filtered.length === 0 ? (
            <p className="rounded-2xl border border-dashed border-border bg-white/70 p-8 text-sm text-muted">
              No jobs yet. Configure job sources and run discovery, or use manual URL ingest.
            </p>
          ) : (
            filtered.map((job) => (
              <JobCard
                key={job.id}
                job={job}
                match={matchByJob.get(job.id)}
                status={statusByJob.get(job.id)}
              />
            ))
          )}
        </div>
      </div>
    </AppShell>
  );
}

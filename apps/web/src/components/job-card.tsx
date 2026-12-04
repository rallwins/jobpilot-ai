import Link from "next/link";
import type { JobMatchRow, JobRow, ApplicationStatus } from "@/lib/types";

export function JobCard({
  job,
  match,
  status,
}: {
  job: JobRow;
  match?: JobMatchRow | null;
  status?: ApplicationStatus | null;
}) {
  const score = match?.match_score;
  return (
    <article className="rounded-2xl border border-border bg-card p-5 shadow-sm transition hover:border-brand/40">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <Link
            href={`/jobs/${job.id}`}
            className="font-display text-xl text-brand-strong hover:underline"
          >
            {job.title}
          </Link>
          <p className="mt-1 text-sm text-muted">
            {job.company_name}
            {job.location_raw ? ` · ${job.location_raw}` : ""}
            {job.work_arrangement ? ` · ${job.work_arrangement}` : ""}
          </p>
        </div>
        {typeof score === "number" ? (
          <div className="rounded-full bg-brand-soft px-3 py-1 text-sm font-semibold text-brand-strong">
            {Math.round(score)}% match
          </div>
        ) : null}
      </div>
      <dl className="mt-4 grid gap-2 text-xs text-muted sm:grid-cols-2">
        <div>
          <dt className="uppercase tracking-wide">Posted</dt>
          <dd className="text-foreground">
            {job.posted_at
              ? new Date(job.posted_at).toLocaleString("en-IN", {
                  timeZone: "Asia/Kolkata",
                })
              : "Unverified"}
          </dd>
        </div>
        <div>
          <dt className="uppercase tracking-wide">Discovered</dt>
          <dd className="text-foreground">
            {new Date(job.discovered_at).toLocaleString("en-IN", {
              timeZone: "Asia/Kolkata",
            })}
          </dd>
        </div>
        <div>
          <dt className="uppercase tracking-wide">Source</dt>
          <dd className="text-foreground">{job.primary_source_code ?? "—"}</dd>
        </div>
        <div>
          <dt className="uppercase tracking-wide">Freshness</dt>
          <dd className="text-foreground">{job.freshness_class}</dd>
        </div>
      </dl>
      {match ? (
        <div className="mt-3 flex flex-wrap gap-2 text-xs">
          {(match.matched_skills ?? []).slice(0, 6).map((s) => (
            <span key={s} className="rounded-full bg-brand-soft px-2 py-0.5 text-brand-strong">
              {s}
            </span>
          ))}
          {(match.missing_skills ?? []).slice(0, 4).map((s) => (
            <span key={s} className="rounded-full bg-amber-50 px-2 py-0.5 text-warning">
              missing: {s}
            </span>
          ))}
        </div>
      ) : null}
      <div className="mt-4 flex flex-wrap items-center gap-3 text-sm">
        {status ? (
          <span className="rounded-full border border-border px-2 py-0.5 text-muted">
            {status}
          </span>
        ) : null}
        <a
          href={job.canonical_url}
          target="_blank"
          rel="noreferrer"
          className="text-brand underline"
        >
          Open original listing
        </a>
        <Link href={`/jobs/${job.id}`} className="text-brand underline">
          Details
        </Link>
      </div>
    </article>
  );
}

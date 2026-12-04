import { redirect } from "next/navigation";
import { AppShell } from "@/components/app-shell";
import { createClient } from "@/lib/supabase/server";

async function countOrZero(
  query: PromiseLike<{ count: number | null; error: { message: string } | null }>,
) {
  const { count, error } = await query;
  if (error) return 0;
  return count ?? 0;
}

export default async function DashboardPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) redirect("/login");

  const [
    totalJobs,
    freshJobs,
    recentJobs,
    excellentMatches,
    goodMatches,
    applied,
    interviews,
  ] = await Promise.all([
    countOrZero(
      supabase.from("jobs").select("*", { count: "exact", head: true }),
    ),
    countOrZero(
      supabase
        .from("jobs")
        .select("*", { count: "exact", head: true })
        .eq("freshness_class", "fresh"),
    ),
    countOrZero(
      supabase
        .from("jobs")
        .select("*", { count: "exact", head: true })
        .eq("freshness_class", "recent"),
    ),
    countOrZero(
      supabase
        .from("job_matches")
        .select("*", { count: "exact", head: true })
        .eq("user_id", user.id)
        .gte("match_score", 85),
    ),
    countOrZero(
      supabase
        .from("job_matches")
        .select("*", { count: "exact", head: true })
        .eq("user_id", user.id)
        .gte("match_score", 70)
        .lt("match_score", 85),
    ),
    countOrZero(
      supabase
        .from("applications")
        .select("*", { count: "exact", head: true })
        .eq("user_id", user.id)
        .eq("status", "Applied"),
    ),
    countOrZero(
      supabase
        .from("applications")
        .select("*", { count: "exact", head: true })
        .eq("user_id", user.id)
        .eq("status", "Interview Scheduled"),
    ),
  ]);

  const widgets = [
    { label: "Jobs discovered", value: totalJobs },
    { label: "Fresh (24h)", value: freshJobs },
    { label: "Recent (48h)", value: recentJobs },
    { label: "Excellent matches", value: excellentMatches },
    { label: "Good matches", value: goodMatches },
    { label: "Applications submitted", value: applied },
    { label: "Interviews scheduled", value: interviews },
  ];

  return (
    <AppShell email={user.email}>
      <div className="space-y-6">
        <div>
          <h1 className="font-display text-3xl text-brand-strong">Dashboard</h1>
          <p className="mt-1 text-muted">
            Discovery runs at 08:00 and 16:00 IST. Digests at 08:15 and 16:15 IST.
          </p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {widgets.map((w) => (
            <div
              key={w.label}
              className="rounded-2xl border border-border bg-card p-5 shadow-sm"
            >
              <div className="text-sm text-muted">{w.label}</div>
              <div className="mt-2 text-3xl font-semibold text-brand-strong">
                {w.value}
              </div>
            </div>
          ))}
        </div>
        <div className="rounded-2xl border border-dashed border-border bg-white/60 p-5 text-sm text-muted">
          Core rule: JobPilot never submits applications. Marking a job as{" "}
          <strong className="text-foreground">Applied</strong> always requires
          your explicit confirmation.
        </div>
      </div>
    </AppShell>
  );
}

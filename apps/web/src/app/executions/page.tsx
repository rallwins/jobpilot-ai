import { redirect } from "next/navigation";
import { AppShell } from "@/components/app-shell";
import { createClient } from "@/lib/supabase/server";

export default async function ExecutionsPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const { data: runs } = await supabase
    .from("search_runs")
    .select("id,run_type,status,started_at,finished_at,metrics,error")
    .order("started_at", { ascending: false })
    .limit(30);

  return (
    <AppShell email={user.email}>
      <div className="space-y-6">
        <div>
          <h1 className="font-display text-3xl text-brand-strong">Execution history</h1>
          <p className="mt-1 text-sm text-muted">
            Discovery at 08:00 / 16:00 IST. Digest at 08:15 / 16:15 IST.
          </p>
        </div>
        <div className="overflow-x-auto rounded-2xl border border-border bg-card shadow-sm">
          <table className="min-w-full text-left text-sm">
            <thead className="border-b border-border bg-brand-soft/40 text-xs uppercase tracking-wide text-muted">
              <tr>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Started</th>
                <th className="px-4 py-3">Finished</th>
                <th className="px-4 py-3">Error</th>
              </tr>
            </thead>
            <tbody>
              {(runs ?? []).length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-8 text-muted">
                    No runs yet. Configure GitHub Actions secrets to trigger discovery.
                  </td>
                </tr>
              ) : (
                (runs ?? []).map((run) => (
                  <tr key={run.id} className="border-b border-border/70">
                    <td className="px-4 py-3">{run.run_type}</td>
                    <td className="px-4 py-3">{run.status}</td>
                    <td className="px-4 py-3 text-muted">
                      {run.started_at
                        ? new Date(run.started_at).toLocaleString("en-IN", {
                            timeZone: "Asia/Kolkata",
                          })
                        : "—"}
                    </td>
                    <td className="px-4 py-3 text-muted">
                      {run.finished_at
                        ? new Date(run.finished_at).toLocaleString("en-IN", {
                            timeZone: "Asia/Kolkata",
                          })
                        : "—"}
                    </td>
                    <td className="px-4 py-3 text-danger">{run.error || ""}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </AppShell>
  );
}

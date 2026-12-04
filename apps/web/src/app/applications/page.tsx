import { redirect } from "next/navigation";
import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { createClient } from "@/lib/supabase/server";
import type { ApplicationRow } from "@/lib/types";

export default async function ApplicationsPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const { data } = await supabase
    .from("applications")
    .select("*, jobs(*)")
    .eq("user_id", user.id)
    .order("status_changed_at", { ascending: false });

  const rows = (data ?? []) as ApplicationRow[];

  return (
    <AppShell email={user.email}>
      <div className="space-y-6">
        <div>
          <h1 className="font-display text-3xl text-brand-strong">Application tracker</h1>
          <p className="mt-1 text-sm text-muted">
            Track progress manually. Applied status always requires your confirmation.
          </p>
        </div>
        <div className="overflow-x-auto rounded-2xl border border-border bg-card shadow-sm">
          <table className="min-w-full text-left text-sm">
            <thead className="border-b border-border bg-brand-soft/50 text-xs uppercase tracking-wide text-muted">
              <tr>
                <th className="px-4 py-3">Role</th>
                <th className="px-4 py-3">Company</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Updated</th>
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody>
              {rows.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-8 text-muted">
                    No applications yet. Save a job from Discover to start tracking.
                  </td>
                </tr>
              ) : (
                rows.map((row) => (
                  <tr key={row.id} className="border-b border-border/70">
                    <td className="px-4 py-3 font-medium">
                      {row.jobs?.title ?? "Job"}
                    </td>
                    <td className="px-4 py-3 text-muted">
                      {row.jobs?.company_name ?? "—"}
                    </td>
                    <td className="px-4 py-3">{row.status}</td>
                    <td className="px-4 py-3 text-muted">
                      {new Date(row.status_changed_at).toLocaleString("en-IN", {
                        timeZone: "Asia/Kolkata",
                      })}
                    </td>
                    <td className="px-4 py-3">
                      <Link href={`/jobs/${row.job_id}`} className="text-brand underline">
                        Open
                      </Link>
                    </td>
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

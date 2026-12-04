"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { createClient } from "@/lib/supabase/client";

type SourceRow = {
  code: string;
  name: string;
  enabled: boolean;
  last_success_at: string | null;
  last_failure_at: string | null;
  last_error: string | null;
};

export default function AdminPage() {
  const router = useRouter();
  const [email, setEmail] = useState<string | null>(null);
  const [sources, setSources] = useState<SourceRow[]>([]);
  const [health, setHealth] = useState<Record<string, unknown> | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    async function load() {
      if (!process.env.NEXT_PUBLIC_SUPABASE_URL) {
        setError("Configure Supabase first.");
        return;
      }
      const supabase = createClient();
      const {
        data: { user },
      } = await supabase.auth.getUser();
      if (!user) {
        router.push("/login");
        return;
      }
      setEmail(user.email ?? null);
      const { data } = await supabase
        .from("job_sources")
        .select("code,name,enabled,last_success_at,last_failure_at,last_error")
        .order("name");
      setSources((data as SourceRow[]) ?? []);

      try {
        const api = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
        const res = await fetch(`${api}/health`);
        setHealth(await res.json());
      } catch {
        setHealth({ status: "unreachable" });
      }
    }
    void load();
  }, [router]);

  async function runDiscovery() {
    setRunning(true);
    setMessage(null);
    setError(null);
    const apiBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    // Cron secret must stay server-side — instruct operator how to trigger discovery.
    setError(
      `Discovery requires CRON_SECRET on the API host. Trigger via GitHub Actions or: curl -X POST ${apiBase}/internal/discovery/run -H 'X-Cron-Secret: …'`,
    );
    setRunning(false);
    setMessage(`API health: ${JSON.stringify(health)}`);
  }

  return (
    <AppShell email={email}>
      <div className="space-y-6">
        <div>
          <h1 className="font-display text-3xl text-brand-strong">System administration</h1>
          <p className="mt-1 text-sm text-muted">
            Source status, API health, and operator actions. Service-role keys stay server-side only.
          </p>
        </div>

        <div className="rounded-2xl border border-border bg-card p-5 text-sm">
          <h2 className="font-medium">API health</h2>
          <pre className="mt-2 overflow-x-auto rounded-lg bg-brand-soft/40 p-3 text-xs">
            {JSON.stringify(health, null, 2)}
          </pre>
          <Button className="mt-3" variant="secondary" onClick={runDiscovery} disabled={running}>
            How to run discovery
          </Button>
          {error ? <p className="mt-2 text-sm text-warning">{error}</p> : null}
          {message ? <p className="mt-2 text-sm text-muted">{message}</p> : null}
        </div>

        <div className="overflow-x-auto rounded-2xl border border-border bg-card shadow-sm">
          <table className="min-w-full text-left text-sm">
            <thead className="border-b border-border bg-brand-soft/40 text-xs uppercase tracking-wide text-muted">
              <tr>
                <th className="px-4 py-3">Source</th>
                <th className="px-4 py-3">Enabled</th>
                <th className="px-4 py-3">Last success</th>
                <th className="px-4 py-3">Last failure</th>
                <th className="px-4 py-3">Error</th>
              </tr>
            </thead>
            <tbody>
              {sources.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-8 text-muted">
                    No job_sources rows yet. Apply migrations / seed sources.
                  </td>
                </tr>
              ) : (
                sources.map((s) => (
                  <tr key={s.code} className="border-b border-border/70">
                    <td className="px-4 py-3 font-medium">
                      {s.name} <span className="text-muted">({s.code})</span>
                    </td>
                    <td className="px-4 py-3">{s.enabled ? "Yes" : "No"}</td>
                    <td className="px-4 py-3 text-muted">
                      {s.last_success_at
                        ? new Date(s.last_success_at).toLocaleString("en-IN", {
                            timeZone: "Asia/Kolkata",
                          })
                        : "—"}
                    </td>
                    <td className="px-4 py-3 text-muted">
                      {s.last_failure_at
                        ? new Date(s.last_failure_at).toLocaleString("en-IN", {
                            timeZone: "Asia/Kolkata",
                          })
                        : "—"}
                    </td>
                    <td className="px-4 py-3 text-danger">{s.last_error || ""}</td>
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

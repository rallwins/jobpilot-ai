import { redirect } from "next/navigation";
import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { createClient } from "@/lib/supabase/server";

export default async function NotificationsPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: prefs }, { data: notes }] = await Promise.all([
    supabase.from("user_preferences").select("*").eq("user_id", user.id).maybeSingle(),
    supabase
      .from("notifications")
      .select("id,template,status,sent_at,dedupe_key")
      .eq("user_id", user.id)
      .order("created_at", { ascending: false })
      .limit(20),
  ]);

  return (
    <AppShell email={user.email}>
      <div className="space-y-6">
        <div>
          <h1 className="font-display text-3xl text-brand-strong">Notifications</h1>
          <p className="mt-1 text-sm text-muted">
            Digests send at 08:15 and 16:15 IST. Duplicate job alerts are suppressed via dedupe keys.
          </p>
        </div>
        <div className="rounded-2xl border border-border bg-card p-5 text-sm">
          <p>
            Email digests:{" "}
            <strong>{prefs?.email_digest_enabled ? "Enabled" : "Disabled"}</strong>
          </p>
          <p className="mt-1 text-muted">Recipient: {prefs?.digest_email || user.email}</p>
          <Link href="/preferences" className="mt-3 inline-block text-brand underline">
            Manage preferences / unsubscribe
          </Link>
        </div>
        <div className="rounded-2xl border border-border bg-card p-5">
          <h2 className="font-medium">Recent notification history</h2>
          <ul className="mt-3 space-y-2 text-sm">
            {(notes ?? []).length === 0 ? (
              <li className="text-muted">No notifications recorded yet.</li>
            ) : (
              (notes ?? []).map((n) => (
                <li key={n.id} className="flex flex-wrap justify-between gap-2 border-b border-border/60 py-2">
                  <span>
                    {n.template} · {n.status}
                  </span>
                  <span className="text-muted">
                    {n.sent_at
                      ? new Date(n.sent_at).toLocaleString("en-IN", { timeZone: "Asia/Kolkata" })
                      : "pending"}
                  </span>
                </li>
              ))
            )}
          </ul>
        </div>
      </div>
    </AppShell>
  );
}

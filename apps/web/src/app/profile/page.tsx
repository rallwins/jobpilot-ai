"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { createClient } from "@/lib/supabase/client";
import { DEFAULT_PROFILE } from "@/lib/defaults";

type Profile = {
  full_name: string;
  email: string;
  headline: string;
  summary_bullets: string[];
  preferred_timezone: string;
};

export default function ProfilePage() {
  const router = useRouter();
  const [email, setEmail] = useState<string | null>(null);
  const [profile, setProfile] = useState<Profile>({
    full_name: DEFAULT_PROFILE.full_name,
    email: "",
    headline: DEFAULT_PROFILE.headline,
    summary_bullets: [...DEFAULT_PROFILE.summary_bullets],
    preferred_timezone: DEFAULT_PROFILE.preferred_timezone,
  });
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      if (!process.env.NEXT_PUBLIC_SUPABASE_URL) {
        setError("Configure Supabase in apps/web/.env.local to load your profile.");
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
        .from("profiles")
        .select("*")
        .eq("id", user.id)
        .maybeSingle();
      if (data) {
        setProfile({
          full_name: data.full_name ?? "",
          email: data.email ?? user.email ?? "",
          headline: data.headline ?? "",
          summary_bullets: data.summary_bullets ?? [],
          preferred_timezone: data.preferred_timezone ?? "Asia/Kolkata",
        });
      }
    }
    void load();
  }, [router]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setStatus(null);
    setError(null);
    const supabase = createClient();
    const {
      data: { user },
    } = await supabase.auth.getUser();
    if (!user) return;

    const { error: updateError } = await supabase.from("profiles").upsert({
      id: user.id,
      ...profile,
    });
    if (updateError) {
      setError(updateError.message);
      return;
    }
    setStatus("Profile saved.");
  }

  async function signOut() {
    const supabase = createClient();
    await supabase.auth.signOut();
    router.push("/");
    router.refresh();
  }

  return (
    <AppShell email={email}>
      <div className="mx-auto max-w-3xl space-y-6">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h1 className="font-display text-3xl text-brand-strong">Profile</h1>
            <p className="mt-1 text-sm text-muted">
              Skills and summary hints for matching. Uploaded resumes remain the
              source of truth for employment history.
            </p>
          </div>
          <Button variant="secondary" onClick={signOut}>
            Sign out
          </Button>
        </div>
        <form onSubmit={onSubmit} className="space-y-4 rounded-2xl border border-border bg-card p-6 shadow-sm">
          <label className="block space-y-1 text-sm">
            <span>Full name</span>
            <Input
              value={profile.full_name}
              onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
            />
          </label>
          <label className="block space-y-1 text-sm">
            <span>Email</span>
            <Input value={profile.email} readOnly />
          </label>
          <label className="block space-y-1 text-sm">
            <span>Headline</span>
            <Input
              value={profile.headline}
              onChange={(e) => setProfile({ ...profile, headline: e.target.value })}
            />
          </label>
          <label className="block space-y-1 text-sm">
            <span>Timezone</span>
            <Input
              value={profile.preferred_timezone}
              onChange={(e) =>
                setProfile({ ...profile, preferred_timezone: e.target.value })
              }
            />
          </label>
          <label className="block space-y-1 text-sm">
            <span>Summary bullets (one per line)</span>
            <Textarea
              rows={10}
              value={profile.summary_bullets.join("\n")}
              onChange={(e) =>
                setProfile({
                  ...profile,
                  summary_bullets: e.target.value
                    .split("\n")
                    .map((s) => s.trim())
                    .filter(Boolean),
                })
              }
            />
          </label>
          {error ? <p className="text-sm text-danger">{error}</p> : null}
          {status ? <p className="text-sm text-success">{status}</p> : null}
          <Button type="submit">Save profile</Button>
        </form>
      </div>
    </AppShell>
  );
}

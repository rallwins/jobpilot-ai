"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { createClient } from "@/lib/supabase/client";
import { DEFAULT_PREFERENCES } from "@/lib/defaults";

type Preferences = {
  target_roles: {
    primary: string[];
    secondary: string[];
    third: string[];
  };
  locations: {
    preferred: string[];
    exclude_relocation_by_default: boolean;
    exclude_hybrid_outside_preferred_unless_approved: boolean;
  };
  match_weights: Record<string, number>;
  min_match_score: number;
  freshness_hours: number;
  email_digest_enabled: boolean;
  digest_email: string;
  exclude_relocation: boolean;
};

export default function PreferencesPage() {
  const router = useRouter();
  const [email, setEmail] = useState<string | null>(null);
  const [prefs, setPrefs] = useState<Preferences>({
    target_roles: DEFAULT_PREFERENCES.target_roles,
    locations: DEFAULT_PREFERENCES.locations,
    match_weights: DEFAULT_PREFERENCES.match_weights,
    min_match_score: DEFAULT_PREFERENCES.min_match_score,
    freshness_hours: DEFAULT_PREFERENCES.freshness_hours,
    email_digest_enabled: DEFAULT_PREFERENCES.email_digest_enabled,
    digest_email: "",
    exclude_relocation: DEFAULT_PREFERENCES.exclude_relocation,
  });
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      if (!process.env.NEXT_PUBLIC_SUPABASE_URL) {
        setError("Configure Supabase in apps/web/.env.local to load preferences.");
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
        .from("user_preferences")
        .select("*")
        .eq("user_id", user.id)
        .maybeSingle();
      if (data) {
        setPrefs({
          target_roles: data.target_roles ?? DEFAULT_PREFERENCES.target_roles,
          locations: data.locations ?? DEFAULT_PREFERENCES.locations,
          match_weights: data.match_weights ?? DEFAULT_PREFERENCES.match_weights,
          min_match_score: Number(data.min_match_score ?? 70),
          freshness_hours: data.freshness_hours ?? 48,
          email_digest_enabled: data.email_digest_enabled ?? true,
          digest_email: data.digest_email ?? user.email ?? "",
          exclude_relocation: data.exclude_relocation ?? true,
        });
      }
    }
    void load();
  }, [router]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setStatus(null);
    setError(null);

    const weightSum = Object.values(prefs.match_weights).reduce(
      (a, b) => a + Number(b),
      0,
    );
    if (weightSum !== 100) {
      setError(`Match weights must sum to 100 (currently ${weightSum}).`);
      return;
    }

    const supabase = createClient();
    const {
      data: { user },
    } = await supabase.auth.getUser();
    if (!user) return;

    const { error: upsertError } = await supabase.from("user_preferences").upsert({
      user_id: user.id,
      target_roles: prefs.target_roles,
      locations: prefs.locations,
      match_weights: prefs.match_weights,
      min_match_score: prefs.min_match_score,
      freshness_hours: prefs.freshness_hours,
      email_digest_enabled: prefs.email_digest_enabled,
      digest_email: prefs.digest_email,
      exclude_relocation: prefs.exclude_relocation,
    });

    if (upsertError) {
      setError(upsertError.message);
      return;
    }
    setStatus("Preferences saved.");
  }

  return (
    <AppShell email={email}>
      <div className="mx-auto max-w-3xl space-y-6">
        <div>
          <h1 className="font-display text-3xl text-brand-strong">Search preferences</h1>
          <p className="mt-1 text-sm text-muted">
            Default freshness window is 48 hours. Primary recommendations use Fresh and Recent jobs only.
          </p>
        </div>
        <form onSubmit={onSubmit} className="space-y-5 rounded-2xl border border-border bg-card p-6 shadow-sm">
          <label className="block space-y-1 text-sm">
            <span>Primary roles (one per line)</span>
            <Textarea
              rows={4}
              value={prefs.target_roles.primary.join("\n")}
              onChange={(e) =>
                setPrefs({
                  ...prefs,
                  target_roles: {
                    ...prefs.target_roles,
                    primary: e.target.value.split("\n").map((s) => s.trim()).filter(Boolean),
                  },
                })
              }
            />
          </label>
          <label className="block space-y-1 text-sm">
            <span>Preferred locations (one per line)</span>
            <Textarea
              rows={3}
              value={prefs.locations.preferred.join("\n")}
              onChange={(e) =>
                setPrefs({
                  ...prefs,
                  locations: {
                    ...prefs.locations,
                    preferred: e.target.value.split("\n").map((s) => s.trim()).filter(Boolean),
                  },
                })
              }
            />
          </label>
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block space-y-1 text-sm">
              <span>Freshness hours</span>
              <Input
                type="number"
                min={1}
                value={prefs.freshness_hours}
                onChange={(e) =>
                  setPrefs({ ...prefs, freshness_hours: Number(e.target.value) })
                }
              />
            </label>
            <label className="block space-y-1 text-sm">
              <span>Minimum match score</span>
              <Input
                type="number"
                min={0}
                max={100}
                value={prefs.min_match_score}
                onChange={(e) =>
                  setPrefs({ ...prefs, min_match_score: Number(e.target.value) })
                }
              />
            </label>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            {Object.entries(prefs.match_weights).map(([key, value]) => (
              <label key={key} className="block space-y-1 text-sm">
                <span>{key.replaceAll("_", " ")} (%)</span>
                <Input
                  type="number"
                  min={0}
                  max={100}
                  value={value}
                  onChange={(e) =>
                    setPrefs({
                      ...prefs,
                      match_weights: {
                        ...prefs.match_weights,
                        [key]: Number(e.target.value),
                      },
                    })
                  }
                />
              </label>
            ))}
          </div>
          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={prefs.exclude_relocation}
              onChange={(e) =>
                setPrefs({ ...prefs, exclude_relocation: e.target.checked })
              }
            />
            Exclude relocation roles by default
          </label>
          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={prefs.email_digest_enabled}
              onChange={(e) =>
                setPrefs({ ...prefs, email_digest_enabled: e.target.checked })
              }
            />
            Enable email digests (08:15 / 16:15 IST)
          </label>
          <label className="block space-y-1 text-sm">
            <span>Digest email</span>
            <Input
              type="email"
              value={prefs.digest_email}
              onChange={(e) => setPrefs({ ...prefs, digest_email: e.target.value })}
            />
          </label>
          {error ? <p className="text-sm text-danger">{error}</p> : null}
          {status ? <p className="text-sm text-success">{status}</p> : null}
          <Button type="submit">Save preferences</Button>
        </form>
      </div>
    </AppShell>
  );
}

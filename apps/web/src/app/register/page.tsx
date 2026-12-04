"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { createClient } from "@/lib/supabase/client";
import { DEFAULT_PREFERENCES, DEFAULT_PROFILE } from "@/lib/defaults";

export default function RegisterPage() {
  const router = useRouter();
  const [fullName, setFullName] = useState(DEFAULT_PROFILE.full_name);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setMessage(null);

    if (!process.env.NEXT_PUBLIC_SUPABASE_URL) {
      setError("Supabase is not configured. Copy apps/web/.env.local.example to .env.local.");
      setLoading(false);
      return;
    }

    const supabase = createClient();
    const { data, error: signUpError } = await supabase.auth.signUp({
      email,
      password,
      options: {
        data: { full_name: fullName },
      },
    });

    if (signUpError) {
      setLoading(false);
      setError(signUpError.message);
      return;
    }

    const userId = data.user?.id;
    if (userId) {
      await supabase.from("profiles").upsert({
        id: userId,
        email,
        full_name: fullName,
        headline: DEFAULT_PROFILE.headline,
        summary_bullets: DEFAULT_PROFILE.summary_bullets,
        preferred_timezone: DEFAULT_PROFILE.preferred_timezone,
      });

      await supabase.from("user_preferences").upsert({
        user_id: userId,
        target_roles: DEFAULT_PREFERENCES.target_roles,
        locations: DEFAULT_PREFERENCES.locations,
        work_arrangements: DEFAULT_PREFERENCES.work_arrangements,
        match_weights: DEFAULT_PREFERENCES.match_weights,
        min_match_score: DEFAULT_PREFERENCES.min_match_score,
        freshness_hours: DEFAULT_PREFERENCES.freshness_hours,
        email_digest_enabled: DEFAULT_PREFERENCES.email_digest_enabled,
        digest_email: email,
        exclude_relocation: DEFAULT_PREFERENCES.exclude_relocation,
        source_toggles: DEFAULT_PREFERENCES.source_toggles,
      });
    }

    setLoading(false);
    if (data.session) {
      router.push("/dashboard");
      router.refresh();
      return;
    }

    setMessage("Check your email to confirm your account, then sign in.");
  }

  return (
    <div className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-4">
      <h1 className="font-display text-3xl text-brand-strong">Create account</h1>
      <p className="mt-2 text-sm text-muted">
        Seeds your AI architect profile and search preferences. Resume uploads remain authoritative.
      </p>
      <form onSubmit={onSubmit} className="mt-8 space-y-4 rounded-2xl border border-border bg-card p-6 shadow-sm">
        <label className="block space-y-1 text-sm">
          <span>Full name</span>
          <Input required value={fullName} onChange={(e) => setFullName(e.target.value)} />
        </label>
        <label className="block space-y-1 text-sm">
          <span>Email</span>
          <Input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            autoComplete="email"
          />
        </label>
        <label className="block space-y-1 text-sm">
          <span>Password</span>
          <Input
            type="password"
            required
            minLength={8}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="new-password"
          />
        </label>
        {error ? <p className="text-sm text-danger">{error}</p> : null}
        {message ? <p className="text-sm text-success">{message}</p> : null}
        <Button type="submit" className="w-full" disabled={loading}>
          {loading ? "Creating…" : "Register"}
        </Button>
      </form>
      <p className="mt-4 text-sm text-muted">
        Already registered?{" "}
        <Link href="/login" className="text-brand underline">
          Sign in
        </Link>
      </p>
    </div>
  );
}

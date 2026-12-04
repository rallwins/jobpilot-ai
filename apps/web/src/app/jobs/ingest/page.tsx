"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { createClient } from "@/lib/supabase/client";

export default function ManualIngestPage() {
  const router = useRouter();
  const [email, setEmail] = useState<string | null>(null);
  const [url, setUrl] = useState("");
  const [title, setTitle] = useState("");
  const [company, setCompany] = useState("");
  const [location, setLocation] = useState("Remote – India");
  const [description, setDescription] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    async function load() {
      if (!process.env.NEXT_PUBLIC_SUPABASE_URL) return;
      const supabase = createClient();
      const {
        data: { user },
      } = await supabase.auth.getUser();
      if (!user) {
        router.push("/login");
        return;
      }
      setEmail(user.email ?? null);
    }
    void load();
  }, [router]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setMessage(null);

    const api = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    const supabase = createClient();
    const {
      data: { session },
    } = await supabase.auth.getSession();

    if (!session?.access_token) {
      setError("Sign in required.");
      setLoading(false);
      return;
    }

    const res = await fetch(`${api}/jobs/manual`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${session.access_token}`,
      },
      body: JSON.stringify({
        url,
        title: title || null,
        company_name: company || null,
        location_raw: location || null,
        description: description || null,
        posted_at_verified: false,
      }),
    });

    const data = await res.json().catch(() => ({}));
    setLoading(false);
    if (!res.ok) {
      setError(typeof data.detail === "string" ? data.detail : "Ingest failed");
      return;
    }
    setMessage(data.message || "Ingested");
  }

  return (
    <AppShell email={email}>
      <div className="mx-auto max-w-2xl space-y-6">
        <h1 className="font-display text-3xl text-brand-strong">Manual job ingest</h1>
        <p className="text-sm text-muted">
          Paste a job URL and optional JD. Dates stay unverified unless you explicitly provide a
          verified posting date. Never auto-applies.
        </p>
        <form onSubmit={onSubmit} className="space-y-4 rounded-2xl border border-border bg-card p-6">
          <label className="block space-y-1 text-sm">
            <span>Job URL</span>
            <Input required value={url} onChange={(e) => setUrl(e.target.value)} />
          </label>
          <label className="block space-y-1 text-sm">
            <span>Title</span>
            <Input value={title} onChange={(e) => setTitle(e.target.value)} />
          </label>
          <label className="block space-y-1 text-sm">
            <span>Company</span>
            <Input value={company} onChange={(e) => setCompany(e.target.value)} />
          </label>
          <label className="block space-y-1 text-sm">
            <span>Location</span>
            <Input value={location} onChange={(e) => setLocation(e.target.value)} />
          </label>
          <label className="block space-y-1 text-sm">
            <span>Description</span>
            <Textarea rows={8} value={description} onChange={(e) => setDescription(e.target.value)} />
          </label>
          {error ? <p className="text-sm text-danger">{error}</p> : null}
          {message ? <p className="text-sm text-success">{message}</p> : null}
          <Button type="submit" disabled={loading}>
            {loading ? "Ingesting…" : "Ingest job"}
          </Button>
        </form>
      </div>
    </AppShell>
  );
}

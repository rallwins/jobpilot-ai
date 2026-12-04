"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { createClient } from "@/lib/supabase/client";

export function AssistPanel({
  jobId,
  jobTitle,
  companyName,
  description,
  locationRaw,
  workArrangement,
  freshnessClass,
}: {
  jobId: string;
  jobTitle: string;
  companyName: string;
  description: string | null;
  locationRaw: string | null;
  workArrangement: string | null;
  freshnessClass: string;
}) {
  const [output, setOutput] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState<string | null>(null);

  async function call(path: string, persist = false) {
    setLoading(path);
    setError(null);
    setOutput(null);
    const api = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    const supabase = createClient();
    const {
      data: { session },
    } = await supabase.auth.getSession();
    if (!session?.access_token) {
      setError("Sign in required.");
      setLoading(null);
      return;
    }

    const { data: profile } = await supabase
      .from("profiles")
      .select("summary_bullets")
      .eq("id", session.user.id)
      .maybeSingle();

    const res = await fetch(`${api}${path}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${session.access_token}`,
      },
      body: JSON.stringify({
        job_id: jobId,
        job_title: jobTitle,
        company_name: companyName,
        job_description: description,
        location_raw: locationRaw,
        work_arrangement: workArrangement,
        freshness_class: freshnessClass,
        profile_bullets: profile?.summary_bullets ?? [],
        persist,
      }),
    });
    const data = await res.json().catch(() => ({}));
    setLoading(null);
    if (!res.ok) {
      setError(typeof data.detail === "string" ? data.detail : "Request failed");
      return;
    }
    setOutput(
      data.cover_letter ||
        data.suggestions ||
        data.explanation ||
        JSON.stringify(data, null, 2),
    );
  }

  return (
    <div className="space-y-3 rounded-2xl border border-border bg-card p-6 shadow-sm">
      <h2 className="font-display text-2xl text-brand-strong">Application package</h2>
      <p className="text-sm text-muted">
        Generate suggestions only. JobPilot never submits applications for you.
      </p>
      <div className="flex flex-wrap gap-2">
        <Button
          variant="secondary"
          disabled={!!loading}
          onClick={() => call("/assist/cover-letter")}
        >
          {loading === "/assist/cover-letter" ? "Generating…" : "Cover letter"}
        </Button>
        <Button
          variant="secondary"
          disabled={!!loading}
          onClick={() => call("/assist/resume-suggestions")}
        >
          {loading === "/assist/resume-suggestions" ? "Generating…" : "Resume suggestions"}
        </Button>
        <Button
          disabled={!!loading}
          onClick={() => call("/assist/score-and-store", true)}
        >
          {loading === "/assist/score-and-store" ? "Scoring…" : "Score & save match"}
        </Button>
      </div>
      {error ? <p className="text-sm text-danger">{error}</p> : null}
      {output ? (
        <pre className="whitespace-pre-wrap rounded-lg bg-brand-soft/40 p-4 text-sm">{output}</pre>
      ) : null}
    </div>
  );
}

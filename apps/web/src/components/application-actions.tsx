"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { createClient } from "@/lib/supabase/client";
import {
  APPLICATION_STATUSES,
  type ApplicationRow,
  type ApplicationStatus,
} from "@/lib/types";

export function ApplicationActions({
  jobId,
  application,
}: {
  jobId: string;
  application: ApplicationRow | null;
}) {
  const router = useRouter();
  const [status, setStatus] = useState<ApplicationStatus>(
    application?.status ?? "Interested",
  );
  const [notes, setNotes] = useState(application?.notes ?? "");
  const [recruiterName, setRecruiterName] = useState(
    application?.recruiter_name ?? "",
  );
  const [recruiterEmail, setRecruiterEmail] = useState(
    application?.recruiter_email ?? "",
  );
  const [confirmApplied, setConfirmApplied] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function save(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setMessage(null);

    if (status === "Applied" && !confirmApplied && !application?.user_confirmed_applied) {
      setError("Confirm that you personally submitted this application before marking Applied.");
      setLoading(false);
      return;
    }

    const supabase = createClient();
    const {
      data: { user },
    } = await supabase.auth.getUser();
    if (!user) {
      setError("Not signed in");
      setLoading(false);
      return;
    }

    const payload = {
      user_id: user.id,
      job_id: jobId,
      status,
      notes,
      recruiter_name: recruiterName || null,
      recruiter_email: recruiterEmail || null,
      user_confirmed_applied:
        status === "Applied"
          ? true
          : application?.user_confirmed_applied ?? false,
      applied_at:
        status === "Applied"
          ? application?.applied_at ?? new Date().toISOString()
          : application?.applied_at ?? null,
    };

    const { error: upsertError } = await supabase
      .from("applications")
      .upsert(payload, { onConflict: "user_id,job_id" });

    setLoading(false);
    if (upsertError) {
      setError(upsertError.message);
      return;
    }
    setMessage("Application record saved. JobPilot never submits applications for you.");
    router.refresh();
  }

  return (
    <form
      onSubmit={save}
      className="space-y-4 rounded-2xl border border-border bg-card p-6 shadow-sm"
    >
      <h2 className="font-display text-2xl text-brand-strong">Application tracker</h2>
      <p className="text-sm text-muted">
        Status changes are audited. Marking <strong>Applied</strong> requires explicit confirmation.
      </p>
      <label className="block space-y-1 text-sm">
        <span>Status</span>
        <select
          className="w-full rounded-lg border border-border px-3 py-2"
          value={status}
          onChange={(e) => setStatus(e.target.value as ApplicationStatus)}
        >
          {APPLICATION_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </label>
      {status === "Applied" ? (
        <label className="flex items-start gap-2 text-sm">
          <input
            type="checkbox"
            className="mt-1"
            checked={confirmApplied || Boolean(application?.user_confirmed_applied)}
            onChange={(e) => setConfirmApplied(e.target.checked)}
          />
          <span>
            I confirm that <em>I</em> submitted this application on the employer site.
            JobPilot did not and will not auto-submit.
          </span>
        </label>
      ) : null}
      <div className="grid gap-3 sm:grid-cols-2">
        <label className="block space-y-1 text-sm">
          <span>Recruiter name</span>
          <Input value={recruiterName} onChange={(e) => setRecruiterName(e.target.value)} />
        </label>
        <label className="block space-y-1 text-sm">
          <span>Recruiter email</span>
          <Input
            type="email"
            value={recruiterEmail}
            onChange={(e) => setRecruiterEmail(e.target.value)}
          />
        </label>
      </div>
      <label className="block space-y-1 text-sm">
        <span>Notes</span>
        <Textarea rows={4} value={notes} onChange={(e) => setNotes(e.target.value)} />
      </label>
      {error ? <p className="text-sm text-danger">{error}</p> : null}
      {message ? <p className="text-sm text-success">{message}</p> : null}
      <Button type="submit" disabled={loading}>
        {loading ? "Saving…" : "Save application"}
      </Button>
    </form>
  );
}

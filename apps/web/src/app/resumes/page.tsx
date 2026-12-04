"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { createClient } from "@/lib/supabase/client";

type ResumeRow = {
  id: string;
  title: string;
  is_primary: boolean;
  mime_type: string | null;
  storage_path: string | null;
  created_at: string;
};

export default function ResumesPage() {
  const router = useRouter();
  const [email, setEmail] = useState<string | null>(null);
  const [resumes, setResumes] = useState<ResumeRow[]>([]);
  const [title, setTitle] = useState("Primary resume");
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  async function refresh(userId: string) {
    const supabase = createClient();
    const { data } = await supabase
      .from("resumes")
      .select("id,title,is_primary,mime_type,storage_path,created_at")
      .eq("user_id", userId)
      .order("created_at", { ascending: false });
    setResumes((data as ResumeRow[]) ?? []);
  }

  useEffect(() => {
    async function load() {
      if (!process.env.NEXT_PUBLIC_SUPABASE_URL) {
        setError("Configure Supabase to manage resumes.");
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
      await refresh(user.id);
    }
    void load();
  }, [router]);

  async function onUpload(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setMessage(null);
    if (!file) {
      setError("Choose a resume file.");
      return;
    }
    const supabase = createClient();
    const {
      data: { user },
    } = await supabase.auth.getUser();
    if (!user) return;

    const path = `${user.id}/${Date.now()}-${file.name}`;
    const { error: uploadError } = await supabase.storage
      .from("resumes")
      .upload(path, file, { upsert: false });
    if (uploadError) {
      setError(uploadError.message);
      return;
    }

    const { error: insertError } = await supabase.from("resumes").insert({
      user_id: user.id,
      title,
      storage_path: path,
      mime_type: file.type || null,
      is_primary: resumes.length === 0,
      parsed_content: {
        notes: "File uploaded. Parse text via API; do not fabricate experience.",
      },
    });
    if (insertError) {
      setError(insertError.message);
      return;
    }
    setMessage("Resume uploaded to private storage.");
    setFile(null);
    await refresh(user.id);
  }

  return (
    <AppShell email={email}>
      <div className="mx-auto max-w-3xl space-y-6">
        <div>
          <h1 className="font-display text-3xl text-brand-strong">Resume management</h1>
          <p className="mt-1 text-sm text-muted">
            Uploaded resumes are authoritative for employment history. JobPilot never invents experience.
          </p>
        </div>
        <form onSubmit={onUpload} className="space-y-4 rounded-2xl border border-border bg-card p-6">
          <label className="block space-y-1 text-sm">
            <span>Title</span>
            <Input value={title} onChange={(e) => setTitle(e.target.value)} />
          </label>
          <label className="block space-y-1 text-sm">
            <span>File (PDF / DOCX / TXT)</span>
            <Input
              type="file"
              accept=".pdf,.doc,.docx,.txt,application/pdf"
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            />
          </label>
          {error ? <p className="text-sm text-danger">{error}</p> : null}
          {message ? <p className="text-sm text-success">{message}</p> : null}
          <Button type="submit">Upload resume</Button>
        </form>
        <div className="space-y-3">
          {resumes.map((r) => (
            <div key={r.id} className="rounded-xl border border-border bg-white px-4 py-3 text-sm">
              <div className="font-medium">
                {r.title} {r.is_primary ? "(primary)" : ""}
              </div>
              <div className="text-muted">
                {r.mime_type || "file"} · {new Date(r.created_at).toLocaleString("en-IN", { timeZone: "Asia/Kolkata" })}
              </div>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  );
}

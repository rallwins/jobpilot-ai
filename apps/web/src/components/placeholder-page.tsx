import { AppShell } from "@/components/app-shell";

export function PlaceholderPage({
  title,
  description,
  email,
}: {
  title: string;
  description: string;
  email?: string | null;
}) {
  return (
    <AppShell email={email}>
      <div className="rounded-2xl border border-border bg-card p-8 shadow-sm">
        <h1 className="font-display text-3xl text-brand-strong">{title}</h1>
        <p className="mt-2 max-w-2xl text-muted">{description}</p>
      </div>
    </AppShell>
  );
}

import { redirect } from "next/navigation";
import { PlaceholderPage } from "@/components/placeholder-page";
import { createClient } from "@/lib/supabase/server";

export default async function NotificationsPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");
  return (
    <PlaceholderPage
      email={user.email}
      title="Notification settings"
      description="Resend digests and dedupe controls are implemented in Phase 6."
    />
  );
}

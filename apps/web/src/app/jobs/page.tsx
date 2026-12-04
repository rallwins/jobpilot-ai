import { redirect } from "next/navigation";
import { PlaceholderPage } from "@/components/placeholder-page";
import { createClient } from "@/lib/supabase/server";

export default async function JobsPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");
  return (
    <PlaceholderPage
      email={user.email}
      title="Discover jobs"
      description="Job discovery, filters, and match cards land in Phase 5. Ingestion APIs start in Phase 2."
    />
  );
}

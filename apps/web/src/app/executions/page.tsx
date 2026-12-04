import { redirect } from "next/navigation";
import { PlaceholderPage } from "@/components/placeholder-page";
import { createClient } from "@/lib/supabase/server";

export default async function ExecutionsPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");
  return (
    <PlaceholderPage
      email={user.email}
      title="Execution history"
      description="Search run metrics and failure monitoring arrive with the scheduler in Phase 6."
    />
  );
}

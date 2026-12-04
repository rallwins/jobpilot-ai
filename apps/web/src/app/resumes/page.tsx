import { redirect } from "next/navigation";
import { PlaceholderPage } from "@/components/placeholder-page";
import { createClient } from "@/lib/supabase/server";

export default async function ResumesPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");
  return (
    <PlaceholderPage
      email={user.email}
      title="Resume management"
      description="Upload and maintain multiple resume versions. Parsing and signed downloads arrive in Phase 4."
    />
  );
}

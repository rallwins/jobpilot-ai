import { redirect } from "next/navigation";
import { PlaceholderPage } from "@/components/placeholder-page";
import { createClient } from "@/lib/supabase/server";

export default async function ApplicationsPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");
  return (
    <PlaceholderPage
      email={user.email}
      title="Application tracker"
      description="Track status from Discovered to Offer. Applied always requires your confirmation — never auto-submitted."
    />
  );
}

import { requireAuth } from "@/lib/auth";
import { BottomNav } from "@/components/nav";

export default async function AppLayout({ children }: { children: React.ReactNode }) {
  await requireAuth();
  return (
    <>
      <main>{children}</main>
      <BottomNav />
    </>
  );
}

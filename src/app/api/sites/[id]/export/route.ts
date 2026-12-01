import { isAuthenticated } from "@/lib/auth";
import { get } from "@/lib/db";
import { exportHtml } from "@/lib/agents/developer";

export async function GET(_: Request, { params }: { params: Promise<{ id: string }> }) {
  if (!(await isAuthenticated())) return new Response("Non autorisé", { status: 401 });
  const { id } = await params;
  const s = await get<{ status: string; token: string }>("SELECT status, token FROM sites WHERE id=?", Number(id));
  if (!s || !["approved", "published"].includes(s.status)) return new Response("Site non validé", { status: 409 });
  return new Response(await exportHtml(Number(id)), {
    headers: { "Content-Type": "text/html; charset=utf-8", "Content-Disposition": `attachment; filename="index.html"` },
  });
}

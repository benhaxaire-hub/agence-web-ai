import { get, log, run } from "@/lib/db";

// Point d'envoi des formulaires des sites générés (démo et sites publiés).
// Anti-spam : champ piège + limite par site (20 messages / heure). Données minimales (RGPD).
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type" };

export function OPTIONS() {
  return new Response(null, { status: 204, headers: CORS });
}

const clip = (v: unknown, n: number) => (typeof v === "string" ? v.trim().slice(0, n) : "");

export async function POST(req: Request, { params }: { params: Promise<{ token: string }> }) {
  const { token } = await params;
  const site = await get<{ id: number; prospect_id: number }>("SELECT id, prospect_id FROM sites WHERE token=?", token);
  if (!site) return Response.json({ ok: false }, { status: 404, headers: CORS });
  const body = await req.json().catch(() => null);
  if (!body || typeof body !== "object") return Response.json({ ok: false }, { status: 400, headers: CORS });
  const b = body as Record<string, unknown>;
  if (clip(b.company_url, 10)) return Response.json({ ok: true }, { headers: CORS }); // robot
  const name = clip(b.name, 120), email = clip(b.email, 200), phone = clip(b.phone, 40), message = clip(b.message, 3000);
  if (!name || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || !message) return Response.json({ ok: false }, { status: 422, headers: CORS });
  const recent = (await get<{ n: number }>("SELECT COUNT(*) n FROM contact_messages WHERE site_id=? AND created_at > datetime('now','-1 hour')", site.id))!.n;
  if (recent >= 20) return Response.json({ ok: false }, { status: 429, headers: CORS });
  await run("INSERT INTO contact_messages (site_id, name, email, phone, message) VALUES (?,?,?,?,?)", site.id, name, email, phone, message);
  await log("site", site.id, "Demande reçue via le formulaire");
  return Response.json({ ok: true }, { headers: CORS });
}

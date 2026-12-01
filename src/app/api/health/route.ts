import { get } from "@/lib/db";

// Sonde de santé pour l'hébergeur (Railway) : vérifie que la base répond. Aucune donnée exposée.
export async function GET() {
  try {
    await get("SELECT 1");
    return Response.json({ ok: true });
  } catch {
    return Response.json({ ok: false }, { status: 503 });
  }
}

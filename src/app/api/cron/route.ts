import crypto from "node:crypto";
import { runQueue } from "@/lib/orchestrator";
import { secretFor } from "@/lib/env";
import { runQa } from "@/lib/agents/qa";

/**
 * Déclencheur externe (planificateur, `npm run worker`, cron système) :
 *   POST /api/cron                 -> exécute la file de tâches
 *   POST /api/cron?qa=<siteId>     -> enregistre un rapport de test navigateur (body JSON)
 * Protégé par l'en-tête Authorization: Bearer <CRON_SECRET>.
 */
function authorized(req: Request) {
  const secret = secretFor("CRON_SECRET");
  const got = req.headers.get("authorization")?.replace(/^Bearer /, "") ?? "";
  if (!secret || secret.length < 16 || got.length !== secret.length) return false;
  return crypto.timingSafeEqual(Buffer.from(got), Buffer.from(secret));
}

export async function POST(req: Request) {
  if (!authorized(req)) return new Response("Non autorisé", { status: 401 });
  const qa = new URL(req.url).searchParams.get("qa");
  if (qa) {
    const report = await req.json();
    return Response.json(await runQa(Number(qa), report));
  }
  return Response.json({ ran: await runQueue() });
}

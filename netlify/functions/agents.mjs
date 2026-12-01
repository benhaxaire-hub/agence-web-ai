// Fonction planifiée Netlify (gratuite) : exécute la file des agents toutes les 15 minutes.
// Aucun réglage : le secret est dérivé du jeton de base, comme dans src/lib/env.ts.
import crypto from "node:crypto";

export default async () => {
  const seed = process.env.DATABASE_AUTH_TOKEN;
  const secret = process.env.CRON_SECRET || (seed && crypto.createHmac("sha256", seed).update("agence-web-ai:CRON_SECRET").digest("base64url"));
  const base = (process.env.APP_URL || process.env.URL || "").replace(/\/$/, "");
  if (!secret || !base) return new Response("non configuré", { status: 200 });
  const r = await fetch(`${base}/api/cron`, { method: "POST", headers: { Authorization: `Bearer ${secret}` } });
  return new Response(`file exécutée : ${r.status}`);
};

export const config = { schedule: "*/15 * * * *" };

import "server-only";
import crypto from "node:crypto";

/**
 * Configuration minimale pour l'utilisateur : si SESSION_SECRET / CRON_SECRET ne sont pas fournis,
 * ils sont dérivés (HMAC) du jeton de la base — secret, propre à l'installation, jamais exposé.
 */
export function secretFor(name: "SESSION_SECRET" | "CRON_SECRET"): string | undefined {
  const explicit = process.env[name];
  if (explicit) return explicit;
  const seed = process.env.DATABASE_AUTH_TOKEN;
  if (!seed || seed.length < 32) return undefined;
  return crypto.createHmac("sha256", seed).update(`agence-web-ai:${name}`).digest("base64url");
}

/** URL publique : APP_URL, sinon celle fournie par Netlify (URL) ou Render (RENDER_EXTERNAL_URL). */
export function appUrl(): string {
  return (process.env.APP_URL || process.env.URL || process.env.RENDER_EXTERNAL_URL || "http://localhost:3000").replace(/\/$/, "");
}

/** Hébergement serverless (Netlify/AWS Lambda) : requêtes coupées vers 10 s → on travaille par tranches. */
export const SERVERLESS = !!(process.env.NETLIFY || process.env.AWS_LAMBDA_FUNCTION_NAME);
export const timeBudgetMs = () => Number(process.env.TIME_BUDGET_MS) || (SERVERLESS ? 7000 : 0);
/** Délai réseau maximal adapté à l'hébergement. */
export const netTimeout = (ms: number) => (SERVERLESS ? Math.min(ms, 6000) : ms);

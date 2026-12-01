import "server-only";
import crypto from "node:crypto";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { secretFor } from "./env";

/**
 * Authentification mono-utilisateur (le gérant de l'agence).
 * Mot de passe en variable d'environnement (ADMIN_PASSWORD ou ADMIN_PASSWORD_HASH scrypt),
 * session = cookie httpOnly signé HMAC-SHA256, expiration 30 jours.
 * Choix volontaire : pas de fournisseur d'auth externe tant qu'il n'y a qu'un seul utilisateur.
 */
const COOKIE = "awa_session";
const MAX_AGE = 60 * 60 * 24 * 30;

function secret() {
  const s = secretFor("SESSION_SECRET");
  if (!s || s.length < 32) throw new Error("SESSION_SECRET (ou DATABASE_AUTH_TOKEN) manquant ou trop court.");
  return s;
}

function sign(payload: string) {
  return crypto.createHmac("sha256", secret()).update(payload).digest("base64url");
}

export function hashPassword(pw: string) {
  const salt = crypto.randomBytes(16).toString("hex");
  return `scrypt:${salt}:${crypto.scryptSync(pw, salt, 64).toString("hex")}`;
}

export function checkPassword(pw: string): boolean {
  const hash = process.env.ADMIN_PASSWORD_HASH;
  if (hash) {
    const [, salt, hex] = hash.split(":");
    if (!salt || !hex) return false;
    const a = crypto.scryptSync(pw, salt, 64);
    const b = Buffer.from(hex, "hex");
    return a.length === b.length && crypto.timingSafeEqual(a, b);
  }
  const plain = process.env.ADMIN_PASSWORD;
  if (!plain) return false;
  const a = crypto.createHash("sha256").update(pw).digest();
  const b = crypto.createHash("sha256").update(plain).digest();
  return crypto.timingSafeEqual(a, b);
}

export async function createSession() {
  const exp = Math.floor(Date.now() / 1000) + MAX_AGE;
  const payload = `admin.${exp}`;
  (await cookies()).set(COOKIE, `${payload}.${sign(payload)}`, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
    maxAge: MAX_AGE,
  });
}

export async function destroySession() {
  (await cookies()).delete(COOKIE);
}

export async function isAuthenticated(): Promise<boolean> {
  const v = (await cookies()).get(COOKIE)?.value;
  if (!v) return false;
  const i = v.lastIndexOf(".");
  const payload = v.slice(0, i);
  const sig = v.slice(i + 1);
  const expected = sign(payload);
  if (sig.length !== expected.length || !crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) return false;
  const exp = Number(payload.split(".")[1]);
  return Number.isFinite(exp) && exp > Date.now() / 1000;
}

/** À appeler en tête de chaque page ET de chaque server action. */
export async function requireAuth() {
  if (!(await isAuthenticated())) redirect("/login");
}

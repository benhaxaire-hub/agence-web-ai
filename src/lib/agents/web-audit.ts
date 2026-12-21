import "server-only";
import { USER_AGENT } from "../http";
import { netTimeout } from "../env";
import { emailsInHtml } from "../sanitize";

/** Audit déterministe d'une page d'accueil (1 requête GET, respect de robots.txt). */
export interface WebAudit {
  url: string;
  score: number;
  checks: { label: string; ok: boolean; weight: number }[];
  loadMs?: number;
  error?: string;
  emails?: string[]; // adresses publiées sur la page d'accueil par l'entreprise
  at: string;
}

async function robotsAllows(u: URL): Promise<boolean> {
  try {
    const r = await fetch(`${u.origin}/robots.txt`, { headers: { "User-Agent": USER_AGENT }, signal: AbortSignal.timeout(netTimeout(3000)) });
    if (!r.ok) return true;
    const txt = await r.text();
    let applies = false;
    for (const raw of txt.split("\n")) {
      const line = raw.split("#")[0].trim();
      const [k, ...rest] = line.split(":");
      const v = rest.join(":").trim();
      if (/^user-agent$/i.test(k)) applies = v === "*" || /agencewebai/i.test(v);
      else if (applies && /^disallow$/i.test(k) && (v === "/" || (v && u.pathname.startsWith(v)))) return false;
    }
    return true;
  } catch {
    return true;
  }
}

export async function auditWebsite(raw: string): Promise<WebAudit> {
  const at = new Date().toISOString();
  let url: URL;
  try {
    url = new URL(/^https?:\/\//.test(raw) ? raw : `https://${raw}`);
  } catch {
    return { url: raw, score: 0, checks: [], error: "URL invalide", at };
  }
  if (!(await robotsAllows(url))) return { url: url.href, score: 0, checks: [], error: "Analyse refusée par robots.txt", at };

  const t0 = Date.now();
  let res: Response;
  try {
    res = await fetch(url, { headers: { "User-Agent": USER_AGENT }, redirect: "follow", signal: AbortSignal.timeout(netTimeout(10000)) });
  } catch (e) {
    return { url: url.href, score: 0, checks: [], error: `Site injoignable (${(e as Error).message})`, at };
  }
  const html = (await res.text()).slice(0, 2_000_000);
  const loadMs = Date.now() - t0;
  const final = new URL(res.url || url.href);
  const year = new Date().getFullYear();
  const years = [...html.matchAll(/(?:©|&copy;|copyright)[^<]{0,40}?(20\d\d)/gi)].map((m) => Number(m[1]));
  const lastYear = years.length ? Math.max(...years) : null;

  const checks = [
    { label: "Réponse HTTP 200", ok: res.ok, weight: 15 },
    { label: "HTTPS", ok: final.protocol === "https:", weight: 15 },
    { label: "Adapté au mobile (meta viewport)", ok: /<meta[^>]+name=["']viewport/i.test(html), weight: 20 },
    { label: "Balise <title> renseignée", ok: /<title>[^<]{5,}<\/title>/i.test(html), weight: 8 },
    { label: "Meta description", ok: /<meta[^>]+name=["']description["'][^>]+content=["'][^"']{30,}/i.test(html), weight: 8 },
    { label: "Titre H1", ok: /<h1[\s>]/i.test(html), weight: 5 },
    { label: "Bouton d'appel (lien tel:)", ok: /href=["']tel:/i.test(html), weight: 8 },
    { label: "Chargement < 3 s", ok: loadMs < 3000, weight: 8 },
    { label: "Pas de technologie obsolète (Flash, frames)", ok: !/<(frameset|embed[^>]+swf)|\.swf["']/i.test(html), weight: 5 },
    { label: "Contenu récent (© de moins de 3 ans)", ok: lastYear === null ? true : year - lastYear < 3, weight: 8 },
  ];
  const score = checks.reduce((s, c) => s + (c.ok ? c.weight : 0), 0);
  return { url: final.href, score, checks, loadMs, emails: emailsInHtml(html).slice(0, 5), at };
}

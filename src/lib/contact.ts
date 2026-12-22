// Règles pures (sans I/O) sur les coordonnées publiques des prospects. Utilisées par l'app et par scripts/outbox.mjs.

const MAILBOXES = /^(gmail|googlemail|hotmail|outlook|live|msn|yahoo|ymail|orange|wanadoo|free|sfr|neuf|cegetel|club-internet|numericable|bbox|laposte|aol|icloud|me|mac|gmx|protonmail|proton|aliceadsl|9online|voila)\./i;
const TLD = /\.(fr|com|net|org|eu|pro|info|biz|bzh|shop|site|online|solar|io|me)$/i;
/** Annuaires et réseaux : une fiche chez eux n'est pas le site de l'entreprise. */
const DIRECTORIES = /(^|\.)(qualit-enr\.org|qualibat\.com|ouvertures\.com|pagesjaunes\.fr|facebook\.com|instagram\.com|linkedin\.com|travaux\.com|houzz\.fr|google\.[a-z.]+)$/i;

/** Domaine propre à l'entreprise d'après son adresse e-mail (null pour gmail, orange…). */
export function ownDomain(email: string | null | undefined): string | null {
  const d = email?.split("@")[1]?.trim().toLowerCase();
  return d && TLD.test(d) && !MAILBOXES.test(d) ? d : null;
}

/** Site officiel exploitable, ou null (annuaire, adresse mal formée). */
export function ownWebsite(raw: string | null | undefined): string | null {
  if (!raw?.trim()) return null;
  try {
    const u = new URL(/^https?:\/\//i.test(raw.trim()) ? raw.trim() : `https://${raw.trim()}`);
    return TLD.test(u.hostname) && !DIRECTORIES.test(u.hostname) ? u.href : null;
  } catch {
    return null;
  }
}

export const GOOD_SITE_SCORE = 75;

/**
 * Peut-on écrire à ce prospect sans rien affirmer de faux ?
 * - "audit"  : site connu ou probable (domaine propre) pas encore consulté ;
 * - "ok"     : pas de site trouvé, ou site consulté et réellement améliorable ;
 * - "exclu"  : site correct, ou impossible à consulter (on ne peut rien en dire).
 */
export function outreachState(p: { email?: string | null; website?: string | null; web_audit?: string | null }): "ok" | "audit" | "exclu" {
  let a: { score?: number; error?: string; checks?: { label: string; ok: boolean }[] } | null = null;
  try { a = p.web_audit ? JSON.parse(p.web_audit) : null; } catch { /* audit illisible : à refaire */ }
  if (!p.website) return ownDomain(p.email) && !a ? "audit" : "ok";
  if (!a) return "audit";
  // Page de blocage ou d'erreur (403, 500…) : son contenu ne dit rien du vrai site.
  const blocked = a.checks?.some((c) => c.label === "Réponse HTTP 200" && !c.ok);
  return a.error || blocked || (a.score ?? 0) >= GOOD_SITE_SCORE ? "exclu" : "ok";
}

export interface RgeLine { siret: string | number; code_postal?: string | number; email?: string; telephone?: string; site_internet?: string }

/**
 * Meilleure fiche RGE pour un prospect : même établissement, sinon même SIREN en Normandie (14, 27, 76)
 * pour une petite entreprise. Les groupes (50 salariés et plus) ne sont pas démarchés.
 */
export function pickRge(p: { siren: string; siret?: string | null; staff_band?: string | null }, lines: RgeLine[]): RgeLine | null {
  if (/^\d+$/.test(p.staff_band ?? "") && Number(p.staff_band) >= 21) return null;
  const same = lines.filter((l) => l.email?.includes("@") && String(l.siret).startsWith(p.siren));
  const site = same.filter((l) => String(l.siret) === p.siret);
  const pool = site.length ? site : same.filter((l) => /^(14|27|76)/.test(String(l.code_postal ?? "")));
  // Une ligne par qualification : l'adresse la plus fréquente écarte les fautes de saisie isolées.
  const key = (l: RgeLine) => l.email!.trim().toLowerCase();
  const count = (l: RgeLine) => pool.filter((x) => key(x) === key(l)).length;
  return pool.reduce<RgeLine | null>((best, l) => (!best || count(l) > count(best) ? l : best), null);
}

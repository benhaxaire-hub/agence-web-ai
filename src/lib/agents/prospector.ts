import "server-only";
import { ownDomain } from "../contact";
import { get, log, parseJson, run } from "../db";
import { cachedFetch, sleep } from "../http";
import { dedupeKey, distanceKm, slugify, tradeByKey, tradeByNaf, type Trade } from "../domain";
import { getSettings } from "../settings";
import { auditWebsite, type WebAudit } from "./web-audit";
import { coord, isNonDiffusible } from "../sanitize";
import { msLeft } from "../env";

/**
 * AGENT PROSPECTEUR — 100 % déterministe (aucun appel IA).
 * Sources ouvertes et gratuites, sans clé :
 *  1. API Recherche d'entreprises (data.gouv / DINUM) : données SIRENE officielles (Licence Ouverte 2.0).
 *  2. OpenStreetMap via Overpass (ODbL) : téléphone / site / e-mail publiés par l'entreprise ou des contributeurs.
 * Aucune donnée n'est inventée : chaque champ garde sa source.
 */

export interface Source { field: string; source: string; url?: string; at: string }

interface Candidate {
  name: string;
  trade: string;
  siren?: string; siret?: string; naf?: string; legal_form?: string; created_on?: string; staff_band?: string;
  address?: string; postcode?: string; city?: string; lat?: number; lon?: number;
  phone?: string; email?: string; website?: string;
  sources: Source[];
}

const now = () => new Date().toISOString();

// ---------- Source 1 : SIRENE ----------
interface ReResult {
  siren: string; nom_complet: string; nature_juridique?: string; tranche_effectif_salarie?: string | null;
  date_creation?: string; activite_principale?: string;
  siege?: { siret?: string; adresse?: string; code_postal?: string; libelle_commune?: string; latitude?: string; longitude?: string; etat_administratif?: string };
  matching_etablissements?: { siret?: string; adresse?: string; code_postal?: string; libelle_commune?: string; latitude?: string; longitude?: string; etat_administratif?: string; activite_principale?: string }[];
}

async function fromSirene(trade: Trade, lat: number, lon: number, radiusKm: number, limit: number): Promise<Candidate[]> {
  const out: Candidate[] = [];
  const perPage = 25;
  for (let page = 1; out.length < limit && page <= 4 && msLeft() > 2000; page++) {
    const url =
      `https://recherche-entreprises.api.gouv.fr/near_point?lat=${lat}&long=${lon}&radius=${Math.min(radiusKm, 50)}` +
      `&activite_principale=${trade.naf.join(",")}&etat_administratif=A&per_page=${perPage}&page=${page}`;
    const data = parseJson<{ results?: ReResult[]; total_pages?: number }>(await cachedFetch(url, { ttlHours: 72 }), {});
    for (const r of data.results ?? []) {
      if (!r.nom_complet || r.nom_complet.includes("NON-DIFFUSIBLE")) continue;
      const e = r.matching_etablissements?.find((m) => m.etat_administratif !== "F") ?? r.siege;
      if (!e) continue;
      // Diffusion partielle demandée par l'entrepreneur (adresse/coordonnées masquées) : on respecte ce choix, fiche ignorée.
      if (isNonDiffusible(e)) continue;
      const src: Source = { field: "identité, adresse, NAF, date de création", source: "SIRENE (API Recherche d'entreprises)", url: `https://annuaire-entreprises.data.gouv.fr/entreprise/${r.siren}`, at: now() };
      out.push({
        name: r.nom_complet,
        trade: trade.key,
        siren: r.siren,
        siret: e.siret,
        naf: r.activite_principale,
        legal_form: r.nature_juridique,
        created_on: r.date_creation,
        staff_band: r.tranche_effectif_salarie ?? undefined,
        address: e.adresse,
        postcode: e.code_postal,
        city: e.libelle_commune,
        lat: coord(e.latitude),
        lon: coord(e.longitude),
        sources: [src],
      });
    }
    if (!data.total_pages || page >= data.total_pages) break;
    await sleep(250); // limite publique : 7 requêtes/s
  }
  return out.slice(0, limit);
}

// ---------- Source 2 : OpenStreetMap ----------
interface OsmEl { type: string; id: number; lat?: number; lon?: number; center?: { lat: number; lon: number }; tags?: Record<string, string> }

async function fromOsm(trade: Trade, lat: number, lon: number, radiusKm: number): Promise<Candidate[]> {
  const filters = trade.osm.map((kv) => {
    const [k, v] = kv.split("=");
    return `nwr["${k}"="${v}"](around:${radiusKm * 1000},${lat},${lon});`;
  });
  const q = `[out:json][timeout:25];(${filters.join("")});out center tags 200;`;
  const body = await cachedFetch("https://overpass-api.de/api/interpreter", {
    ttlHours: 72,
    timeoutMs: 40000,
    init: { method: "POST", body: new URLSearchParams({ data: q }).toString(), headers: { "Content-Type": "application/x-www-form-urlencoded" } },
  });
  const els = parseJson<{ elements?: OsmEl[] }>(body, {}).elements ?? [];
  return els
    .filter((e) => e.tags?.name)
    .map((e) => {
      const t = e.tags!;
      const url = `https://www.openstreetmap.org/${e.type}/${e.id}`;
      const fields = ["nom", t.phone || t["contact:phone"] ? "téléphone" : "", t.website || t["contact:website"] ? "site web" : "", t.email || t["contact:email"] ? "e-mail" : ""].filter(Boolean);
      return {
        name: t.name,
        trade: trade.key,
        address: [t["addr:housenumber"], t["addr:street"]].filter(Boolean).join(" ") || undefined,
        postcode: t["addr:postcode"],
        city: t["addr:city"],
        lat: coord(e.lat ?? e.center?.lat),
        lon: coord(e.lon ?? e.center?.lon),
        phone: t.phone || t["contact:phone"],
        email: t.email || t["contact:email"],
        website: t.website || t["contact:website"],
        sources: [{ field: fields.join(", "), source: "OpenStreetMap (ODbL)", url, at: now() }],
      } satisfies Candidate;
    });
}

// ---------- Fusion / dédoublonnage ----------
function sameBusiness(a: Candidate, b: Candidate) {
  const na = slugify(a.name), nb = slugify(b.name);
  const nameMatch = na === nb || (na.length > 5 && nb.length > 5 && (na.includes(nb) || nb.includes(na)));
  if (!nameMatch) return false;
  if (a.lat && a.lon && b.lat && b.lon) return distanceKm({ lat: a.lat, lon: a.lon }, { lat: b.lat, lon: b.lon }) < 1;
  return !!a.postcode && a.postcode === b.postcode;
}

function mergeCandidates(sirene: Candidate[], osm: Candidate[]): Candidate[] {
  const merged = sirene.map((c) => ({ ...c, sources: [...c.sources] }));
  for (const o of osm) {
    const m = merged.find((c) => sameBusiness(c, o));
    if (m) {
      m.phone ??= o.phone; m.email ??= o.email; m.website ??= o.website;
      m.sources.push(...o.sources);
    } else merged.push(o); // présent dans OSM seulement : à vérifier (pas de SIREN)
  }
  return merged;
}

// ---------- Scoring (transparent, détaillé) ----------
export function scoreProspect(p: {
  web_status: string; web_audit?: WebAudit | null; created_on?: string | null; phone?: string | null;
  email?: string | null; sources: Source[]; staff_band?: string | null; siren?: string | null;
}): { score: number; detail: [string, number][] } {
  const d: [string, number][] = [];
  const web = { none: 35, unknown: 22, outdated: 30, weak: 15, ok: 0, error: 25 }[p.web_status] ?? 0;
  d.push([`Présence web : ${p.web_status}`, web]);
  if (p.created_on) {
    const years = (Date.now() - new Date(p.created_on).getTime()) / 3.15e10;
    d.push([`Ancienneté ${years.toFixed(1)} an(s)`, years < 1 ? 12 : years < 10 ? 10 : 6]);
  }
  if (p.phone) d.push(["Téléphone public", 15]);
  if (p.email) d.push(["E-mail public", 5]);
  const srcCount = new Set(p.sources.map((s) => s.source)).size;
  d.push([`Fiabilité : ${srcCount} source(s)`, srcCount >= 2 ? 12 : 5]);
  if (p.siren) d.push(["Entreprise active (SIRENE)", 8]);
  if (p.staff_band && !["NN", "00"].includes(p.staff_band)) d.push(["Emploie des salariés", 8]);
  const score = Math.min(100, d.reduce((s, [, v]) => s + v, 0));
  return { score, detail: d };
}

export function webStatusFromAudit(website: string | null | undefined, a: WebAudit | null): string {
  if (!website) return "unknown"; // absence dans les sources ≠ absence de site : à vérifier
  if (!a || a.error) return "error";
  return a.score < 45 ? "outdated" : a.score < 70 ? "weak" : "ok";
}

/** Recherche + enregistrement. Renvoie le nombre de nouveaux prospects. */
/**
 * Recherche reprenable : `offset` = nombre de candidats déjà traités. Si l'échéance de l'exécution approche,
 * on s'arrête et on renvoie `next` (les réponses SIRENE/OSM sont en cache 72 h, la reprise ne refait pas d'appel).
 */
export async function searchProspects(opts: { trade: string; limit?: number; offset?: number }) {
  const s = await getSettings();
  const trade = tradeByKey(opts.trade);
  if (!trade) throw new Error(`Métier inconnu : ${opts.trade}`);
  const { lat, lon, radiusKm } = s.base;
  const limit = opts.limit ?? s.automation.prospectsPerSearch;

  const errors: string[] = [];
  const [sir, osm] = await Promise.all([
    fromSirene(trade, lat, lon, radiusKm, limit).catch((e) => (errors.push(`SIRENE : ${e.message}`), [] as Candidate[])),
    fromOsm(trade, lat, lon, radiusKm).catch((e) => (errors.push(`OSM : ${e.message}`), [] as Candidate[])),
  ]);
  if (!sir.length && !osm.length && errors.length) throw new Error(errors.join(" | "));

  let created = 0, updated = 0;
  const newIds: number[] = [];
  const all = mergeCandidates(sir, osm);
  const offset = opts.offset ?? 0;
  let next: number | null = null;
  for (let i = offset; i < all.length; i++) {
    if (i > offset && msLeft() < 1500) { next = i; break; } // suite à la prochaine exécution
    const c = all[i];
    if (c.lat && c.lon && distanceKm({ lat, lon }, { lat: c.lat, lon: c.lon }) > radiusKm) continue;
    const key = dedupeKey(c);
    const existing = await get<{ id: number; sources: string }>(
      "SELECT id, sources FROM prospects WHERE dedupe_key=? OR (siren IS NOT NULL AND siren=?)", key, c.siren ?? "",
    );
    if (existing) {
      // Complète seulement les champs vides, ne remplace jamais une donnée existante.
      const src = parseJson<Source[]>(existing.sources, []);
      const known = new Set(src.map((x) => x.source));
      const add = c.sources.filter((x) => !known.has(x.source));
      await run(
        `UPDATE prospects SET phone=COALESCE(phone,?), email=COALESCE(email,?), website=COALESCE(website,?), sources=?, updated_at=datetime('now') WHERE id=?`,
        c.phone ?? null, c.email ?? null, c.website ?? null, JSON.stringify([...src, ...add]), existing.id,
      );
      updated++;
      continue;
    }
    const r = await run(
      `INSERT INTO prospects (dedupe_key,name,trade,siren,siret,naf,legal_form,created_on,staff_band,address,postcode,city,lat,lon,phone,email,website,sources,stage)
       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)`,
      key, c.name, tradeByNaf(c.naf)?.key ?? c.trade, c.siren ?? null, c.siret ?? null, c.naf ?? null, c.legal_form ?? null,
      c.created_on ?? null, c.staff_band ?? null, c.address ?? null, c.postcode ?? null, c.city ?? null, c.lat ?? null, c.lon ?? null,
      c.phone ?? null, c.email ?? null, c.website ?? null, JSON.stringify(c.sources), c.siren ? "new" : "to_verify",
    );
    const id = Number(r.lastInsertRowid);
    await log("prospect", id, "Étape 1 — trouvé", c.sources.map((x) => x.source).join(" + "));
    await rescore(id);
    newIds.push(id);
    created++;
  }
  return { created, updated, newIds, next, sirene: sir.length, osm: osm.length, warnings: errors };
}

/** Recalcule statut web + score (sans réseau). */
export async function rescore(id: number) {
  const p = await get<Record<string, string | null>>("SELECT * FROM prospects WHERE id=?", id);
  if (!p) return;
  const audit = parseJson<WebAudit | null>(p.web_audit, null);
  const web_status = p.web_status === "none" ? "none" : webStatusFromAudit(p.website, audit);
  const { score, detail } = scoreProspect({ ...p, web_status, web_audit: audit, sources: parseJson(p.sources, []) });
  await run("UPDATE prospects SET web_status=?, score=?, score_detail=?, updated_at=datetime('now') WHERE id=?", web_status, score, JSON.stringify(detail), id);
}

/** Étape 2-3 : audit du site existant puis qualification. */
export async function auditProspect(id: number) {
  const p = await get<{ website: string | null; stage: string; email: string | null; sources: string }>(
    "SELECT website, stage, email, sources FROM prospects WHERE id=?", id,
  );
  if (!p) throw new Error("Prospect introuvable");
  if (p.website) {
    const a = await auditWebsite(p.website);
    await run("UPDATE prospects SET web_audit=? WHERE id=?", JSON.stringify(a), id);
    await log("prospect", id, "Étape 2 — site analysé", a.error ?? `score ${a.score}/100`);
    // E-mail publié par l'entreprise sur son propre site : on le garde, avec sa source.
    const email = a.emails?.[0];
    if (!p.email && email) {
      const src: Source = { field: "e-mail", source: "site web de l'entreprise (page d'accueil)", url: a.url, at: now() };
      await run("UPDATE prospects SET email=?, sources=? WHERE id=? AND email IS NULL", email, JSON.stringify([...parseJson<Source[]>(p.sources, []), src]), id);
      await log("prospect", id, "E-mail trouvé sur le site de l'entreprise", email);
    }
  } else if (ownDomain(p.email)) {
    // Adresse sur un domaine propre : l'entreprise a peut-être un site. On vérifie avant d'affirmer le contraire.
    const a = await auditWebsite(`https://${ownDomain(p.email)}`);
    const found = !a.error && a.checks.some((c) => c.label === "Réponse HTTP 200" && c.ok);
    const src: Source = { field: "site web", source: "domaine de l'adresse e-mail professionnelle, page consultée", url: a.url, at: now() };
    await run("UPDATE prospects SET web_audit=?, website=?, sources=? WHERE id=? AND website IS NULL",
      JSON.stringify(a), found ? a.url : null, JSON.stringify([...parseJson<Source[]>(p.sources, []), ...(found ? [src] : [])]), id);
    await log("prospect", id, "Étape 2 — domaine de l'e-mail vérifié", found ? `site trouvé, score ${a.score}/100` : "aucun site joignable");
  }
  await rescore(id);
  const q = (await get<{ score: number }>("SELECT score FROM prospects WHERE id=?", id))!;
  if (["new", "to_verify"].includes(p.stage) && q.score >= 55) {
    await run("UPDATE prospects SET stage='qualified' WHERE id=? AND siren IS NOT NULL", id);
    await log("prospect", id, "Étape 3 — qualifié", `score ${q.score}`);
  }
  return q.score;
}

#!/usr/bin/env node
// Boîte d'envoi des e-mails de prospection (sans dépendance : API HTTP libSQL).
// L'envoi lui-même est fait par l'appelant (session Claude planifiée, via Gmail), puis enregistré ici.
// Autorisation permanente de l'utilisateur (2026-12-21) : envoi automatique, avec les garde-fous ci-dessous.
//
//   node scripts/outbox.mjs due            -> JSON des e-mails à envoyer maintenant (premiers contacts + relances)
//                                             et mise en file des démos / brouillons manquants
//   node scripts/outbox.mjs enrich         -> recherche des adresses manquantes, sans préparer d'envoi
//   node scripts/outbox.mjs sent <emailId> <gmailMessageId>
//   node scripts/outbox.mjs reply <adresse> stop|interested|other
//   node scripts/outbox.mjs status         -> compteurs
//
// Garde-fous : adresse publique avec source, opt_out respecté, démo joignable publiquement (HTTP 200),
// 20 envois max par jour, 1 premier contact + 1 seule relance (J+7) par prospect, jamais après une réponse.
// Coordonnées : annuaire public RGE de l'ADEME (Licence Ouverte), rapproché par SIREN/SIRET, à chaque `due` ou via `enrich`.
// Variables : DATABASE_URL (libsql://…), DATABASE_AUTH_TOKEN (sinon jeton d'un jour demandé à api.turso.tech), APP_URL.

import { outreachState, ownWebsite, pickRge } from "../src/lib/contact.ts";

const DB_URL = (process.env.DATABASE_URL || "libsql://agence-benhxr.aws-eu-central-1.turso.io").replace(/^libsql:/, "https:");
const APP = (process.env.APP_URL || "https://agence-web-ai.netlify.app").replace(/\/$/, "");
const DAILY_CAP = Number(process.env.OUTBOX_DAILY_CAP) || 20;
const FOLLOWUP_DAYS = 7;
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[a-z]{2,24}$/i;

async function token() {
  if (process.env.DATABASE_AUTH_TOKEN) return process.env.DATABASE_AUTH_TOKEN;
  const host = new URL(DB_URL).hostname; // agence-<org>.<region>.turso.io
  const [db, org] = host.split(".")[0].split(/-(?=[^-]+$)/);
  const r = await fetch(`https://api.turso.tech/v1/organizations/${org}/databases/${db}/auth/tokens?expiration=1d`, {
    method: "POST",
    headers: { Authorization: "Bearer injected-by-proxy" },
  });
  if (!r.ok) throw new Error(`Jeton Turso refusé (${r.status})`);
  return (await r.json()).jwt;
}

let TOKEN;
const arg = (v) =>
  v === null || v === undefined ? { type: "null" }
  : typeof v === "number" ? (Number.isInteger(v) ? { type: "integer", value: String(v) } : { type: "float", value: v })
  : { type: "text", value: String(v) };

async function q(sql, ...args) {
  TOKEN ??= await token();
  const r = await fetch(`${DB_URL}/v2/pipeline`, {
    method: "POST",
    headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify({ requests: [{ type: "execute", stmt: { sql, args: args.map(arg) } }, { type: "close" }] }),
  });
  const j = await r.json();
  const res = j.results?.[0];
  if (!r.ok || res?.type !== "ok") throw new Error(`SQL : ${JSON.stringify(res?.error ?? j)}`);
  const { cols, rows } = res.response.result;
  return rows.map((row) => Object.fromEntries(row.map((c, i) => [cols[i].name, c.type === "null" ? null : c.type === "integer" ? Number(c.value) : c.value])));
}

const rebase = (t) => t.replace(/https?:\/\/[^\s"'<>/]+\/(demo|api\/contact)\/([A-Za-z0-9_-]+)/g, (_m, k, tok) => `${APP}/${k}/${tok}`);
async function demoOk(tok) {
  try {
    const r = await fetch(`${APP}/demo/${tok}`, { redirect: "manual", signal: AbortSignal.timeout(15000) });
    return r.status === 200;
  } catch {
    return false;
  }
}
const log = (entityId, action, detail) =>
  q("INSERT INTO activity (entity, entity_id, action, detail) VALUES ('prospect',?,?,?)", entityId, action, detail ?? null);

async function sentToday() {
  return (await q("SELECT COUNT(*) n FROM emails WHERE status='sent' AND sent_at >= date('now')"))[0].n;
}

const RGE = "https://data.ademe.fr/data-fair/api/v1/datasets/liste-des-entreprises-rge-2/lines";
/** Cherche l'adresse publique des prospects qui n'en ont pas. Rien n'est déduit : seule la fiche de la même entreprise compte. */
async function enrich() {
  const ps = await q("SELECT id, siren, siret, staff_band, sources, phone, website FROM prospects WHERE email IS NULL AND siren IS NOT NULL AND opt_out=0");
  let emails = 0, phones = 0, websites = 0;
  for (let i = 0; i < ps.length; i += 40) {
    const part = ps.slice(i, i + 40);
    const r = await fetch(`${RGE}?size=1000&qs=${encodeURIComponent(part.map((p) => `siret:${p.siren}*`).join(" OR "))}`, { signal: AbortSignal.timeout(30000) });
    if (!r.ok) throw new Error(`Annuaire RGE : HTTP ${r.status}`);
    const { results } = await r.json();
    for (const p of part) {
      const l = pickRge(p, results);
      const email = l?.email.trim().toLowerCase();
      if (!email || !EMAIL_RE.test(email)) continue;
      const phone = p.phone ? null : l.telephone || null;
      const website = p.website ? null : ownWebsite(l.site_internet);
      const src = { source: "annuaire public RGE de l'ADEME", url: `${RGE}?qs=siret:${l.siret}`, at: new Date().toISOString() };
      const add = [["téléphone", phone], ["site web", website], ["e-mail", email]].filter(([, v]) => v).map(([field]) => ({ field, ...src }));
      await q(
        "UPDATE prospects SET email=?, phone=COALESCE(phone,?), website=COALESCE(website,?), sources=?, updated_at=datetime('now') WHERE id=? AND email IS NULL",
        email, phone, website, JSON.stringify([...JSON.parse(p.sources || "[]"), ...add]), p.id,
      );
      // Brouillon écrit avant cette recherche : à refaire avec les nouvelles informations.
      await q("DELETE FROM emails WHERE prospect_id=? AND kind='initial' AND status='draft'", p.id);
      await log(p.id, "Coordonnées publiques trouvées (annuaire RGE)", [email, phone, website].filter(Boolean).join(" · "));
      emails++; if (phone) phones++; if (website) websites++;
    }
  }
  return { sans_adresse_avant: ps.length, emails_trouves: emails, telephones: phones, sites: websites };
}

/**
 * Prépare la suite pour la file des agents (exécutée en production toutes les 15 min) :
 * démo pour chaque prospect avec adresse e-mail et sans démo, puis brouillon d'e-mail une fois la démo prête.
 */
async function prepare() {
  const enq = (type, agent, pid, payload) =>
    q(
      `INSERT INTO tasks (agent, type, payload, dedupe_key) SELECT ?,?,?,?
       WHERE NOT EXISTS (SELECT 1 FROM tasks WHERE dedupe_key=? AND status IN ('queued','running','done'))`,
      agent, type, JSON.stringify(payload), `${type}:outbox:${pid}`, `${type}:outbox:${pid}`,
    );
  const notSent = "NOT EXISTS (SELECT 1 FROM emails e WHERE e.prospect_id=p.id AND e.status='sent')";
  const toAudit = (await q(
    `SELECT p.id, p.email, p.website, p.web_audit FROM prospects p WHERE p.email IS NOT NULL AND p.opt_out=0 AND ${notSent}`,
  )).filter((p) => outreachState(p) === "audit");
  for (const p of toAudit) await enq("prospect.audit", "prospector", p.id, { prospectId: p.id });
  const needDemo = (await q(
    `SELECT p.id, p.email, p.website, p.web_audit FROM prospects p WHERE p.email IS NOT NULL AND p.opt_out=0
       AND p.stage IN ('new','to_verify','qualified') AND NOT EXISTS (SELECT 1 FROM sites s WHERE s.prospect_id=p.id)
     ORDER BY p.score DESC`,
  )).filter((p) => outreachState(p) === "ok").slice(0, 20);
  for (const p of needDemo) await enq("site.generate", "developer", p.id, { prospectId: p.id });
  const needDraft = (await q(
    `SELECT p.id, p.email, p.website, p.web_audit FROM prospects p WHERE p.email IS NOT NULL AND p.opt_out=0
       AND EXISTS (SELECT 1 FROM sites s WHERE s.prospect_id=p.id AND s.status IN ('qa_passed','approved','published'))
       AND NOT EXISTS (SELECT 1 FROM emails e WHERE e.prospect_id=p.id)`,
  )).filter((p) => outreachState(p) === "ok").slice(0, 40);
  for (const p of needDraft) await enq("sales.email", "sales", p.id, { prospectId: p.id, kind: "initial" });
  return { sites_a_verifier: toAudit.length, demos_demandees: needDemo.length, brouillons_demandes: needDraft.length };
}

async function due() {
  let budget = DAILY_CAP - (await sentToday());
  const out = [];
  const skipped = { demo_inaccessible: 0, adresse_invalide: 0, site_existant_ou_a_verifier: 0 };
  if (budget <= 0) return { out, budget: 0, skipped };

  // Premiers contacts : brouillon existant, prospect avec adresse, aucun e-mail déjà envoyé.
  const initial = await q(
    `SELECT e.id, e.subject, e.body, p.id pid, p.email, p.name, p.website, p.web_audit, s.token FROM emails e
     JOIN prospects p ON p.id=e.prospect_id
     LEFT JOIN sites s ON s.id=(SELECT MAX(id) FROM sites WHERE prospect_id=p.id)
     WHERE e.kind='initial' AND e.status IN ('draft','approved') AND p.opt_out=0 AND p.email IS NOT NULL
       AND p.stage NOT IN ('replied','quote_sent','negotiation','signed','refused','client')
       AND NOT EXISTS (SELECT 1 FROM emails x WHERE x.prospect_id=p.id AND x.status='sent')
     ORDER BY p.score DESC, e.id LIMIT 200`,
  );
  const seen = new Set();
  for (const e of initial) {
    if (out.length >= budget || seen.has(e.pid)) continue;
    seen.add(e.pid);
    if (outreachState(e) !== "ok") { skipped.site_existant_ou_a_verifier++; continue; }
    if (!EMAIL_RE.test(e.email)) { skipped.adresse_invalide++; continue; }
    if (e.token && !(await demoOk(e.token))) { skipped.demo_inaccessible++; continue; }
    out.push({ emailId: e.id, prospectId: e.pid, to: e.email, subject: e.subject, body: rebase(e.body), kind: "initial" });
  }

  // Relances : premier contact envoyé il y a 7 jours ou plus, sans réponse ni relance.
  const follow = await q(
    `SELECT e.id, e.subject, p.id pid, p.email, p.name, s.token FROM emails e
     JOIN prospects p ON p.id=e.prospect_id
     LEFT JOIN sites s ON s.id=(SELECT MAX(id) FROM sites WHERE prospect_id=p.id)
     WHERE e.kind='initial' AND e.status='sent' AND e.sent_at <= datetime('now', ?) AND p.opt_out=0
       AND p.stage IN ('contacted','follow_up')
       AND NOT EXISTS (SELECT 1 FROM emails x WHERE x.prospect_id=p.id AND x.kind='followup' AND x.status='sent')`,
    `-${FOLLOWUP_DAYS} days`,
  );
  const settings = JSON.parse((await q("SELECT value FROM settings WHERE key='app'"))[0]?.value ?? "{}");
  const sender = (settings.company?.legalName || "").replace(/\s*\(?\b(EI|EIRL)\)?\s*$/i, "").trim() || settings.agencyName || "Agence Web AI";
  for (const e of follow) {
    if (out.length >= budget) break;
    if (!EMAIL_RE.test(e.email) || (e.token && !(await demoOk(e.token)))) continue;
    const demo = e.token ? ` (maquette : ${APP}/demo/${e.token})` : "";
    const body = `Bonjour,\n\nJe me permets de revenir vers vous au sujet de ma proposition de site internet${demo}.\nAvez-vous eu le temps d'y jeter un œil ?\n\nBien cordialement,\n${sender}\n\n—\nPour ne plus être contacté, répondez « STOP ».`;
    // Relance déjà préparée lors d'un passage précédent (envoi interrompu) : réutilisée, jamais dupliquée.
    const [prev] = await q("SELECT id FROM emails WHERE prospect_id=? AND kind='followup' AND status IN ('draft','approved') ORDER BY id LIMIT 1", e.pid);
    const id = prev?.id ?? (await q("INSERT INTO emails (prospect_id, kind, subject, body) VALUES (?,?,?,?) RETURNING id", e.pid, "followup", `Re: ${e.subject}`, body))[0].id;
    out.push({ emailId: id, prospectId: e.pid, to: e.email, subject: `Re: ${e.subject}`, body, kind: "followup" });
  }
  return { out, budget, skipped };
}

async function markSent(emailId, gmailId) {
  const [e] = await q("SELECT prospect_id, kind FROM emails WHERE id=?", Number(emailId));
  if (!e) throw new Error("E-mail introuvable");
  await q("UPDATE emails SET status='sent', approved_at=COALESCE(approved_at, datetime('now')), sent_at=datetime('now') WHERE id=?", Number(emailId));
  await q(
    "UPDATE prospects SET stage=?, updated_at=datetime('now') WHERE id=? AND stage NOT IN ('replied','quote_sent','negotiation','signed','refused','client')",
    e.kind === "followup" ? "follow_up" : "contacted", e.prospect_id,
  );
  await log(e.prospect_id, e.kind === "followup" ? "Relance envoyée (automatique)" : "Étape 11 — e-mail envoyé (automatique)", `Gmail ${gmailId ?? ""}`.trim());
}

async function reply(address, kind) {
  const ps = await q("SELECT id FROM prospects WHERE lower(email)=lower(?)", address);
  for (const p of ps) {
    if (kind === "stop") {
      await q("UPDATE prospects SET opt_out=1, stage='refused', updated_at=datetime('now') WHERE id=?", p.id);
      await log(p.id, "Désinscription (réponse STOP)", address);
    } else {
      await q("UPDATE prospects SET stage='replied', updated_at=datetime('now') WHERE id=? AND stage NOT IN ('quote_sent','negotiation','signed','client')", p.id);
      await log(p.id, kind === "interested" ? "Réponse intéressée à l'e-mail" : "Réponse reçue à l'e-mail", address);
    }
  }
  return ps.length;
}

const [cmd, a, b] = process.argv.slice(2);
if (cmd === "enrich") console.log(JSON.stringify(await enrich(), null, 1));
else if (cmd === "due") console.log(JSON.stringify({ recherche: await enrich().catch((e) => ({ erreur: e.message })), ...(await due()), preparation: await prepare() }, null, 1));
else if (cmd === "sent") { await markSent(a, b); console.log("ok"); }
else if (cmd === "reply") console.log(JSON.stringify({ prospects: await reply(a, b) }));
else if (cmd === "status") {
  console.log(JSON.stringify({
    envoyes_aujourdhui: await sentToday(),
    envoyes_total: (await q("SELECT COUNT(*) n FROM emails WHERE status='sent'"))[0].n,
    brouillons_avec_adresse: (await q("SELECT COUNT(*) n FROM emails e JOIN prospects p ON p.id=e.prospect_id WHERE e.status IN ('draft','approved') AND p.email IS NOT NULL AND p.opt_out=0"))[0].n,
    prospects_avec_adresse: (await q("SELECT COUNT(*) n FROM prospects WHERE email IS NOT NULL AND opt_out=0"))[0].n,
    demo_publique: (await demoOk((await q("SELECT token FROM sites LIMIT 1"))[0]?.token ?? "x")),
  }));
} else {
  console.error("Usage : due | enrich | sent <emailId> <gmailId> | reply <adresse> stop|interested|other | status");
  process.exit(1);
}

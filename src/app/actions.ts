"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { checkPassword, createSession, destroySession, requireAuth } from "@/lib/auth";
import { get, log, parseJson, run, tx } from "@/lib/db";
import { dedupeKey, STAGES, TRADES, type Settings } from "@/lib/domain";
import { getSettings, saveSettings } from "@/lib/settings";
import { enqueue, runQueue } from "@/lib/orchestrator";
import { auditProspect, rescore } from "@/lib/agents/prospector";
import { generateSite, type SiteContent } from "@/lib/agents/developer";
import type { Design } from "@/lib/agents/designer";
import { runQa } from "@/lib/agents/qa";
import { createQuote, draftEmail } from "@/lib/agents/sales";

const str = (f: FormData, k: string) => {
  const v = f.get(k);
  return typeof v === "string" && v.trim() ? v.trim() : null;
};
const num = (f: FormData, k: string) => Number(f.get(k));
const STAGE_KEYS = STAGES.map(([k]) => k) as string[];

// ---------- Session ----------
const attempts = new Map<string, { n: number; t: number }>();
export async function login(_: unknown, f: FormData) {
  const k = "admin";
  const a = attempts.get(k) ?? { n: 0, t: Date.now() };
  if (Date.now() - a.t > 15 * 60_000) Object.assign(a, { n: 0, t: Date.now() });
  if (a.n >= 8) return { error: "Trop de tentatives, réessayez dans 15 minutes." };
  if (!checkPassword(String(f.get("password") ?? ""))) {
    a.n++;
    attempts.set(k, a);
    return { error: "Mot de passe incorrect." };
  }
  attempts.delete(k);
  await createSession();
  redirect("/");
}
export async function logout() {
  await destroySession();
  redirect("/login");
}

// ---------- Orchestrateur ----------
export async function launchSearch(f: FormData) {
  await requireAuth();
  const trades = f.getAll("trade").map(String).filter((t) => TRADES.some((x) => x.key === t));
  for (const trade of trades) enqueue("prospect.search", { trade });
  log("campaign", null, "Campagne de recherche lancée", trades.join(", "));
  await runQueue();
  revalidatePath("/", "layout");
}
export async function runQueueAction() {
  await requireAuth();
  await runQueue();
  revalidatePath("/", "layout");
}
export async function toggleAgent(f: FormData) {
  await requireAuth();
  const s = getSettings();
  const a = String(f.get("agent"));
  if (s.agents[a]) s.agents[a].paused = !s.agents[a].paused;
  saveSettings(s);
  revalidatePath("/agents");
}
export async function retryTask(f: FormData) {
  await requireAuth();
  run("UPDATE tasks SET status='queued', attempts=0, error=NULL WHERE id=? AND status IN ('failed','paused')", num(f, "id"));
  revalidatePath("/agents");
}
export async function cancelTask(f: FormData) {
  await requireAuth();
  run("UPDATE tasks SET status='paused' WHERE id=? AND status='queued'", num(f, "id"));
  revalidatePath("/agents");
}

// ---------- Prospects ----------
export async function addProspect(f: FormData) {
  await requireAuth();
  const name = str(f, "name");
  if (!name) return;
  const postcode = str(f, "postcode");
  const key = dedupeKey({ name, postcode, siren: str(f, "siren") });
  if (get("SELECT id FROM prospects WHERE dedupe_key=?", key)) redirect("/prospects?dup=1");
  const r = run(
    `INSERT INTO prospects (dedupe_key, name, trade, siren, city, postcode, phone, email, website, sources, stage) VALUES (?,?,?,?,?,?,?,?,?,?,'to_verify')`,
    key, name, str(f, "trade"), str(f, "siren"), str(f, "city"), postcode, str(f, "phone"), str(f, "email"), str(f, "website"),
    JSON.stringify([{ field: "saisie", source: "Saisie manuelle", at: new Date().toISOString() }]),
  );
  const id = Number(r.lastInsertRowid);
  log("prospect", id, "Étape 1 — ajout manuel");
  rescore(id);
  redirect(`/prospects/${id}`);
}

export async function updateProspect(f: FormData) {
  await requireAuth();
  const id = num(f, "id");
  const stage = String(f.get("stage"));
  const before = get<{ stage: string; website: string | null; phone: string | null; email: string | null }>("SELECT stage, website, phone, email FROM prospects WHERE id=?", id);
  if (!before || !STAGE_KEYS.includes(stage)) return;
  const website = str(f, "website");
  const noSite = f.get("no_site") === "on";
  run(
    `UPDATE prospects SET stage=?, phone=?, email=?, website=?, notes=?, opt_out=?, web_status=CASE WHEN ? THEN 'none' WHEN web_status='none' THEN 'unknown' ELSE web_status END, updated_at=datetime('now') WHERE id=?`,
    stage, str(f, "phone"), str(f, "email"), website, str(f, "notes"), f.get("opt_out") === "on" ? 1 : 0, noSite ? 1 : 0, id,
  );
  if (stage !== before.stage) log("prospect", id, "Étape CRM", `→ ${STAGES.find(([k]) => k === stage)?.[1]}`);
  if (website !== before.website || before.phone !== str(f, "phone") || before.email !== str(f, "email")) {
    log("prospect", id, "Étape 2 — informations vérifiées manuellement");
    const src = parseJson<unknown[]>(get<{ sources: string }>("SELECT sources FROM prospects WHERE id=?", id)!.sources, []);
    src.push({ field: "coordonnées / site", source: "Vérification manuelle", at: new Date().toISOString() });
    run("UPDATE prospects SET sources=? WHERE id=?", JSON.stringify(src), id);
  }
  if (stage === "signed") run("INSERT OR IGNORE INTO clients (prospect_id) VALUES (?)", id);
  rescore(id);
  revalidatePath(`/prospects/${id}`);
}

export async function setStage(f: FormData) {
  await requireAuth();
  const id = num(f, "id");
  const stage = String(f.get("stage"));
  if (!STAGE_KEYS.includes(stage)) return;
  run("UPDATE prospects SET stage=?, updated_at=datetime('now') WHERE id=?", stage, id);
  if (stage === "signed") run("INSERT OR IGNORE INTO clients (prospect_id) VALUES (?)", id);
  log("prospect", id, "Étape CRM", `→ ${STAGES.find(([k]) => k === stage)?.[1]}`);
  revalidatePath("/crm");
}

export async function auditAction(f: FormData) {
  await requireAuth();
  const id = num(f, "id");
  await auditProspect(id);
  revalidatePath(`/prospects/${id}`);
}

export async function deleteProspect(f: FormData) {
  await requireAuth();
  if (f.get("confirm") !== "SUPPRIMER") return; // suppression = autorisation explicite
  const id = num(f, "id");
  run("DELETE FROM prospects WHERE id=?", id);
  log("prospect", id, "Supprimé par l'utilisateur");
  redirect("/prospects");
}

// ---------- Sites ----------
export async function generateSiteAction(f: FormData) {
  await requireAuth();
  const prospectId = num(f, "prospectId");
  const siteId = generateSite(prospectId);
  if (getSettings().automation.autoQaAfterGenerate) runQa(siteId);
  redirect(`/projects/${siteId}`);
}

export async function editSite(f: FormData) {
  await requireAuth();
  const id = num(f, "id");
  const site = get<{ prospect_id: number; content: string; design: string }>("SELECT prospect_id, content, design FROM sites WHERE id=?", id);
  if (!site) return;
  const c = parseJson<SiteContent>(site.content, {} as SiteContent);
  const services = String(f.get("services") ?? "")
    .split("\n").map((l) => l.trim()).filter(Boolean)
    .map((l) => ({ title: l.replace(/^\?\s*/, ""), toConfirm: l.startsWith("?") }));
  const photos = String(f.get("photos") ?? "").split("\n").map((l) => l.trim()).filter((u) => /^https:\/\//.test(u));
  const content: Partial<SiteContent> = {
    ...c,
    businessName: str(f, "businessName") ?? c.businessName,
    intro: str(f, "intro") ?? undefined,
    phone: str(f, "phone") ?? undefined,
    email: str(f, "email") ?? undefined,
    zone: str(f, "zone") ?? c.zone,
    services: services.length ? services : c.services,
    photos,
    legal: { director: str(f, "director") ?? undefined, host: str(f, "host") ?? undefined, publisher: str(f, "publisher") ?? undefined },
  };
  const design: Partial<Design> = { ...parseJson<Partial<Design>>(site.design, {}) };
  const tpl = str(f, "template");
  if (tpl === "classique" || tpl === "impact" || tpl === "epure") design.template = tpl;
  const primary = str(f, "primary");
  if (primary && /^#[0-9a-f]{6}$/i.test(primary)) design.primary = primary;
  run("UPDATE sites SET content=?, design=? WHERE id=?", JSON.stringify(content), JSON.stringify(design), id);
  generateSite(site.prospect_id);
  runQa(id);
  revalidatePath(`/projects/${id}`);
}

export async function qaAction(f: FormData) {
  await requireAuth();
  const id = num(f, "id");
  runQa(id);
  revalidatePath(`/projects/${id}`);
}

export async function approveSite(f: FormData) {
  await requireAuth();
  const id = num(f, "id");
  const site = get<{ prospect_id: number; status: string }>("SELECT prospect_id, status FROM sites WHERE id=?", id);
  if (!site || site.status !== "qa_passed") return; // pas de validation sans tests réussis
  tx(() => {
    run("UPDATE sites SET status='approved' WHERE id=?", id);
    run("UPDATE prospects SET stage='to_contact' WHERE id=? AND stage IN ('new','to_verify','qualified','demo')", site.prospect_id);
    log("site", id, "Étape 9 — validée par l'humain");
    log("prospect", site.prospect_id, "Étape 9 — démo validée");
  });
  await draftEmail(site.prospect_id).catch(() => null);
  revalidatePath(`/projects/${id}`);
}

export async function markPublished(f: FormData) {
  await requireAuth();
  const id = num(f, "id");
  if (f.get("confirm") !== "on") return;
  const site = get<{ prospect_id: number }>("SELECT prospect_id FROM sites WHERE id=? AND status='approved'", id);
  if (!site) return;
  run("UPDATE sites SET status='published' WHERE id=?", id);
  log("site", id, "Étape 15 — publication déclarée par l'utilisateur");
  log("prospect", site.prospect_id, "Étape 15 — site publié");
  revalidatePath(`/projects/${id}`);
}

// ---------- Commercial ----------
export async function draftEmailAction(f: FormData) {
  await requireAuth();
  const id = num(f, "prospectId");
  await draftEmail(id, f.get("kind") === "followup" ? "followup" : "initial");
  redirect("/sales");
}
export async function updateEmail(f: FormData) {
  await requireAuth();
  run("UPDATE emails SET subject=?, body=? WHERE id=? AND status='draft'", String(f.get("subject")), String(f.get("body")), num(f, "id"));
  revalidatePath("/sales");
}
export async function approveEmail(f: FormData) {
  await requireAuth();
  run("UPDATE emails SET status='approved', approved_at=datetime('now') WHERE id=? AND status='draft'", num(f, "id"));
  const e = get<{ prospect_id: number }>("SELECT prospect_id FROM emails WHERE id=?", num(f, "id"));
  if (e) log("prospect", e.prospect_id, "Étape 11 — envoi autorisé");
  revalidatePath("/sales");
}
export async function markEmailSent(f: FormData) {
  await requireAuth();
  const id = num(f, "id");
  const e = get<{ prospect_id: number; kind: string }>("SELECT prospect_id, kind FROM emails WHERE id=? AND status='approved'", id);
  if (!e) return;
  run("UPDATE emails SET status='sent', sent_at=datetime('now') WHERE id=?", id);
  run("UPDATE prospects SET stage=? WHERE id=? AND stage NOT IN ('replied','quote_sent','negotiation','signed','refused')", e.kind === "followup" ? "follow_up" : "contacted", e.prospect_id);
  log("prospect", e.prospect_id, "Étape 12 — e-mail envoyé", e.kind);
  revalidatePath("/sales");
}
export async function deleteEmail(f: FormData) {
  await requireAuth();
  run("DELETE FROM emails WHERE id=? AND status!='sent'", num(f, "id"));
  revalidatePath("/sales");
}

export async function createQuoteAction(f: FormData) {
  await requireAuth();
  const prospectId = num(f, "prospectId");
  const extraLabel = str(f, "extraLabel");
  const extraPrice = Number(f.get("extraPrice"));
  const id = createQuote(
    prospectId,
    f.getAll("offer").map(String),
    extraLabel && extraPrice > 0 ? [{ label: extraLabel, qty: 1, unit: extraPrice }] : [],
  );
  redirect(`/quotes/${id}`);
}
export async function setQuoteStatus(f: FormData) {
  await requireAuth();
  const id = num(f, "id");
  const status = String(f.get("status"));
  if (!["sent", "accepted", "refused"].includes(status)) return;
  const q = get<{ prospect_id: number }>("SELECT prospect_id FROM quotes WHERE id=?", id);
  if (!q) return;
  tx(() => {
    run(`UPDATE quotes SET status=?, ${status === "sent" ? "sent_at" : "decided_at"}=datetime('now') WHERE id=?`, status, id);
    const stage = { sent: "quote_sent", accepted: "signed", refused: "refused" }[status]!;
    run("UPDATE prospects SET stage=? WHERE id=?", stage, q.prospect_id);
    if (status === "accepted") run("INSERT OR IGNORE INTO clients (prospect_id) VALUES (?)", q.prospect_id);
    log("prospect", q.prospect_id, status === "accepted" ? "Étape 14 — devis accepté par le client" : `Devis ${status === "sent" ? "envoyé" : "refusé"}`);
  });
  revalidatePath(`/quotes/${id}`);
}

export async function addPayment(f: FormData) {
  await requireAuth();
  const prospectId = num(f, "prospectId");
  const amount = Number(f.get("amount"));
  if (!(amount > 0)) return;
  run("INSERT INTO payments (prospect_id, quote_id, kind, amount, method, paid_at) VALUES (?,?,?,?,?,?)",
    prospectId, f.get("quoteId") ? num(f, "quoteId") : null, String(f.get("kind") ?? "deposit"), amount, str(f, "method"), str(f, "paid_at") ?? new Date().toISOString().slice(0, 10));
  log("prospect", prospectId, "Paiement enregistré", `${amount} €`);
  revalidatePath(`/clients/${prospectId}`);
}

export async function updateClient(f: FormData) {
  await requireAuth();
  const id = num(f, "prospectId");
  run(
    `UPDATE clients SET contact_name=?, contact_email=?, contact_phone=?, domain=?, hosting=?, domain_renewal=?, maintenance_active=?, maintenance_price=?, contract_ref=?, contract_signed_at=?, notes=? WHERE prospect_id=?`,
    str(f, "contact_name"), str(f, "contact_email"), str(f, "contact_phone"), str(f, "domain"), str(f, "hosting"), str(f, "domain_renewal"),
    f.get("maintenance_active") === "on" ? 1 : 0, f.get("maintenance_price") ? Number(f.get("maintenance_price")) : null,
    str(f, "contract_ref"), str(f, "contract_signed_at"), str(f, "notes"), id,
  );
  revalidatePath(`/clients/${id}`);
}
export async function addChangeRequest(f: FormData) {
  await requireAuth();
  const d = str(f, "description");
  if (d) run("INSERT INTO change_requests (prospect_id, description) VALUES (?,?)", num(f, "prospectId"), d);
  revalidatePath(`/clients/${num(f, "prospectId")}`);
}
export async function closeChangeRequest(f: FormData) {
  await requireAuth();
  run("UPDATE change_requests SET status='done', done_at=datetime('now') WHERE id=?", num(f, "id"));
  revalidatePath(`/clients/${num(f, "prospectId")}`);
}

// ---------- Paramètres ----------
export async function saveSettingsAction(f: FormData) {
  await requireAuth();
  const s: Settings = getSettings();
  s.agencyName = str(f, "agencyName") ?? s.agencyName;
  s.base = { city: str(f, "city") ?? s.base.city, lat: num(f, "lat") || s.base.lat, lon: num(f, "lon") || s.base.lon, radiusKm: Math.min(50, Math.max(1, num(f, "radiusKm") || 30)) };
  s.trades = f.getAll("trades").map(String);
  s.offers = s.offers.map((o) => ({ ...o, label: str(f, `offer_label_${o.key}`) ?? o.label, price: Number(f.get(`offer_${o.key}`)) || o.price }));
  const newLabel = str(f, "new_offer_label");
  const newPrice = Number(f.get("new_offer_price"));
  if (newLabel && newPrice > 0) s.offers.push({ key: `o${Date.now()}`, label: newLabel, price: newPrice, recurring: f.get("new_offer_recurring") === "on" });
  s.company = {
    legalName: str(f, "legalName") ?? "", status: str(f, "status") ?? "", siret: str(f, "siret") ?? "",
    address: str(f, "address") ?? "", email: str(f, "email") ?? "", phone: str(f, "phone") ?? "",
    vatMode: f.get("vatMode") === "normal" ? "normal" : "franchise", vatRate: num(f, "vatRate") || 20,
    legalMentions: str(f, "legalMentions") ?? "",
  };
  s.ai = { enabled: f.get("aiEnabled") === "on", monthlyBudgetUsd: Math.max(0, num(f, "budget")), simpleModel: str(f, "simpleModel") ?? s.ai.simpleModel, complexModel: str(f, "complexModel") ?? s.ai.complexModel };
  s.automation = { maxTasksPerRun: Math.min(50, Math.max(1, num(f, "maxTasksPerRun") || 10)), autoQaAfterGenerate: f.get("autoQa") === "on", prospectsPerSearch: Math.min(100, Math.max(5, num(f, "prospectsPerSearch") || 25)) };
  for (const k of Object.keys(s.agents)) s.agents[k].dailyLimit = Math.max(1, num(f, `limit_${k}`) || s.agents[k].dailyLimit);
  saveSettings(s);
  revalidatePath("/", "layout");
  redirect("/settings?saved=1");
}

import "server-only";
import { appUrl } from "../env";
import { all, get, log, parseJson, run } from "../db";
import { cityLabel, displayName, inCity, senderName, tradeByKey, type Offer } from "../domain";
import { getSettings } from "../settings";
import { aiAvailable, complete } from "../ai";
import type { WebAudit } from "./web-audit";

/**
 * AGENT COMMERCIAL — modèles déterministes par défaut ; l'IA (modèle économique) ne sert
 * qu'à personnaliser le ton si elle est activée et dans le budget. Jamais d'envoi automatique.
 */



function findings(p: Record<string, unknown>): string[] {
  const a = parseJson<WebAudit | null>(p.web_audit, null);
  if (!p.website) return [];
  if (!a || a.error) return ["votre site semblait inaccessible lors de ma visite"];
  return a.checks.filter((c) => !c.ok).slice(0, 3).map((c) => {
    const map: Record<string, string> = {
      HTTPS: "le site n'est pas sécurisé (HTTPS), ce qui affiche un avertissement dans les navigateurs",
      "Adapté au mobile (meta viewport)": "le site ne s'affiche pas correctement sur téléphone",
      "Bouton d'appel (lien tel:)": "il n'y a pas de bouton pour vous appeler directement depuis un mobile",
      "Chargement < 3 s": "la page met plus de 3 secondes à charger",
      "Meta description": "le site est peu optimisé pour apparaître sur Google",
    };
    return map[c.label] ?? `point à améliorer : ${c.label.toLowerCase()}`;
  });
}

export async function templateEmail(p: Record<string, unknown>, demoUrl: string | null) {
  const s = await getSettings();
  const trade = tradeByKey(p.trade as string)?.label.toLowerCase() ?? "artisan";
  p = { ...p, name: displayName(String(p.name)), city: cityLabel(p.city as string) || null };
  const f = findings(p);
  const origin = parseJson<{ field: string; source: string }[]>(p.sources as string, []).filter((x) => x.field === "e-mail").at(-1)?.source;
  const sender = senderName(s);
  const where = inCity(p.city as string | null);
  const who = `${p.name} (${trade}${where ? ` ${where}` : ""}${p.created_on ? `, entreprise créée en ${String(p.created_on).slice(0, 4)}` : ""})`;
  const subject = `${p.name} : une proposition de site internet${where ? ` ${where}` : ""}`;
  const body = [
    "Bonjour,",
    "",
    `Je suis ${sender}, je crée des sites internet pour les artisans et petites entreprises autour du Havre.`,
    f.length
      ? `En regardant la présence en ligne de ${who}, j'ai remarqué que ${f.join(" ; ")}.`
      : p.website
        ? `J'ai consulté le site internet de ${who}.`
        : `Je n'ai pas trouvé de site internet pour ${who} dans les annuaires ouverts.`,
    "",
    demoUrl
      ? `J'ai préparé une maquette gratuite et sans engagement pour vous donner une idée du résultat : ${demoUrl}\n(Elle est privée, non publiée, et reste à compléter avec vos informations.)`
      : "Je peux vous préparer une maquette gratuite et sans engagement.",
    "",
    `Mes formules démarrent à ${Math.min(...s.offers.filter((o) => !o.recurring).map((o) => o.price))} €. Seriez-vous disponible pour un échange de 10 minutes cette semaine ?`,
    "",
    "Bien cordialement,",
    sender,
    [s.company.phone, s.company.email].filter(Boolean).join(" · "),
    "",
    "—",
    `Vous recevez ce message car vos coordonnées professionnelles sont publiques${origin ? ` (source : ${origin})` : ""}. Pour ne plus être contacté, répondez simplement « STOP ».`,
  ].join("\n");
  return { subject, body };
}

export async function draftEmail(prospectId: number, kind: "initial" | "followup" = "initial") {
  const p = await get<Record<string, unknown>>("SELECT * FROM prospects WHERE id=?", prospectId);
  if (!p) throw new Error("Prospect introuvable");
  if (p.opt_out) throw new Error("Ce prospect a demandé à ne plus être contacté");
  const site = await get<{ token: string }>("SELECT token FROM sites WHERE prospect_id=? ORDER BY id DESC LIMIT 1", prospectId);
  const demoUrl = site ? `${appUrl()}/demo/${site.token}` : null;

  let { subject, body } = await templateEmail(p, demoUrl);
  if (kind === "followup") {
    subject = `Re: ${subject}`;
    body = `Bonjour,\n\nJe me permets de revenir vers vous au sujet de ma proposition de site internet pour ${p.name}${demoUrl ? ` (maquette : ${demoUrl})` : ""}.\nAvez-vous eu le temps d'y jeter un œil ?\n\nBien cordialement,\n${senderName(await getSettings())}\n\n—\nPour ne plus être contacté, répondez « STOP ».`;
  }
  let ai = 0;
  if (kind === "initial" && await aiAvailable()) {
    try {
      body = await complete({
        agent: "sales",
        tier: "simple",
        prospectId,
        maxTokens: 800,
        system:
          "Tu réécris des e-mails de prospection B2B en français : ton naturel, poli, concis (120 mots max). " +
          "N'ajoute AUCUN fait, chiffre, avis, garantie ou promesse absent du texte. Garde le lien et la ligne de désinscription à l'identique. Réponds uniquement par le corps de l'e-mail.",
        prompt: body,
      });
      ai = 1;
    } catch {
      /* repli silencieux sur le modèle déterministe */
    }
  }
  const r = await run("INSERT INTO emails (prospect_id, kind, subject, body, ai_generated) VALUES (?,?,?,?,?)", prospectId, kind, subject, body, ai);
  await log("prospect", prospectId, "Étape 10 — e-mail préparé", kind === "followup" ? "relance" : "premier contact");
  return Number(r.lastInsertRowid);
}

export async function nextQuoteNumber() {
  const y = new Date().getFullYear();
  const n = (await get<{ n: number }>("SELECT COUNT(*) n FROM quotes WHERE number LIKE ?", `DEV-${y}-%`))!.n + 1;
  return `DEV-${y}-${String(n).padStart(3, "0")}`;
}

export interface QuoteLine { label: string; qty: number; unit: number; recurring?: boolean }

export async function createQuote(prospectId: number, offerKeys: string[], extra: QuoteLine[] = []) {
  const s = await getSettings();
  const lines: QuoteLine[] = [
    ...offerKeys
      .map((k) => s.offers.find((o) => o.key === k))
      .filter((o): o is Offer => !!o)
      .map((o) => ({ label: o.label, qty: 1, unit: o.price, recurring: !!o.recurring })),
    ...extra,
  ];
  if (!lines.length) throw new Error("Aucune prestation sélectionnée");
  const total = lines.filter((l) => !l.recurring).reduce((t, l) => t + l.qty * l.unit, 0);
  const vat = s.company.vatMode === "normal" ? s.company.vatRate : 0;
  const valid = new Date(Date.now() + 30 * 864e5).toISOString().slice(0, 10);
  const r = await run(
    "INSERT INTO quotes (prospect_id, number, lines, total_ht, vat_rate, valid_until) VALUES (?,?,?,?,?,?)",
    prospectId, await nextQuoteNumber(), JSON.stringify(lines), total, vat, valid,
  );
  await log("prospect", prospectId, "Étape 13 — devis créé (brouillon)", `${total} € HT`);
  return Number(r.lastInsertRowid);
}

/** Prospects contactés sans réponse depuis 7 jours => relance proposée. */
export async function dueFollowUps() {
  return await all<{ id: number; name: string; sent_at: string }>(
    `SELECT p.id, p.name, MAX(e.sent_at) sent_at FROM prospects p JOIN emails e ON e.prospect_id=p.id
     WHERE p.stage IN ('contacted','follow_up') AND p.opt_out=0 AND e.status='sent'
     GROUP BY p.id HAVING MAX(e.sent_at) < datetime('now','-7 days')`,
  );
}

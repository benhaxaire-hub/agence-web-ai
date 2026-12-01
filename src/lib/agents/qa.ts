import "server-only";
import { get, log, run } from "../db";

/**
 * AGENT QUALITÉ — contrôles statiques déterministes (instantanés, gratuits).
 * Les tests navigateur réels (mobile 375 px / desktop, débordement, erreurs console, formulaire)
 * sont faits par scripts/qa-browser.mjs (Playwright) et leur résultat est fusionné ici.
 */
export interface QaCheck { id: string; label: string; ok: boolean; severity: "bloquant" | "majeur" | "mineur"; info?: string }
export interface QaReport { passed: boolean; score: number; checks: QaCheck[]; browser?: unknown; at: string }

export function staticChecks(html: string, opts: { demo: boolean }): QaCheck[] {
  const ids = new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]));
  const anchors = [...html.matchAll(/href="#([^"]*)"/g)].map((m) => m[1]);
  const brokenAnchors = anchors.filter((a) => a && !ids.has(a));
  const imgs = [...html.matchAll(/<img\b[^>]*>/g)].map((m) => m[0]);
  const title = html.match(/<title>([^<]*)<\/title>/)?.[1] ?? "";
  const desc = html.match(/<meta name="description" content="([^"]*)"/)?.[1] ?? "";
  const inputs = [...html.matchAll(/<(input|textarea)\b[^>]*name="([^"]+)"/g)];
  const labelled = inputs.every((m) => {
    const idx = html.indexOf(m[0]);
    const before = html.lastIndexOf("<label", idx);
    const closeBefore = html.lastIndexOf("</label>", idx);
    return before > closeBefore;
  });
  const telLinks = [...html.matchAll(/href="tel:([^"]*)"/g)].map((m) => m[1]);
  const c: QaCheck[] = [
    { id: "doctype", label: "Doctype HTML5 et langue fr", ok: html.startsWith("<!doctype html>") && /<html lang="fr">/.test(html), severity: "majeur" },
    { id: "viewport", label: "Meta viewport (mobile)", ok: /name="viewport"/.test(html), severity: "bloquant" },
    { id: "title", label: "Title 20–70 caractères", ok: title.length >= 20 && title.length <= 70, severity: "majeur", info: `${title.length} car.` },
    { id: "desc", label: "Meta description 70–170 caractères", ok: desc.length >= 70 && desc.length <= 170, severity: "majeur", info: `${desc.length} car.` },
    { id: "h1", label: "Un seul H1", ok: (html.match(/<h1[\s>]/g) ?? []).length === 1, severity: "majeur" },
    { id: "anchors", label: "Liens internes valides", ok: brokenAnchors.length === 0, severity: "bloquant", info: brokenAnchors.join(", ") || undefined },
    { id: "alt", label: "Images avec texte alternatif", ok: imgs.every((i) => /\balt="[^"]+"/.test(i)), severity: "majeur" },
    { id: "labels", label: "Champs de formulaire étiquetés", ok: labelled, severity: "majeur" },
    { id: "form", label: "Formulaire avec point d'envoi", ok: /fetch\("https?:\/\/[^"]+\/api\/contact\//.test(html), severity: "bloquant" },
    { id: "tel", label: "Numéros tel: valides", ok: telLinks.every((t) => /^\+?\d{9,15}$/.test(t)), severity: "majeur" },
    { id: "cta", label: "Bouton d'appel ou de contact visible", ok: /class="btn callbar"/.test(html), severity: "majeur" },
    { id: "jsonld", label: "Données structurées LocalBusiness", ok: /"@type":"LocalBusiness"/.test(html), severity: "mineur" },
    { id: "weight", label: "Poids HTML < 100 Ko", ok: html.length < 100_000, severity: "mineur", info: `${Math.round(html.length / 1024)} Ko` },
    { id: "external", label: "Aucune ressource externe (RGPD, vitesse)", ok: !/<(script|link)[^>]+(src|href)="https?:/.test(html), severity: "mineur" },
    { id: "legal", label: "Mentions légales complètes", ok: !html.includes("[à compléter]"), severity: opts.demo ? "mineur" : "bloquant" },
    { id: "privacy", label: "Mention confidentialité du formulaire", ok: html.includes('id="confidentialite"'), severity: "majeur" },
  ];
  if (opts.demo) {
    c.push({ id: "banner", label: "Bandeau « démo non officielle »", ok: html.includes("non officielle"), severity: "bloquant" });
    c.push({ id: "noindex", label: "Démo non indexable (noindex)", ok: html.includes('content="noindex, nofollow"'), severity: "bloquant" });
  }
  return c;
}

export async function runQa(siteId: number, browser?: { checks: QaCheck[] } & Record<string, unknown>): Promise<QaReport> {
  const site = await get<{ html: string; prospect_id: number }>("SELECT html, prospect_id FROM sites WHERE id=?", siteId);
  if (!site) throw new Error("Site introuvable");
  const checks = [...staticChecks(site.html, { demo: true }), ...(browser?.checks ?? [])];
  const passed = checks.every((c) => c.ok || c.severity !== "bloquant");
  const score = Math.round((checks.filter((c) => c.ok).length / checks.length) * 100);
  const report: QaReport = { passed, score, checks, browser, at: new Date().toISOString() };
  await run(
    "UPDATE sites SET qa_report=?, status=CASE WHEN status IN ('approved','published') THEN status ELSE ? END, updated_at=datetime('now') WHERE id=?",
    JSON.stringify(report), passed ? "qa_passed" : "qa_failed", siteId,
  );
  await log("site", siteId, "Étape 7-8 — contrôle qualité", `${passed ? "OK" : "ÉCHEC"} ${score}%`);
  await log("prospect", site.prospect_id, "Étape 7-8 — rapport qualité", `${passed ? "OK" : "échec"} (${score}%)`);
  return report;
}

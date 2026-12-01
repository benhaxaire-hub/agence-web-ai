// Tests navigateur réels d'une démo (Playwright) : mobile 375 px + ordinateur 1280 px.
// Vérifie : erreurs console, débordement horizontal, bouton d'appel visible sur mobile,
// formulaire (validation côté client), puis envoie le rapport à l'application.
// Usage : APP_URL=... CRON_SECRET=... node scripts/qa-browser.mjs <siteId> [token]
import { chromium } from "playwright";
const [siteId, tokenArg] = process.argv.slice(2);
const app = (process.env.APP_URL || "http://localhost:3000").replace(/\/$/, "");
if (!siteId) { console.error("usage: qa-browser.mjs <siteId> [token]"); process.exit(1); }
const token = tokenArg || process.env.SITE_TOKEN;
if (!token) { console.error("Indiquez le jeton de la démo (visible dans l'URL /demo/<jeton>)"); process.exit(1); }
const browser = await chromium.launch();
const checks = [];
for (const [name, vp] of [["mobile", { width: 375, height: 740 }], ["ordinateur", { width: 1280, height: 800 }]]) {
  const page = await browser.newPage({ viewport: vp });
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  const t0 = Date.now();
  await page.goto(`${app}/demo/${token}`, { waitUntil: "load" });
  const loadMs = Date.now() - t0;
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
  checks.push({ id: `${name}-console`, label: `Aucune erreur JavaScript (${name})`, ok: errors.length === 0, severity: "bloquant", info: errors[0] });
  checks.push({ id: `${name}-overflow`, label: `Pas de débordement horizontal (${name})`, ok: !overflow, severity: "majeur" });
  checks.push({ id: `${name}-load`, label: `Chargement < 2 s (${name})`, ok: loadMs < 2000, severity: "mineur", info: `${loadMs} ms` });
  if (name === "mobile") {
    checks.push({ id: "mobile-callbar", label: "Bouton d'appel visible sur mobile", ok: await page.locator(".callbar").isVisible(), severity: "majeur" });
    await page.click("#f button[type=submit]");
    const msg = await page.locator("#f .msg").textContent();
    checks.push({ id: "form-validation", label: "Le formulaire bloque un envoi vide", ok: /obligatoires/.test(msg || ""), severity: "majeur" });
  }
  await page.screenshot({ path: `data/qa-${siteId}-${name}.png`, fullPage: false });
  await page.close();
}
await browser.close();
const r = await fetch(`${app}/api/cron?qa=${siteId}`, {
  method: "POST",
  headers: { Authorization: `Bearer ${process.env.CRON_SECRET}`, "Content-Type": "application/json" },
  body: JSON.stringify({ checks }),
});
console.log(JSON.stringify(checks.map((c) => `${c.ok ? "OK " : "KO "} ${c.label}${c.info ? ` (${c.info})` : ""}`), null, 1));
console.log("Rapport enregistré :", r.status);

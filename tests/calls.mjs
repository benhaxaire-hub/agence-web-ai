// Test de la liste d'appels (/calls) sur une instance lancée, base de test uniquement.
// Usage : APP_URL=http://localhost:3000 ADMIN_TEST_PASSWORD=... node tests/calls.mjs
// Crée un prospect fictif sans téléphone, puis : démo -> numéro trouvé (avec source) -> validation -> SMS -> suivi -> ne plus contacter.
import { chromium } from "playwright";
import assert from "node:assert/strict";

const app = (process.env.APP_URL || "http://localhost:3000").replace(/\/$/, "");
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
const step = (s) => console.log("✓", s);

await page.goto(`${app}/login`);
await page.fill("input[name=password]", process.env.ADMIN_TEST_PASSWORD);
await page.click("button");
await page.waitForURL(`${app}/`);

const name = `TEST APPEL ${Date.now()}`;
await page.goto(`${app}/prospects`);
const add = page.locator("form", { has: page.locator("input[name=name]") });
await add.locator("input[name=name]").fill(name);
await add.locator("select[name=trade]").selectOption("couvreur");
await add.locator("input[name=city]").fill("SAINT-ROMAIN-DE-COLBOSC");
await add.getByRole("button", { name: "Ajouter" }).click();
await page.waitForURL(/\/prospects\/\d+$/);
await page.getByRole("button", { name: "Créer la démo" }).click();
await page.waitForURL(/\/projects\/\d+$/);
await page.getByText(/Rapport qualité : réussi/).waitFor();
step("prospect sans téléphone + démo");

await page.goto(`${app}/calls`);
const card = () => page.locator("section", { hasText: name });
await card().waitFor();
assert.ok(await card().getByText("Couvreur · Saint-Romain-de-Colbosc").isVisible(), "ville en casse normale");
assert.match(await card().locator("p", { hasText: "Bonjour, je suis bien chez" }).innerText(), /Test Appel \d+.*couvreur à Saint-Romain-de-Colbosc.*Formule conseillée : Site one-page 249,00\s€ \+ Maintenance mensuelle 39,00\s€\/mois/s);
assert.match(await card().getByRole("link", { name: "PagesJaunes" }).getAttribute("href"), /pagesjaunes\.fr/);
assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false, "débordement mobile");
step("carte : pitch personnalisé + formule conseillée, recherche du numéro, pas de débordement mobile");

await card().locator("input[name=phone]").fill("02 35 11 22 33");
await card().locator("input[name=source]").fill("PagesJaunes");
await card().getByRole("button", { name: "Enregistrer" }).click();
await card().getByRole("link", { name: /Appeler 02 35 11 22 33/ }).waitFor();
assert.equal(await card().getByRole("link", { name: /Appeler/ }).getAttribute("href"), "tel:0235112233");
assert.ok(await card().getByText("SMS possible après validation").isVisible(), "pas de SMS avant validation");
step("numéro enregistré avec sa source → bouton d'appel");

await card().getByRole("button", { name: "Valider la démo" }).click();
await card().getByRole("link", { name: "SMS avec la démo" }).waitFor();
assert.match(decodeURIComponent(await card().getByRole("link", { name: "SMS avec la démo" }).getAttribute("href")), /^sms:0235112233\?&body=.*\/demo\/[\w-]+/);
step("validation humaine → SMS prérempli avec le lien de démo");

await card().getByRole("button", { name: "Préparer le devis" }).click();
await page.waitForURL(/\/quotes\/\d+$/);
const quote = await page.locator("article").innerText();
assert.match(quote, /Site one-page/);
assert.match(quote, /Maintenance mensuelle/);
assert.match(quote, /TVA non applicable, art\. 293 B du CGI/);
assert.match(quote, /SIRET : à compléter/);
assert.match(quote, /BROUILLON — NON VALABLE/);
step("devis en un clic : formule conseillée, mention de franchise de TVA, brouillon tant que l'entreprise est incomplète");
await page.goto(`${app}/calls`);

await card().getByRole("button", { name: "Appelé" }).click();
await card().getByText("Contacté").waitFor();
await card().getByRole("button", { name: "Ne plus contacter" }).click();
await card().waitFor({ state: "detached" });
step("suivi de l'appel puis « ne plus contacter » → retiré de la liste");

assert.deepEqual(errors, [], `Erreurs JS : ${errors.join(" | ")}`);
await browser.close();
console.log("\nListe d'appels : tous les tests sont passés.");

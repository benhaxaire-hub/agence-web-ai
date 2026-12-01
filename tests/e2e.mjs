// Test de bout en bout du workflow (mobile 390 px) sur une instance lancée.
// Usage : APP_URL=http://localhost:3000 ADMIN_TEST_PASSWORD=... node tests/e2e.mjs
// Crée un prospect fictif « TEST E2E » puis parcourt : démo -> QA -> validation -> e-mail -> devis -> client.
import { chromium } from "playwright";
import assert from "node:assert/strict";

const app = (process.env.APP_URL || "http://localhost:3000").replace(/\/$/, "");
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
const step = (s) => console.log("✓", s);

await page.goto(`${app}/`);
assert.match(page.url(), /\/login$/);
await page.fill("input[name=password]", "mauvais");
await page.click("button");
await page.getByText("Mot de passe incorrect").waitFor();
await page.fill("input[name=password]", process.env.ADMIN_TEST_PASSWORD);
await page.click("button");
await page.waitForURL(`${app}/`);
step("connexion (refus puis succès)");

const name = `TEST E2E ${Date.now()}`;
await page.goto(`${app}/prospects`);
const add = page.locator("form", { has: page.locator("input[name=name]") });
await add.locator("input[name=name]").fill(name);
await add.locator("select[name=trade]").selectOption("plombier");
await add.locator("input[name=city]").fill("Le Havre");
await add.locator("input[name=postcode]").fill("76600");
await add.locator("input[name=phone]").fill("02 35 00 00 00");
await add.locator("input[name=email]").fill("contact@example.com");
await add.getByRole("button", { name: "Ajouter" }).click();
await page.waitForURL(/\/prospects\/\d+$/);
const prospectUrl = page.url();
step("ajout manuel d'un prospect");

await page.getByRole("button", { name: "Créer la démo" }).click();
await page.waitForURL(/\/projects\/\d+$/);
await page.getByText(/Rapport qualité : réussi/).waitFor();
step("démo générée + tests qualité réussis");

const demoHref = await page.getByRole("link", { name: "Ouvrir en plein écran" }).getAttribute("href");
const demo = await browser.newPage({ viewport: { width: 375, height: 740 } });
await demo.goto(`${app}${demoHref}`);
assert.ok(await demo.getByText("non officielle").isVisible());
assert.equal(await demo.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false, "débordement mobile");
await demo.click("#f button[type=submit]");
await demo.getByText("Merci de remplir les champs obligatoires").waitFor();
await demo.fill("input[name=name]", "Client Test");
await demo.fill("input[name=email]", "client@example.com");
await demo.fill("textarea[name=message]", "Fuite sous l'évier");
await demo.click("#f button[type=submit]");
await demo.getByText("bien été envoyée").waitFor();
await demo.close();
step("démo : bandeau, mobile sans débordement, formulaire fonctionnel");

await page.getByRole("button", { name: "Valider la démo (étape 9)" }).click();
await page.getByText("Déclarer publié").waitFor();
step("validation humaine");

await page.goto(`${app}/sales`);
const card = page.locator("li", { hasText: name }).first();
await card.getByRole("button", { name: "Autoriser l'envoi" }).click();
await page.locator("li", { hasText: name }).first().getByRole("link", { name: "Ouvrir dans ma messagerie" }).waitFor();
await page.locator("li", { hasText: name }).first().getByRole("button", { name: "Marquer comme envoyé" }).click();
await page.locator("li", { hasText: name }).first().getByText(/envoyé/).waitFor();
step("e-mail préparé -> autorisé -> envoyé (manuel)");

await page.goto(prospectUrl);
await page.locator("input[name=offer][value=vitrine]").check();
await page.locator("input[name=offer][value=maintenance]").check();
await page.getByRole("button", { name: "Créer le devis (brouillon)" }).click();
await page.waitForURL(/\/quotes\/\d+$/);
await page.getByText("399,00 €").first().waitFor();
await page.getByRole("button", { name: "Accepté par le client" }).click();
await page.getByText("Statut : accepted").waitFor();
step("devis 399 € HT + maintenance -> accepté");

await page.goto(prospectUrl.replace("/prospects/", "/clients/"));
await page.fill("input[name=amount]", "120");
await page.getByRole("button", { name: "Ajouter" }).first().click();
await page.getByText("120,00 €").first().waitFor();
step("fiche client + paiement d'acompte");

await page.goto(`${app}/`);
await page.screenshot({ path: "data/e2e-dashboard.png", fullPage: true });
await page.goto(`${app}/crm`);
await page.screenshot({ path: "data/e2e-crm.png" });
assert.deepEqual(errors, [], `erreurs JS : ${errors.join(" | ")}`);
await browser.close();
console.log("\nTous les tests E2E sont passés.");

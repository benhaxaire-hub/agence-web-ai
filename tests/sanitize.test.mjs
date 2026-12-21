// Tests unitaires purs (aucune instance requise) : node --test tests/sanitize.test.mjs
// Régression tâche #333 : SIRENE renvoie latitude/longitude « [NON-DIFFUSIBLE] » → NaN → libSQL refuse l'écriture.
import { test } from "node:test";
import assert from "node:assert/strict";
import { coord, isNonDiffusible, finiteArgs } from "../src/lib/sanitize.ts";

test("coord : valeurs non numériques → undefined, jamais NaN", () => {
  assert.equal(coord("[NON-DIFFUSIBLE]"), undefined);
  assert.equal(coord(""), undefined);
  assert.equal(coord("  "), undefined);
  assert.equal(coord(undefined), undefined);
  assert.equal(coord(null), undefined);
  assert.equal(coord(Infinity), undefined);
  assert.equal(coord(NaN), undefined);
  assert.equal(coord("43.6047"), 43.6047);
  assert.equal(coord(1.4442), 1.4442);
  assert.equal(coord(0), 0);
});

test("isNonDiffusible : détecte la diffusion partielle SIRENE", () => {
  assert.equal(isNonDiffusible({ nom_complet: "X", siege: { latitude: "[NON-DIFFUSIBLE]" } }), true);
  assert.equal(isNonDiffusible({ nom_complet: "Y", siege: { latitude: "43.6" } }), false);
  assert.equal(isNonDiffusible(undefined), false);
});

test("finiteArgs : NaN/±Infinity → null, le reste inchangé", () => {
  assert.deepEqual(finiteArgs([1, NaN, Infinity, -Infinity, "a", null, 0, 2.5]), [1, null, null, null, "a", null, 0, 2.5]);
});

import { displayName, cityLabel } from "../src/lib/domain.ts";

test("displayName : nom commercial lisible, jamais inventé", () => {
  assert.equal(displayName("SAS ENTREPRISE RITZ"), "Entreprise Ritz");
  assert.equal(displayName("CYRIL SEVENO (CYRIL SEVENO ELECTRICITE)"), "Cyril Seveno Électricité");
  assert.equal(displayName("LE HAVRE RENOVATION (TECHNITOIT)"), "Technitoit");
  assert.equal(displayName("ALL RENOV 76"), "All Renov 76");
  assert.equal(displayName("SARL BTP DE LA COTE"), "BTP de la Cote");
  assert.equal(displayName("Plomberie Dupont"), "Plomberie Dupont");
  assert.equal(displayName("JEAN DUPONT (JEAN DUPONT)"), "Jean Dupont");
  assert.equal(displayName("SAS"), "SAS");
  assert.equal(displayName("LES COMPAGNONS DE L'ENVIRONNEMENT (LCE)"), "LCE");
  assert.equal(displayName("MATER'S GARAGE"), "Mater's Garage");
  assert.equal(displayName("LES PAYSAGES D'ALBATRE"), "Les Paysages d'Albatre");
  assert.equal(displayName("CONTROLE LOCATION (C.L.I.M.M)"), "C.L.I.M.M");
  assert.equal(displayName("NMA BUILDING"), "NMA Building");
  assert.equal(displayName("R&L PAYSAGES"), "R&L Paysages");
  assert.equal(cityLabel("DIVES-SUR-MER"), "Dives-sur-Mer");
});

import { senderName } from "../src/lib/domain.ts";

test("senderName : suffixe EI retiré à l'oral, repli sur le nom de l'agence", () => {
  assert.equal(senderName({ agencyName: "AGENCE", company: { legalName: "Jean DUPONT EI" } }), "Jean DUPONT");
  assert.equal(senderName({ agencyName: "AGENCE", company: { legalName: "Jean DUPONT (EI)" } }), "Jean DUPONT");
  assert.equal(senderName({ agencyName: "AGENCE", company: { legalName: "" } }), "AGENCE");
  assert.equal(senderName({ agencyName: "AGENCE", company: { legalName: "LEI SAS" } }), "LEI SAS");
});

import { recommendedOffers, DEFAULT_SETTINGS } from "../src/lib/domain.ts";

test("recommendedOffers : vitrine si salariés, one-page sinon, maintenance toujours", () => {
  const keys = (b) => recommendedOffers(b, DEFAULT_SETTINGS.offers).map((o) => o.key);
  assert.deepEqual(keys("03"), ["vitrine", "maintenance"]);
  assert.deepEqual(keys("00"), ["onepage", "maintenance"]);
  assert.deepEqual(keys(null), ["onepage", "maintenance"]);
  assert.deepEqual(keys("NN"), ["onepage", "maintenance"]);
});

import { inCity } from "../src/lib/domain.ts";

test("inCity : prépositions contractées", () => {
  assert.equal(inCity("Le Havre"), "au Havre");
  assert.equal(inCity("Les Andelys"), "aux Andelys");
  assert.equal(inCity("Deauville"), "à Deauville");
  assert.equal(inCity("La Rivière-Saint-Sauveur"), "à La Rivière-Saint-Sauveur");
  assert.equal(inCity(""), "");
});

import { emailsInHtml } from "../src/lib/sanitize.ts";

test("emailsInHtml : adresses publiées, sans faux positifs", () => {
  const html = `<a href="mailto:Contact@Plomberie-Dupont.fr">Écrire</a> devis&#64;dupont.fr logo@2x.png
    <img src="a@2x.jpg"> votre@email.fr x@sentry.io.example user@example.com info@sentry.wixpress.com`;
  assert.deepEqual(emailsInHtml(html), ["contact@plomberie-dupont.fr", "devis@dupont.fr"]);
});

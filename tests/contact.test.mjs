import { test } from "node:test";
import assert from "node:assert/strict";
import { ownDomain, ownWebsite, outreachState, pickRge } from "../src/lib/contact.ts";

test("ownDomain : domaine propre seulement", () => {
  assert.equal(ownDomain("contact@lb-bois.fr"), "lb-bois.fr");
  for (const e of ["a@orange.fr", "a@gmail.com", "a@yahoo.fr", "x", null]) assert.equal(ownDomain(e), null);
});
test("ownWebsite : écarte annuaires et adresses mal formées", () => {
  assert.equal(ownWebsite("http://cauxfermetures.com"), "http://cauxfermetures.com/");
  for (const u of ["https://www.qualit-enr.org/entreprises/x", "http://www.ouvertures.com/expert/x", "http://pivet.couverture", "", null]) assert.equal(ownWebsite(u), null);
});
test("outreachState : jamais « pas de site » sans vérification", () => {
  assert.equal(outreachState({ email: "a@orange.fr" }), "ok");
  assert.equal(outreachState({ email: "a@boite.fr" }), "audit");
  assert.equal(outreachState({ email: "a@boite.fr", web_audit: '{"error":"injoignable","score":0}' }), "ok");
  assert.equal(outreachState({ email: "a@orange.fr", website: "https://x.fr" }), "audit");
  assert.equal(outreachState({ email: "a@orange.fr", website: "https://x.fr", web_audit: '{"score":60}' }), "ok");
  assert.equal(outreachState({ email: "a@orange.fr", website: "https://x.fr", web_audit: '{"score":92}' }), "exclu");
  assert.equal(outreachState({ email: "a@orange.fr", website: "https://x.fr", web_audit: '{"score":0,"error":"403"}' }), "exclu");
  assert.equal(outreachState({ email: "a@orange.fr", website: "https://x.fr", web_audit: '{"score":40,"checks":[{"label":"Réponse HTTP 200","ok":false}]}' }), "exclu");
});
test("pickRge : même établissement, sinon même SIREN en Normandie, jamais un groupe", () => {
  const p = { siren: "123456789", siret: "12345678900010", staff_band: "03" };
  const l = (siret, code_postal, email = "a@b.fr") => ({ siret, code_postal, email });
  assert.equal(pickRge(p, [l("12345678900020", "14000"), l("12345678900010", "76600")]).siret, "12345678900010");
  assert.equal(pickRge(p, [l("12345678900020", "27500")]).siret, "12345678900020");
  assert.equal(pickRge(p, [l("12345678900020", "93230")]), null);
  assert.equal(pickRge(p, [l("99999999900010", "76600")]), null);
  assert.equal(pickRge(p, [l("12345678900010", "76600", "x@faute.fr"), l("12345678900010", "76600"), l("12345678900010", "76600")]).email, "a@b.fr");
  assert.equal(pickRge({ ...p, staff_band: "51" }, [l("12345678900010", "76600")]), null);
});

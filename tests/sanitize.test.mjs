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

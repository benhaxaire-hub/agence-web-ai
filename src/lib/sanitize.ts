// Garde-fous purs (sans I/O) sur les données externes et les paramètres SQL. Testés dans tests/sanitize.test.mjs.

/** Coordonnée externe (SIRENE, OSM) → nombre fini, sinon `undefined` (ex. « [NON-DIFFUSIBLE] », chaîne vide). */
export function coord(v: string | number | null | undefined): number | undefined {
  const n = typeof v === "number" ? v : typeof v === "string" && v.trim() ? Number(v) : NaN;
  return Number.isFinite(n) ? n : undefined;
}

/** Fiche dont l'entrepreneur a demandé la diffusion partielle (adresse/coordonnées masquées) : à ignorer. */
export function isNonDiffusible(record: unknown): boolean {
  return JSON.stringify(record ?? null).includes("NON-DIFFUSIBLE");
}

/** libSQL refuse NaN/±Infinity (« Only finite numbers… ») : un nombre non fini devient NULL. */
export function finiteArgs<T>(args: T[]): (T | null)[] {
  return args.map((a) => (typeof a === "number" && !Number.isFinite(a) ? null : a));
}

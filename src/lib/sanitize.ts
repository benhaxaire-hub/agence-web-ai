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

/**
 * Adresses e-mail publiées sur une page web par l'entreprise elle-même (liens mailto: et texte).
 * Exclut les faux positifs courants (images @2x, domaines techniques, exemples).
 */
export function emailsInHtml(html: string): string[] {
  const found = new Set<string>();
  const decoded = html.replace(/&#64;|&#x40;|\[at\]|\(at\)/gi, "@");
  for (const m of decoded.matchAll(/(?:mailto:)?([A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,24})/gi)) {
    const e = m[1].toLowerCase().replace(/\.+$/, "");
    if (/\.(png|jpe?g|gif|webp|svg|css|js)$/.test(e)) continue;
    if (/@(example|exemple|domain|domaine|sentry|wixpress|sentry-next|email)\./.test(e)) continue;
    if (/^(nom|name|votre|your|email|user|exemple|example)@/.test(e)) continue;
    found.add(e);
  }
  return [...found];
}

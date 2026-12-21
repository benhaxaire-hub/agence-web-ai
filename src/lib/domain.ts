// Référentiels métier (pur, sans I/O) : utilisable côté serveur et client.

export const STAGES = [
  ["new", "Nouveau prospect"],
  ["to_verify", "À vérifier"],
  ["qualified", "Qualifié"],
  ["demo", "Démo créée"],
  ["to_contact", "À contacter"],
  ["contacted", "Contacté"],
  ["replied", "Réponse reçue"],
  ["quote_sent", "Devis envoyé"],
  ["negotiation", "Négociation"],
  ["signed", "Client signé"],
  ["refused", "Refusé"],
  ["follow_up", "À relancer"],
] as const;
export type Stage = (typeof STAGES)[number][0];
export const stageLabel = (s: string) => STAGES.find(([k]) => k === s)?.[1] ?? s;

export interface Trade {
  key: string;
  label: string;
  /** Codes NAF (API Recherche d'entreprises / SIRENE). */
  naf: string[];
  /** Tags OpenStreetMap (Overpass) au format clé=valeur. */
  osm: string[];
  /** Prestations typiques : affichées dans les démos comme « à confirmer ». */
  services: string[];
}

export const TRADES: Trade[] = [
  { key: "plombier", label: "Plombier", naf: ["43.22A"], osm: ["craft=plumber"], services: ["Dépannage et recherche de fuite", "Installation sanitaire", "Chauffe-eau et ballon", "Rénovation de salle de bain"] },
  { key: "electricien", label: "Électricien", naf: ["43.21A"], osm: ["craft=electrician"], services: ["Dépannage électrique", "Mise aux normes", "Installation et rénovation", "Éclairage intérieur et extérieur"] },
  { key: "couvreur", label: "Couvreur", naf: ["43.91B"], osm: ["craft=roofer"], services: ["Réparation de toiture", "Remplacement de couverture", "Zinguerie et gouttières", "Démoussage et entretien"] },
  { key: "menuisier", label: "Menuisier", naf: ["43.32A", "16.23Z"], osm: ["craft=carpenter", "craft=joiner"], services: ["Fenêtres et portes", "Agencement sur mesure", "Escaliers", "Volets"] },
  { key: "peintre", label: "Peintre", naf: ["43.34Z"], osm: ["craft=painter"], services: ["Peinture intérieure", "Ravalement de façade", "Revêtements muraux", "Préparation des supports"] },
  { key: "macon", label: "Maçon", naf: ["43.99C"], osm: ["craft=builder", "craft=stonemason"], services: ["Maçonnerie générale", "Extension", "Dalles et fondations", "Murs et clôtures"] },
  { key: "paysagiste", label: "Paysagiste", naf: ["81.30Z"], osm: ["craft=gardener", "craft=landscaper"], services: ["Création de jardin", "Entretien d'espaces verts", "Taille et élagage", "Clôtures et terrasses"] },
  { key: "nettoyage", label: "Entreprise de nettoyage", naf: ["81.21Z", "81.22Z"], osm: ["craft=cleaning", "shop=dry_cleaning"], services: ["Nettoyage de bureaux", "Fin de chantier", "Vitrerie", "Entretien régulier"] },
  { key: "garage", label: "Garage automobile", naf: ["45.20A"], osm: ["shop=car_repair"], services: ["Entretien et révision", "Diagnostic", "Freinage et pneus", "Préparation au contrôle technique"] },
  { key: "renovation", label: "Rénovation", naf: ["43.39Z", "43.31Z", "41.20A"], osm: ["craft=plasterer", "craft=tiler"], services: ["Rénovation intérieure", "Plâtrerie et isolation", "Carrelage", "Aménagement de combles"] },
];
export const tradeByKey = (k: string | null | undefined) => TRADES.find((t) => t.key === k);
export const tradeByNaf = (naf: string | null | undefined) =>
  naf ? TRADES.find((t) => t.naf.includes(naf)) : undefined;

export interface Offer {
  key: string;
  label: string;
  price: number;
  recurring?: boolean;
}

export interface Settings {
  agencyName: string;
  base: { city: string; lat: number; lon: number; radiusKm: number };
  trades: string[];
  offers: Offer[];
  company: {
    legalName: string;
    status: string; // ex : micro-entreprise, SASU…
    siren: string; // connu dès l'immatriculation ; SIRET = SIREN + NIC de l'établissement
    siret: string;
    address: string;
    email: string;
    phone: string;
    vatMode: "franchise" | "normal";
    vatRate: number;
    legalMentions: string; // mentions obligatoires saisies par l'utilisateur (jamais générées)
  };
  agents: Record<string, { paused: boolean; dailyLimit: number }>;
  ai: { enabled: boolean; monthlyBudgetUsd: number; simpleModel: string; complexModel: string };
  automation: { maxTasksPerRun: number; autoQaAfterGenerate: boolean; prospectsPerSearch: number };
  timezone: string;
  currency: string;
}

export const AGENTS = [
  ["prospector", "Prospecteur", "Recherche, vérification et scoring des entreprises"],
  ["designer", "Designer", "Identité visuelle et choix du template par métier"],
  ["developer", "Développeur", "Génération des sites (moteur de templates)"],
  ["qa", "Contrôleur qualité", "Tests SEO, accessibilité, liens, formulaires, mobile"],
  ["sales", "Commercial", "E-mails, devis, relances, suivi CRM"],
] as const;

export const DEFAULT_SETTINGS: Settings = {
  agencyName: "AGENCE WEB AI",
  base: { city: "Le Havre", lat: 49.4944, lon: 0.1079, radiusKm: 30 },
  trades: TRADES.map((t) => t.key),
  offers: [
    { key: "onepage", label: "Site one-page", price: 249 },
    { key: "vitrine", label: "Site vitrine", price: 399 },
    { key: "pro", label: "Site professionnel", price: 499 },
    { key: "avance", label: "Site avancé", price: 649 },
    { key: "maintenance", label: "Maintenance mensuelle", price: 39, recurring: true },
  ],
  company: {
    legalName: "",
    status: "",
    siren: "",
    siret: "",
    address: "",
    email: "",
    phone: "",
    vatMode: "franchise",
    vatRate: 20,
    legalMentions: "",
  },
  agents: Object.fromEntries(AGENTS.map(([k]) => [k, { paused: false, dailyLimit: 200 }])),
  ai: { enabled: false, monthlyBudgetUsd: 5, simpleModel: "claude-haiku-5-5", complexModel: "claude-opus-5-5" },
  automation: { maxTasksPerRun: 10, autoQaAfterGenerate: true, prospectsPerSearch: 25 },
  timezone: "Europe/Paris",
  currency: "EUR",
};

export const eur = (n: number) =>
  new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" }).format(n);

export function slugify(s: string) {
  return s
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
}

const SMALL_WORDS = new Set(["le", "la", "les", "de", "du", "des", "sur", "sous", "en", "et", "aux", "au", "lès", "l", "d"]);

/** « SAINT-ROMAIN-DE-COLBOSC » (SIRENE, en capitales) → « Saint-Romain-de-Colbosc ». */
export function cityLabel(city: string | null | undefined): string {
  if (!city) return "";
  let first = true;
  return city
    .toLowerCase()
    .split(/([\s\-'’]+)/)
    .map((part) => {
      if (!part || /^[\s\-'’]+$/.test(part)) return part;
      const out = !first && SMALL_WORDS.has(part) ? part : part.charAt(0).toUpperCase() + part.slice(1);
      first = false;
      return out;
    })
    .join("");
}

/** « MOREL CONSTRUCTION (MOREL CONSTRUCTION) » → « MOREL CONSTRUCTION » (enseigne identique à la dénomination). */
const LEGAL_FORM = /^(SARL|SAS|SASU|EURL|EIRL|EI|SA|SNC|SCOP|ETS|ETABLISSEMENTS?)\.?\s+/i;
// Mots courants des noms SIRENE (écrits sans accents en majuscules) : on rétablit l'accent à l'affichage.
const ACCENTED: Record<string, string> = {
  electricite: "électricité", electricien: "électricien", electrique: "électrique", renovation: "rénovation",
  renovations: "rénovations", batiment: "bâtiment", batiments: "bâtiments", decoration: "décoration",
  ebenisterie: "ébénisterie", etancheite: "étanchéité", energie: "énergie", energies: "énergies",
  energetique: "énergétique", depannage: "dépannage", securite: "sécurité", proprete: "propreté",
  creation: "création", creations: "créations", interieur: "intérieur", interieurs: "intérieurs",
  exterieur: "extérieur", amenagement: "aménagement", amenagements: "aménagements", elagage: "élagage",
  metallerie: "métallerie", facade: "façade", facades: "façades", general: "général", generale: "générale",
  generales: "générales", menage: "ménage", mecanique: "mécanique", freres: "frères", pere: "père",
  reparation: "réparation", reparations: "réparations", equipement: "équipement", equipements: "équipements",
  ecologique: "écologique", maconnerie: "maçonnerie", macon: "maçon", platrerie: "plâtrerie", chaumiere: "chaumière",
};
const COMMON_SHORT = new Set([
  "all", "bat", "pro", "eco", "art", "top", "sol", "net", "mer", "bel", "bon", "max",
  "le", "la", "les", "de", "du", "des", "et", "aux", "au", "ta", "ma", "mon", "ton", "sa", "son", "sur",
]);

/** Mise en forme d'un mot écrit tout en majuscules (sigles conservés : BTP, NMA, C.L.I.M.M, 2EIS…). */
function wordCase(w: string, first: boolean, afterApostrophe: boolean, elided: boolean): string {
  if (!/[A-Z]/.test(w) || /[a-z]/.test(w)) return w;
  const low = w.toLowerCase();
  if (afterApostrophe && w.length === 1) return low; // MATER'S → Mater's
  if (!first && SMALL_WORDS.has(low) && (w.length > 1 || elided)) return low; // de la, d'Albâtre
  if (/[.\d]/.test(w) || (w.length <= 3 && !COMMON_SHORT.has(low)) || !/[AEIOUY]/.test(w)) return w;
  const base = ACCENTED[low] ?? low;
  return base.charAt(0).toUpperCase() + base.slice(1);
}

/**
 * Nom commercial lisible à partir du nom SIRENE (affichage seulement ; le nom légal reste en base) :
 * enseigne entre parenthèses préférée, forme juridique en tête retirée, MAJUSCULES mises en casse normale.
 */
export function displayName(name: string): string {
  const raw = name.trim();
  const m = raw.match(/^(.*?)\s*\((.*)\)\s*$/);
  let n = m ? (m[2].trim() || m[1].trim()) : raw;
  const stripped = n.replace(LEGAL_FORM, "").trim();
  if (stripped) n = stripped;
  if (/[a-z]/.test(n) || LEGAL_FORM.test(`${n} `)) return n; // casse déjà choisie par l'entreprise / forme seule
  let first = true;
  const parts = n.split(/([\s\-'’&/]+)/);
  return parts
    .map((part, i) => {
      if (!part || /^[\s\-'’&/]+$/.test(part)) return part;
      const out = wordCase(part, first, i > 0 && /['’]$/.test(parts[i - 1]), /^['’]/.test(parts[i + 1] ?? ""));
      first = false;
      return out;
    })
    .join("");
}

/** Clé de dédoublonnage : SIREN si connu, sinon nom normalisé + code postal. */
export function dedupeKey(p: { siren?: string | null; name: string; postcode?: string | null }) {
  if (p.siren) return `siren:${p.siren}`;
  return `name:${slugify(p.name)}:${p.postcode ?? ""}`;
}

/** Distance en km (haversine). */
export function distanceKm(a: { lat: number; lon: number }, b: { lat: number; lon: number }) {
  const R = 6371;
  const dLat = ((b.lat - a.lat) * Math.PI) / 180;
  const dLon = ((b.lon - a.lon) * Math.PI) / 180;
  const h =
    Math.sin(dLat / 2) ** 2 +
    Math.cos((a.lat * Math.PI) / 180) * Math.cos((b.lat * Math.PI) / 180) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

export const SITE_STATUS: Record<string, [string, "ok" | "warn" | "bad" | "brand"]> = {
  draft: ["Brouillon", "brand"],
  qa_failed: ["Tests échoués", "bad"],
  qa_passed: ["À valider", "warn"],
  approved: ["Validé", "ok"],
  published: ["Publié", "ok"],
};

// ---------- Micro-entreprise : périodes de déclaration du chiffre d'affaires (URSSAF) ----------
export type DeclarationFrequency = "monthly" | "quarterly";
export interface DeclPeriod { start: string; end: string; label: string; due: string }

const iso = (d: Date) => d.toISOString().slice(0, 10);
const MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"];

/** Période contenant `today` et période précédente. Échéance : dernier jour du mois qui suit la fin de période. */
export function declarationPeriods(today: Date, freq: DeclarationFrequency): { current: DeclPeriod; previous: DeclPeriod } {
  const size = freq === "monthly" ? 1 : 3;
  const y = today.getUTCFullYear();
  const startMonth = Math.floor(today.getUTCMonth() / size) * size;
  const period = (sm: number): DeclPeriod => {
    const start = new Date(Date.UTC(y, sm, 1));
    const end = new Date(Date.UTC(start.getUTCFullYear(), start.getUTCMonth() + size, 0));
    const due = new Date(Date.UTC(end.getUTCFullYear(), end.getUTCMonth() + 2, 0));
    const label = freq === "monthly"
      ? `${MONTHS[start.getUTCMonth()]} ${start.getUTCFullYear()}`
      : `${Math.floor(start.getUTCMonth() / 3) + 1}${start.getUTCMonth() === 0 ? "er" : "e"} trimestre ${start.getUTCFullYear()}`;
    return { start: iso(start), end: iso(end), label, due: iso(due) };
  };
  return { current: period(startMonth), previous: period(startMonth - size) };
}

/** Étapes administratives d'une micro-entreprise de prestations de services (cochées à la main). */
export const ADMIN_STEPS: [key: string, label: string, help: string][] = [
  ["declared", "Déclaration de création faite", "Guichet unique : formalites.entreprise.gouv.fr"],
  ["siret", "SIRET reçu", "Courrier ou e-mail de l'INSEE ; vérifiable sur annuaire-entreprises.data.gouv.fr"],
  ["urssaf", "Espace URSSAF activé", "autoentrepreneur.urssaf.fr : c'est là que se déclare le chiffre d'affaires"],
  ["impots", "Espace professionnel impots.gouv.fr créé", "Utile pour la CFE (exonérée l'année de création)"],
  ["settings", "Paramètres de l'agence remplis", "Nom, SIRET, adresse, téléphone, e-mail : apparaissent sur devis et e-mails"],
  ["legal", "Mentions légales et CGV relues", "À valider soi-même ou avec un professionnel : l'outil ne les rédige pas"],
  ["bank", "Compte bancaire pour l'activité", "Dédié obligatoire si le CA dépasse 10 000 € deux années civiles de suite"],
  ["insurance", "Assurance RC Pro", "Non obligatoire pour cette activité, recommandée"],
];

/** Mention imposée par le régime de franchise en base de TVA (art. 293 B du CGI). */
export const VAT_FRANCHISE_MENTION = "TVA non applicable, art. 293 B du CGI";

/** Nom à l'oral et en signature : dénomination sans le suffixe « EI » (gardé sur devis et factures). */
export function senderName(s: Pick<Settings, "agencyName" | "company">): string {
  return (s.company.legalName || "").replace(/\s*\(?\b(EI|EIRL)\)?\s*$/i, "").trim() || s.agencyName;
}

/**
 * Formule conseillée pour l'appel (règle fixe, modifiable) : entreprise avec salariés (tranche SIRENE ≥ 01)
 * → site vitrine ; sinon → one-page. La maintenance mensuelle est toujours proposée en complément.
 */
export function recommendedOffers(staffBand: string | null | undefined, offers: Offer[]): Offer[] {
  const employs = !!staffBand && /^\d\d$/.test(staffBand) && staffBand !== "00";
  const main = offers.find((o) => o.key === (employs ? "vitrine" : "onepage")) ?? offers.find((o) => !o.recurring);
  return [main, offers.find((o) => o.recurring)].filter((o): o is Offer => !!o);
}

/** « à Rouen », « au Havre », « aux Andelys » (préposition contractée devant Le / Les). */
export function inCity(city: string | null | undefined): string {
  if (!city) return "";
  if (/^Le\s/.test(city)) return `au ${city.slice(3)}`;
  if (/^Les\s/.test(city)) return `aux ${city.slice(4)}`;
  return `à ${city}`;
}

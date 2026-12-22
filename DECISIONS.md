# Décisions techniques

| # | Décision | Pourquoi | Alternatives écartées |
|---|---|---|---|
| D1 | **Next.js 16 (App Router) + TypeScript + Tailwind 4**, un seul projet | UI mobile + API + server actions dans une seule app ; maintenu, typé | SPA + API séparée (2 projets), Remix |
| D2 | ~~SQLite intégré (`node:sqlite`)~~ remplacé par D16 — | 0 dépendance, 0 service, 0 € ; sauvegarde = copie d'un fichier ; suffisant pour 1 utilisateur et des dizaines de milliers de prospects | Supabase/Postgres (compte + réseau + coût dès que ça grossit) — prévu en migration si multi-utilisateur |
| D3 | **Auth mono-utilisateur maison** (scrypt + cookie HMAC, 30 lignes) | Un seul compte ; pas de fournisseur externe | Auth.js / Supabase Auth (surdimensionnés) |
| D4 | **Agents = modules TypeScript déterministes + file SQLite** | Prospection, design, génération, QA sont des règles : l'IA n'apporterait que du coût et de l'aléa | Framework multi-agents LLM (LangGraph, CrewAI…) : tokens × N, non reproductible |
| D5 | **IA limitée à la personnalisation des e-mails**, modèle économique (`claude-haiku-5-5`), effort bas, cache par empreinte, budget mensuel bloquant | Seul endroit où le style naturel a de la valeur | IA pour générer les sites (risque d'inventer des faits) |
| D6 | **Sites = HTML statique autonome** (CSS/JS inline, polices système, pas de CDN) | < 30 Ko, chargement instantané, RGPD (pas de Google Fonts), déployable partout | Un projet Next.js par client (lourd à maintenir) |
| D7 | **Sources de prospection : API Recherche d'entreprises (SIRENE) + OpenStreetMap** | Gratuites, sans clé, licences ouvertes, légales | Scraping Google Maps/Pages Jaunes (CGU, risque juridique), Google Places API (payant) |
| D8 | **« Pas de site trouvé » ≠ « pas de site »** : statut `unknown`, vérification humaine | Ne pas affirmer un fait non vérifié | — |
| D9 | **Envoi d'e-mail via `mailto:` après autorisation** | Aucun envoi automatique possible ; envoi depuis la vraie boîte de l'utilisateur (délivrabilité) | SMTP intégré (prévu en option, toujours soumis à autorisation) |
| D10 | **Devis PDF via impression navigateur** | 0 dépendance, fonctionne sur téléphone | pdf-lib / Puppeteer côté serveur |
| D11 | **PWA sans service worker** | Installable sur l'écran d'accueil ; l'app a besoin du serveur, le hors-ligne n'apporterait rien | Workbox |
| D12 | **Tests : Playwright** (E2E + QA navigateur des démos) | Déjà présent dans l'environnement, couvre mobile/desktop | Cypress |
| D13 | `cacheComponents` désactivé | App d'admin 100 % dynamique (SQLite synchrone + session) | — |
| D14 | Hébergement cible : **serveur Node avec disque persistant** | SQLite nécessite un disque ; Vercel (serverless) ne convient qu'après migration Postgres | Vercel dès maintenant |
| D15 | **Railway** : service web unique + volume `/data` + service cron `worker:once` | Disque persistant, déploiement depuis GitHub, cron natif ; 1 instance (SQLite) | Vercel (serverless, pas de disque), VPS (administration système) |
| D16 | **libSQL (`@libsql/client`)** : même SQL, fichier local OU base Turso distante ; couche `db.ts` asynchrone | Permet l'hébergement 100 % gratuit (Render n'a pas de disque permanent en gratuit) sans changer les requêtes ; transactions → `batch()` | Postgres Neon/Supabase (réécriture SQL), Oracle Always Free (carte bancaire, administration, risque de récupération des VM inactives), Koyeb Free (pas de volume) |
| D17 | **Render Free + Turso Free + GitHub Actions (cron horaire)** | 0 €/mois ; veille après 15 min acceptée pour un outil interne | Railway (payant), Fly.io (plus de gratuité pour les nouveaux comptes, selon sources contradictoires) |
| D18 | **Netlify Free + Turso** remplace Render comme cible gratuite | Usage commercial autorisé, pas de veille d'1 min, import GitHub sans clé API ; client libSQL « web » (sans binaire natif) | Render (veille, l'utilisateur n'a pas de clé), Koyeb (carte bancaire exigée depuis 2026) |
| D19 | **Secrets dérivés** (HMAC du jeton de base) si `SESSION_SECRET`/`CRON_SECRET` absents ; `APP_URL` lu depuis `URL` (Netlify) | 3 variables à saisir au lieu de 6 ; secrets propres à l'installation | Saisie manuelle de secrets aléatoires |
| D20 | **Budget temps serverless** (7 s par exécution de file, délais réseau ≤ 6 s) + fonction planifiée Netlify toutes les 15 min | Limite ~10 s des fonctions gratuites | Fonctions d'arrière-plan (payantes) |

## 2026-12-20 — Liens absolus réécrits à l'affichage
Les démos et brouillons d'e-mails peuvent être générés ailleurs qu'en production (poste local, nuit de travail autonome). Plutôt que de stocker un gabarit, on réécrit à l'affichage `…/demo/<jeton>` et `…/api/contact/<jeton>` vers l'adresse publique actuelle (`rebaseAppUrls`, lien relatif dans `/demo/[token]` pour respecter la CSP `form-action 'self'`). Compatible avec les données déjà en base.


## 2026-12-21 — File serverless : échéance unique et reprise
Limite Netlify gratuite : 10 s par requête. `runQueue` fixe une échéance (7 s) ; chaque `fetch` prend un délai ≤ temps restant ; les tâches à appels externes (recherche, génération, audit d'un site) ne démarrent qu'en tête d'exécution ; une recherche s'interrompt avant l'échéance et se met en file avec `offset` (chaîne bornée : l'offset croît jusqu'au nombre de candidats). Écarté : fonctions d'arrière-plan (payantes), baisser la limite de recherche (perd des prospects).
Toute écriture SQL convertit NaN/±Infinity en NULL (`finiteArgs`) : une donnée externe invalide ne doit jamais faire échouer une tâche entière.

## 2026-12-21 — Envoi automatique des e-mails de prospection (autorisation permanente de l'utilisateur)
L'utilisateur a demandé l'envoi automatique, sans validation au cas par cas. Mise en œuvre : `scripts/outbox.mjs` (sans dépendance, API HTTP libSQL) désigne les e-mails à envoyer ; une tâche planifiée Claude (jours ouvrés, matin) les envoie depuis Gmail puis les enregistre (`sent`), et traite les réponses (STOP → `opt_out`, réponse → `replied`).
Garde-fous : adresse publique avec source (jamais devinée), `opt_out` respecté, démo publique joignable (HTTP 200) sinon rien n'est envoyé, 20 envois/jour, 1 premier contact + 1 relance à J+7, plus rien après une réponse. Les réponses des prospects ne reçoivent qu'un brouillon : l'utilisateur répond lui-même.
Adresses : OSM (`email`, `contact:email`), site de l'entreprise (`emailsInHtml` à l'audit), saisie manuelle sur la fiche prospect.

## 2026-12-22 — Adresses e-mail : annuaire public RGE (ADEME)
- `scripts/outbox.mjs enrich` (aussi au début de `due`) rapproche les prospects sans e-mail par SIRET, sinon SIREN en Normandie ; source enregistrée. Pas de groupe (≥ 50 salariés), aucune adresse devinée.
- `src/lib/contact.ts` (`outreachState`) : une entreprise qui a, ou pourrait avoir, un site est d'abord auditée. Site correct (≥ 75) ou impossible à consulter → pas d'e-mail automatique. On n'écrit jamais « pas de site » sans l'avoir vérifié.
- L'orchestrateur (`advance`) enchaîne seul audit → démo → QA → brouillon pour les prospects joignables ; l'envoi reste réservé à `outbox.mjs`.
- Le pied de l'e-mail indique la source de l'adresse. Les tâches `:outbox:` passent en priorité dans la file.

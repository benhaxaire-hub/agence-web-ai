# État du projet — 2026-12-21

## Phases
| Phase | État |
|---|---|
| 1 Audit | ✅ `TOOLS_AUDIT.md`, `DECISIONS.md` |
| 2 Installation | ✅ Next.js 16 + TS + Tailwind 4, `.env.example`, git |
| 3 Socle | ✅ auth, SQLite, journal d'activité, UI mobile + PWA |
| 4 CRM & prospection | ✅ SIRENE testé en réel (25 résultats plombiers Le Havre) · ⚠️ OSM non testé (réseau du conteneur) |
| 5 Moteur de sites | ✅ 3 templates × 10 métiers, versions, export HTML |
| 6 Agents | ✅ orchestrateur + 5 agents (déterministes, IA optionnelle pour e-mails) |
| 7 Commercial & clients | ✅ e-mails (autorisation + mailto), devis imprimables PDF, paiements, maintenance |
| 8 Tests & déploiement | ✅ build, typecheck, lint, E2E · ✅ base Turso `agence` créée (Francfort, vide) · ✅ config Netlify · ⏳ import Netlify par l'utilisateur |

## Vérifié le 2026-12-01
- `npm run build` OK, `tsc` OK, `eslint` 0 avertissement.
- `tests/e2e.mjs` : connexion → prospect → démo → QA → validation → e-mail → devis → client/paiement : OK.
- `scripts/qa-browser.mjs` : 8/8 contrôles (mobile 375 px + desktop).
- Recherche réelle SIRENE : 23 prospects créés, dédoublonnage OK.

- Simulation Railway : PORT imposé + base neuve sur volume + `/api/health` OK + worker `--once` OK + `/api/cron` sans secret → 401.
- Migration libSQL (async) : E2E 8/8 OK en mode fichier, suppression OK, lint « promesses oubliées » OK. 
- **Turso réel testé** : E2E 8/8 contre `agence-benhxr` avec secrets dérivés (sans SESSION_SECRET/CRON_SECRET/APP_URL) ; données de test effacées ensuite.
- Code sur GitHub : `benhaxaire-hub/agence-web-ai` (branche `main`, dépôt public → à passer en privé).

## Nuit du 2026-12-20 (travail autonome, rien envoyé, rien dépensé)
- Base Turso `agence` remplie en réel : 219 prospects SIRENE (10 métiers, rayon 30 km du Havre), 24 démos générées (v2) et toutes `qa_passed` (score QA 83–94).
- 219/219 audits terminés (les 29 derniers le 2026-12-21, après remise à zéro du quota journalier). File vide.
- Aucun prospect n'atteint 55 (seuil « qualifié ») : sans OSM, pas de téléphone/site → max 53. Cibles choisies à la main : PME locales récentes ou avec salariés, hors grands groupes/franchises.
- Correctifs : liens démo/formulaire réécrits vers l'adresse publique (`rebaseAppUrls`) ; villes SIRENE en casse normale, enseigne dupliquée retirée (`cityLabel`, `displayName`).
- 2026-12-21 : page **À appeler** (`/calls`) : recherche du numéro (PagesJaunes/Maps), enregistrement avec source, appel `tel:`, SMS prérempli (seulement après validation de la démo), suivi et `opt_out`. Test `tests/calls.mjs` 5/5 + E2E 8/8 sur base locale.
- 2026-12-21 : prospection élargie (100/métier) → 826 prospects ; correctif SIRENE : fiches en diffusion partielle (`[NON-DIFFUSIBLE]`) ignorées (faisait échouer l'insertion : coordonnées NaN) ; 40 démos supplémentaires → 64 démos `qa_passed` au total. Relance « nettoyage » et 440 audits en file (quota du jour atteint).
- 2026-12-21 : page **Mon entreprise** (`/entreprise`) : CA encaissé par période URSSAF (mensuelle/trimestrielle) + échéance, étapes de démarrage cochables, identité. Icônes PNG → appli installable sur PC (Chrome/Edge, 0 erreur d'installabilité).
- 2026-12-21 : **Cockpit** (`cockpit/index.html`), application Claude privée et installable sur PC : tableau de bord, liste d'appels, micro-entreprise (encaissements, échéances URSSAF, démarches), Gmail (lecture), assistant Claude intégré. Données = copie de Turso (64 démos, 826 prospects) écrite dans la base de l'artefact ; resynchronisation manuelle.
- 2026-12-21 — **Production Netlify** (`agence-web-ai.netlify.app`, branche `main`). Correctifs :
  - tâche #333 (« Only finite numbers ») : cause = coordonnées SIRENE `[NON-DIFFUSIBLE]` → NaN ; fiches ignorées + garde-fou `finiteArgs` sur toutes les écritures (`db.ts`) ; test `tests/sanitize.test.mjs` (`npm test`).
  - file serverless : échéance globale (`setDeadline`/`msLeft`) appliquée aux appels réseau ; tâches réseau seulement en début d'exécution ; recherche reprenable (`offset`). Mesuré en mode NETLIFY : recherche 100 → 6,2 s puis suite ; 10 audits ≈ 20 ms en local. 440 audits en file = audits sans site (base seule).
  - **401 sur tout le site, manifeste compris** : ce n'est pas le code (aucun middleware), c'est la protection d'accès Netlify (« Login Redirect » vers app.netlify.com/edge-access). Elle bloque aussi `/api/cron` (fonction planifiée) et les liens `/demo/…` envoyés aux prospects → à désactiver par l'utilisateur dans Netlify.
- 2026-12-21 — **Préparation de la vente** (voir `PLAN_ARGENT.md`) :
  - 64 démos vérifiées au navigateur (390 et 1280 px) : 0 erreur JS, 0 débordement, 0 image cassée, 0 texte « undefined/NaN » ;
  - démos régénérées (jetons inchangés) avec noms lisibles (`displayName`) et villes en casse normale, puis 64/64 `qa_passed` ;
  - fiche d'appel par démo (`/calls`) : pitch personnalisé, formule conseillée, bouton « Préparer le devis » ;
  - 64 e-mails de présentation en brouillon (aucun envoi) ;
  - entreprise saisie en base (nom légal EI, statut, SIREN, franchise de TVA) ; devis avec « TVA non applicable, art. 293 B du CGI », « SIRET : à compléter ».
  Restent à fournir par l'utilisateur : adresse, téléphone, e-mail, SIRET.
- 2026-12-21 — **Envoi automatique** (autorisation de l'utilisateur) : `scripts/outbox.mjs` + tâche planifiée Claude (Gmail), garde-fous dans `DECISIONS.md`. Aucun envoi à ce jour : 0 prospect avec adresse e-mail (SIRENE n'en publie pas ; recherche web sur 4 entreprises : rien) et démos encore en 401 (protection Netlify). Adresses désormais relevées sur les sites des entreprises à l'audit.
- 2026-12-21 20:15 UTC — **Production publique vérifiée** : /api/health, /demo/…, manifeste et icônes en 200 ; fonction planifiée Netlify OK (tâche témoin #1403 exécutée à 20:15:39). File : 440 audits + suite « nettoyage » (quota prospecteur du jour atteint, reprise après minuit UTC).
- Rien n'a été approuvé, envoyé ni publié : les 24 démos attendent la validation humaine (Projets → « À valider »).

## Non vérifié / limites connues
- Overpass (OSM) et appels IA réels : non testés ici (réseau bloqué / pas de clé).
- Pas d'envoi SMTP : envoi via messagerie de l'utilisateur (mailto) après autorisation.
- Factures non générées (à faire avec un outil de facturation conforme).
- 2026-12-22 — **Adresses e-mail trouvées** : 53 prospects via l'annuaire public RGE (`outbox.mjs enrich`, relancé chaque jour). Enchaînement automatique : vérification du site → démo → brouillon → envoi du matin.

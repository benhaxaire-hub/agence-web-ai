# État du projet — 2026-12-01

> Projet séparé hébergé dans ce dépôt : **`PIXELVIL/`** (série TikTok, village pixel art 3D). Mémoire : `PIXELVIL/PROJECT_MEMORY.md` — indépendant de l'application agence.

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

## Non vérifié / limites connues
- Overpass (OSM) et appels IA réels : non testés ici (réseau bloqué / pas de clé).
- Pas d'envoi SMTP : envoi via messagerie de l'utilisateur (mailto) après autorisation.
- Factures non générées (à faire avec un outil de facturation conforme).

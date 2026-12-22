<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

# Règles communes (tous agents, humains et IA)

**Reprendre le travail** : lire `PROJECT_STATE.md` puis `TASKS.md`. Ne pas relire tout le dépôt.

## Économie de contexte
- Lire uniquement les fichiers utiles (`src/lib/agents/<agent>.ts` pour un agent). Jamais `node_modules`, `.next`, `data/`.
- Après chaque étape : mettre à jour `PROJECT_STATE.md` / `TASKS.md` (quelques lignes), décision technique → `DECISIONS.md`.
- Pas de sous-agent pour une tâche simple ; jamais deux agents sur les mêmes fichiers.

## Architecture (1 ligne par brique)
- `src/lib/db.ts` SQLite via libSQL, **async** (fichier local ou Turso) · `env.ts` URL publique, secrets dérivés, budget temps serverless · `settings.ts` réglages · `auth.ts` session · `ai.ts` seul accès IA (budget+cache+usage réel).
- `src/lib/orchestrator.ts` file de tâches (dédoublonnage, quotas, 3 tentatives max, enchaînements fixes).
- `src/lib/agents/` : `prospector` (SIRENE+OSM, scoring) · `web-audit` · `designer` (table métier→design) · `developer` (moteur HTML) · `qa` (contrôles statiques) · `sales` (e-mails, devis, relances).
- `src/app/(app)/` pages mobiles · `src/app/actions.ts` server actions (toutes appellent `requireAuth()`).
- Public : `/demo/[token]` (démo privée noindex), `/api/contact/[token]` (formulaires), `/api/cron` (Bearer CRON_SECRET).

## Règles métier non négociables
- Ne jamais inventer : avis, certifications, réalisations, tarifs du client, coordonnées, ancienneté, mentions légales/fiscales. Champ inconnu → liste `missing`.
- Chaque donnée de prospect garde sa source (`sources`). Respecter `opt_out`. Données professionnelles publiques uniquement.
- Autorisation humaine obligatoire : devis définitif, publication, suppression, dépense, abonnement. E-mails de prospection : autorisation permanente donnée le 2026-12-21, envoi automatique uniquement via `scripts/outbox.mjs` et ses garde-fous (voir `DECISIONS.md`).
- IA seulement si elle apporte une valeur ; sinon code déterministe. Ne jamais estimer/inventer des tokens.
- Toute server action commence par `await requireAuth()`. Secrets uniquement en variables d'environnement.

## Commandes
`npm run dev` · `npm run build` · `npm run typecheck` · `npx eslint src` · `npm test` (unitaires) · `node tests/e2e.mjs` et `node tests/calls.mjs` (instance lancée, base de test) · `node scripts/outbox.mjs status|enrich|due` (boîte d'envoi) · `npm run qa:browser -- <siteId> <token>`

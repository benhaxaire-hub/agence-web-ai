# AGENCE WEB AI

Application mobile-first pour piloter une agence web locale (Le Havre, 30 km) : prospection d'entreprises,
démos de sites générées automatiquement, contrôle qualité, CRM, e-mails, devis, clients et maintenance.

> Coût d'exploitation : 0 € d'API par défaut (4 agents sur 5 sans IA). Voir `COST_OPTIMIZATION.md`.

## Démarrage
Prérequis : Node.js ≥ 22.13.
```bash
npm install
npm run secrets -- "un-mot-de-passe-long"   # affiche ADMIN_PASSWORD_HASH, SESSION_SECRET, CRON_SECRET
cp .env.example .env.local                   # coller les 3 valeurs, régler APP_URL
npm run build && npm start                   # http://localhost:3000
```
Développement : `npm run dev`.

## Workflow (16 étapes, toutes tracées dans « Parcours » de chaque fiche)
1-4 **Prospects** → cocher des métiers → *Rechercher et qualifier* (SIRENE + OSM, dédoublonnage, score, audit du site existant).
Vérifier sur la fiche (liens Google / Pages Jaunes), corriger les coordonnées, cocher « absence de site vérifiée ».
5-8 *Créer la démo* → site généré + tests qualité automatiques. Personnaliser (textes, services, photos, mentions).
9 *Valider la démo* (possible seulement si les tests passent) → un e-mail est **préparé**.
10-12 **Commercial** : relire, *Autoriser l'envoi*, *Ouvrir dans ma messagerie*, *Marquer comme envoyé*. Relances proposées après 7 jours.
13-14 Fiche prospect → *Créer le devis* → imprimer/PDF → *Accepté* (le prospect devient client).
15 Télécharger le HTML publiable, le publier, *Déclarer publié*. 16 **Clients** : maintenance, paiements, demandes.

## Agents
| Agent | Fichier | IA |
|---|---|---|
| Orchestrateur | `src/lib/orchestrator.ts` | non |
| Prospecteur | `src/lib/agents/prospector.ts`, `web-audit.ts` | non |
| Designer | `src/lib/agents/designer.ts` | non |
| Développeur | `src/lib/agents/developer.ts` | non |
| Qualité | `src/lib/agents/qa.ts`, `scripts/qa-browser.mjs` | non |
| Commercial | `src/lib/agents/sales.ts` | optionnelle (Haiku, budget) |

Exécution de la file : bouton *Exécuter la file*, ou en continu `APP_URL=… CRON_SECRET=… npm run worker -- 10` (toutes les 10 min),
ou un cron qui appelle `POST /api/cron` avec `Authorization: Bearer $CRON_SECRET`.

## Tests
```bash
npm run typecheck && npx eslint src && npm run build
ADMIN_TEST_PASSWORD=… node tests/e2e.mjs          # instance lancée ; crée un prospect « TEST E2E … »
npm run qa:browser -- <siteId> <jeton>            # tests mobile/desktop d'une démo
```

## Déploiement (serveur Node avec disque persistant)
**Gratuit (recommandé)** : Netlify + Turso, suivre `DEPLOY_NETLIFY.md` (3 variables à saisir).

Autre option gratuite : Render + Turso (`DEPLOY_FREE.md`, mise en veille après 15 min).

**Railway (~5 $/mois, sans mise en veille)** : suivre `DEPLOY_RAILWAY.md` (config incluse : `railway.json`, `.nvmrc`, sonde `/api/health`).

Autre serveur :
SQLite exige un disque : VPS (OVH, Hetzner, Scaleway ~4-6 €/mois), Railway ou Fly.io avec volume.
```bash
git clone … && cd agence-web-ai && npm ci && npm run build
DATABASE_PATH=/var/lib/agence/agence.db APP_URL=https://agence.mondomaine.fr npm start   # derrière Caddy/Nginx en HTTPS
```
Sauvegarde : `sqlite3 /var/lib/agence/agence.db ".backup /sauvegardes/agence-$(date +%F).db"` (cron quotidien).
Vercel : seulement après migration vers Postgres (voir `DECISIONS.md` D14).

## Utilisation sur téléphone
Ouvrir l'URL → menu du navigateur → « Ajouter à l'écran d'accueil » (PWA). Barre du bas : Accueil, Prospects, CRM, Sites, Plus
(Agents, Commercial, Clients, Paramètres). Tout le workflow se fait au doigt ; l'aperçu de démo est en largeur mobile.
Claude Code reste nécessaire pour faire évoluer le code (sessions Claude Code sur le web/l'app mobile) — l'application, elle, tourne seule.

## Connexions à effectuer
| Service | Nécessaire ? | Action |
|---|---|---|
| Hébergement | Oui | Choisir un VPS/Railway/Fly, fournir l'accès ou déployer avec les commandes ci-dessus |
| GitHub | Recommandé | Créer un dépôt privé et pousser |
| Nom de domaine | Pour la prod | Acheté par vous (dépense = votre autorisation) |
| Anthropic API | Non (optionnel) | `ANTHROPIC_API_KEY` + Paramètres > IA |
| Messagerie | Non | Les e-mails s'ouvrent dans votre messagerie (mailto) |
| Supabase / Vercel | Non | Seulement en cas de passage multi-utilisateur |

## Fonctionnalités opérationnelles
Authentification · tableau de bord · recherche SIRENE réelle · audit de site · scoring détaillé · sources tracées · dédoublonnage ·
CRM 12 étapes · génération de démos (3 templates, 10 métiers) · formulaires fonctionnels · QA statique + navigateur · versions ·
export HTML · e-mails avec autorisation · relances · devis imprimables · paiements · clients/maintenance/demandes · file d'agents
avec quotas, pause, relance, coûts IA réels · paramètres complets · PWA.

## Restant à faire
Voir `TASKS.md` (OSM à tester depuis l'hébergement, SMTP optionnel, sauvegardes auto, notifications, factures via outil dédié).

## Conformité
Données professionnelles publiques uniquement, source conservée, opposition (« STOP ») gérée par le champ *Ne plus contacter*,
démos privées (jeton aléatoire, `noindex`, bandeau « non officielle »), aucun cookie de suivi sur les sites générés.
Les mentions légales et fiscales ne sont jamais générées : elles viennent de vos Paramètres.

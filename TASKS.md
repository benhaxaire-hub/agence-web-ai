# Tâches restantes (par priorité)

## Nécessite l'utilisateur
- [ ] **Bloquant** : Netlify → Site configuration → Access & security → Visitor access → désactiver la protection de la production (aujourd'hui 401 pour tout visiteur non connecté à Netlify : démos, manifeste, cron).
- [ ] **Priorité argent** : 24 démos prêtes en base → déployer (Netlify), valider les démos, trouver le numéro (PagesJaunes/Google Maps), appeler. Voir `PLAN_ARGENT.md`.
- [ ] Statut pour facturer (micro-entreprise, inscription gratuite sur formalites.entreprise.gouv.fr) puis Paramètres > Votre entreprise.
- [ ] Importer le dépôt sur Netlify : `DEPLOY_NETLIFY.md` (jeton Turso + 3 variables).
- [ ] Vérifier sur Netlify : /api/health, recherche réelle SIRENE + OSM, fonction planifiée `agents`.
- [ ] Passer le dépôt GitHub en privé.
- [ ] Renseigner Paramètres > Votre entreprise (statut, SIRET, mentions validées par un comptable).
- [ ] Optionnel : clé `ANTHROPIC_API_KEY` + activer l'IA (budget par défaut 5 $/mois).

## Technique
- [ ] Annuaires (118712, PagesJaunes) inaccessibles depuis le conteneur cloud et clé Render refusée (401) : déploiement et recherche de numéros à faire par l'utilisateur.
- [ ] Seuil de qualification : sans OSM le score plafonne à 53 (< 55) → revoir le barème quand OSM est indisponible.
- [ ] Tester Overpass (OSM) depuis l'hébergement final (téléphones/sites publics → meilleur scoring).
- [ ] Envoi SMTP optionnel (Brevo/Resend) derrière l'autorisation existante (`approved` → `sent`).
- [ ] Sauvegardes : export Turso régulier (`turso db shell agence .dump`).
- [ ] Notifications push (Web Push) pour demandes reçues via formulaires.
- [ ] Upload de photos client (aujourd'hui : URL https fournies).
- [ ] Migration Postgres si plusieurs utilisateurs ou hébergement serverless (Vercel).
- [ ] Tests unitaires du scoring et du moteur QA (garde-fous SIRENE/SQL : fait, `tests/sanitize.test.mjs`).

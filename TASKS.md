# Tâches restantes (par priorité)

## Nécessite l'utilisateur
- [ ] **Bloquant** : Netlify → Site configuration → Access & security → Visitor access → désactiver la protection de la production (aujourd'hui 401 pour tout visiteur non connecté à Netlify : démos, manifeste, cron).
- [ ] **Priorité argent** : 64 démos + fiches d'appel + e-mails prêts → valider les démos, trouver le numéro (PagesJaunes/Google Maps), appeler. Voir `PLAN_ARGENT.md`.
- [ ] Paramètres > Votre entreprise : adresse, téléphone, e-mail, puis SIRET dès réception (nom, statut, SIREN, franchise : faits).
- [ ] Après levée de la protection Netlify : vérifier que la fonction planifiée `agents` vide la file (tâches `done` toutes les 15 min).
- [ ] Passer le dépôt GitHub en privé.
- [ ] Optionnel : clé `ANTHROPIC_API_KEY` + activer l'IA (budget par défaut 5 $/mois).

## Technique
- [ ] Annuaires (118712, PagesJaunes) inaccessibles depuis le conteneur cloud et clé Render refusée (401) : déploiement et recherche de numéros à faire par l'utilisateur.
- [ ] Seuil de qualification : sans OSM le score plafonne à 53 (< 55) → revoir le barème quand OSM est indisponible.
- [ ] Tester Overpass (OSM) depuis l'hébergement final (téléphones/sites publics → meilleur scoring).
- [x] Envoi automatique des e-mails (Gmail via tâche planifiée Claude + `scripts/outbox.mjs`). Limite : les 64 prospects actuels n'ont pas d'adresse publique.
- [ ] Sauvegardes : export Turso régulier (`turso db shell agence .dump`).
- [ ] Notifications push (Web Push) pour demandes reçues via formulaires.
- [ ] Upload de photos client (aujourd'hui : URL https fournies).
- [ ] Migration Postgres si plusieurs utilisateurs ou hébergement serverless (Vercel).
- [ ] Tests unitaires du scoring et du moteur QA (garde-fous SIRENE/SQL : fait, `tests/sanitize.test.mjs`).

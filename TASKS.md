# Tâches restantes (par priorité)

## Nécessite l'utilisateur
- [ ] Déployer gratuitement : `DEPLOY_FREE.md` (Turso + Render + secrets GitHub Actions).
- [ ] Passer le dépôt GitHub en privé.
- [ ] Renseigner Paramètres > Votre entreprise (statut, SIRET, mentions validées par un comptable).
- [ ] Optionnel : clé `ANTHROPIC_API_KEY` + activer l'IA (budget par défaut 5 $/mois).

## Technique
- [ ] Tester Overpass (OSM) depuis l'hébergement final (téléphones/sites publics → meilleur scoring).
- [ ] Envoi SMTP optionnel (Brevo/Resend) derrière l'autorisation existante (`approved` → `sent`).
- [ ] Sauvegardes : export Turso régulier (`turso db shell agence .dump`).
- [ ] Notifications push (Web Push) pour demandes reçues via formulaires.
- [ ] Upload de photos client (aujourd'hui : URL https fournies).
- [ ] Migration Postgres si plusieurs utilisateurs ou hébergement serverless (Vercel).
- [ ] Tests unitaires du scoring et du moteur QA.

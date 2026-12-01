# Tâches restantes (par priorité)

## Nécessite l'utilisateur
- [ ] Choisir l'hébergement (VPS/Railway/Fly avec disque persistant — voir README) et fournir l'accès.
- [ ] Renseigner Paramètres > Votre entreprise (statut, SIRET, mentions validées par un comptable).
- [ ] Optionnel : clé `ANTHROPIC_API_KEY` + activer l'IA (budget par défaut 5 $/mois).
- [ ] Créer un dépôt GitHub et pousser (`git remote add origin … && git push -u origin main`).

## Technique
- [ ] Tester Overpass (OSM) depuis l'hébergement final (téléphones/sites publics → meilleur scoring).
- [ ] Envoi SMTP optionnel (Brevo/Resend) derrière l'autorisation existante (`approved` → `sent`).
- [ ] Sauvegarde automatique quotidienne de `data/agence.db` (cron `sqlite3 .backup`).
- [ ] Notifications push (Web Push) pour demandes reçues via formulaires.
- [ ] Upload de photos client (aujourd'hui : URL https fournies).
- [ ] Migration Postgres si plusieurs utilisateurs ou hébergement serverless (Vercel).
- [ ] Tests unitaires du scoring et du moteur QA.

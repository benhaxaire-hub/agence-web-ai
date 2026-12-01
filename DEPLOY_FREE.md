# Hébergement 100 % gratuit : Render (application) + Turso (base de données)

Aucune carte bancaire exigée par l'offre gratuite de Turso (vérifier aussi celle de Render à l'inscription). Tout se fait depuis le navigateur du téléphone.

**Limites de la gratuité (à connaître)**
- Render Free met l'app **en veille après ~15 min sans visite** : la première ouverture prend ~1 min, ensuite c'est normal.
  Les formulaires des démos fonctionnent quand même (le premier envoi réveille l'app, il est juste plus lent).
- Turso Free : ~100 bases / 5 Go / 500 M lectures / 10 M écritures par mois — très au-delà des besoins.
- Turso a annoncé rejoindre Supabase (oct. 2026) : surveiller l'évolution de l'offre gratuite.

## 1. Base Turso (5 min)
1. https://turso.tech → *Sign up* (avec GitHub).
2. *Create Database* → nom `agence` → région la plus proche (Europe).
3. Sur la page de la base, copier l'**URL** (`libsql://agence-<compte>.turso.io`).
4. *Create Token* (lecture + écriture, sans expiration) → copier le **jeton**.
Les tables sont créées automatiquement au premier démarrage.

## 2. Application sur Render (5 min)
1. https://render.com → *Sign up* avec GitHub → autoriser l'accès au dépôt `agence-web-ai`.
2. *New* → *Blueprint* → choisir `benhaxaire-hub/agence-web-ai` (Render lit `render.yaml`).
3. Render demande les variables marquées « à saisir » :
   | Variable | Valeur |
   |---|---|
   | `ADMIN_PASSWORD` | votre mot de passe (long, 12 caractères minimum conseillé) |
   | `DATABASE_URL` | l'URL Turso (étape 1.3) |
   | `DATABASE_AUTH_TOKEN` | le jeton Turso (étape 1.4) |
   | `APP_URL` | laisser vide pour l'instant |
   `SESSION_SECRET` et `CRON_SECRET` sont générés automatiquement.
4. *Apply* → attendre le build (~3 min). L'adresse s'affiche : `https://agence-web-ai-xxxx.onrender.com`.
5. *Environment* → `APP_URL` = cette adresse → *Save* (redéploiement automatique).
6. Vérifier `https://<adresse>/api/health` → `{"ok":true}`, puis se connecter sur `https://<adresse>`.

## 3. Automatisation des agents (gratuite, GitHub Actions)
Le fichier `.github/workflows/agents.yml` exécute la file toutes les heures.
Dépôt GitHub → *Settings* → *Secrets and variables* → *Actions* → *New repository secret* :
- `APP_URL` = l'adresse Render
- `CRON_SECRET` = valeur visible dans Render → *Environment* → `CRON_SECRET`
Tester : onglet *Actions* → *agents* → *Run workflow*.
(Dépôt privé : 2 000 minutes gratuites/mois, ce workflow en utilise ~750.)

## 4. Installer sur le téléphone
Ouvrir l'adresse → menu du navigateur → « Ajouter à l'écran d'accueil ».

## Sauvegarde
Turso conserve un historique (restauration à un instant donné, 1 jour en gratuit).
Export manuel complémentaire : `turso db shell agence .dump > sauvegarde.sql` (CLI Turso).

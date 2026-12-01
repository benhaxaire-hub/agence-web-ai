# Mise en ligne gratuite : Netlify + Turso (recommandé)

Gratuit, usage commercial autorisé, pas de mise en veille longue, aucune clé API à créer pour Netlify.
La base Turso `agence` existe déjà (Francfort) : `libsql://agence-benhxr.aws-eu-central-1.turso.io`.

## 1. Jeton de la base (1 min)
https://app.turso.tech → base **agence** → *Create Token* (accès complet, sans expiration) → copier.

## 2. Netlify (4 min, depuis le téléphone)
1. https://app.netlify.com/signup → *Sign up with GitHub*.
2. *Add new project* → *Import an existing project* → *GitHub* → autoriser → choisir **agence-web-ai**.
3. Laisser les réglages proposés (lus dans `netlify.toml`). Avant *Deploy*, ouvrir *Add environment variables* et créer **3 variables** :
   | Clé | Valeur |
   |---|---|
   | `ADMIN_PASSWORD` | votre mot de passe (12 caractères minimum conseillé) |
   | `DATABASE_URL` | `libsql://agence-benhxr.aws-eu-central-1.turso.io` |
   | `DATABASE_AUTH_TOKEN` | le jeton de l'étape 1 |
4. *Deploy* → ~3 min → l'adresse `https://<nom>.netlify.app` s'affiche.
5. Vérifier `https://<nom>.netlify.app/api/health` → `{"ok":true}`, puis se connecter.

Rien d'autre à régler : l'adresse du site, les secrets de session et d'automatisation sont déduits automatiquement,
et la file des agents s'exécute toutes les 15 min (fonction planifiée `netlify/functions/agents.mjs`).

## 3. Sur le téléphone
Ouvrir l'adresse → « Ajouter à l'écran d'accueil ».

## Limites à connaître
- Requêtes limitées à ~10 s : la file d'agents travaille par tranches (budget 7 s), les tâches restantes passent à l'exécution suivante.
- Les tests navigateur (`npm run qa:browser`) se lancent depuis un ordinateur, pas sur Netlify ; les contrôles statiques, eux, tournent en ligne.
- Changer de mot de passe : Netlify → *Project configuration* → *Environment variables* → `ADMIN_PASSWORD` → redéployer.

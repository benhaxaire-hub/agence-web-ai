# Déploiement sur Railway (≈ 10 minutes, faisable depuis le téléphone)

Coût : forfait Hobby ~5 $/mois (inclut l'usage d'une petite app + volume). La souscription est **votre** décision.

## 1. Créer le service web
1. https://railway.com → *New Project* → *Deploy from GitHub repo* → `benhaxaire-hub/agence-web-ai`.
2. Railway lit `railway.json` : build `npm run build`, démarrage `npm start`, sonde `/api/health`, Node 22 (`.nvmrc`).

## 2. Ajouter le volume (obligatoire : sans lui, la base est effacée à chaque déploiement)
Service → clic droit / *Attach Volume* → point de montage : **`/data`**.

## 3. Variables (Service → *Variables*)
Générer les secrets sur votre ordinateur : `npm run secrets -- "votre-mot-de-passe-long"` (ou demandez-les-moi).

| Variable | Valeur |
|---|---|
| `ADMIN_PASSWORD_HASH` | sortie de `npm run secrets` |
| `SESSION_SECRET` | sortie de `npm run secrets` |
| `CRON_SECRET` | sortie de `npm run secrets` |
| `DATABASE_PATH` | `/data/agence.db` |
| `APP_URL` | `https://${{RAILWAY_PUBLIC_DOMAIN}}` (ou votre domaine) |
| `ANTHROPIC_API_KEY` | optionnel |

## 4. Domaine public
Service → *Settings* → *Networking* → *Generate Domain* (ex. `agence-web-ai-production.up.railway.app`).
Redéployer pour que `APP_URL` prenne la valeur. Vérifier : `https://<domaine>/api/health` → `{"ok":true}`.

## 5. Automatisation de la file d'agents (optionnel)
*New* → *GitHub repo* (même dépôt) → nommer le service `worker` :
- *Settings* → *Deploy* → *Custom Start Command* : `npm run worker:once`
- *Cron Schedule* : `*/15 * * * *` (toutes les 15 min, UTC)
- Variables : `APP_URL=https://${{web.RAILWAY_PUBLIC_DOMAIN}}` (remplacer `web` par le nom du service principal) et `CRON_SECRET=${{web.CRON_SECRET}}`.
Pas de volume sur ce service : il ne fait qu'appeler `/api/cron`.

## 6. Sauvegardes
Volume → *Backups* → activer les sauvegardes planifiées (quotidiennes).

## Points d'attention
- **Une seule instance** (pas de réplicas) : SQLite n'est pas partagé entre plusieurs conteneurs.
- Les liens de démo déjà envoyés dépendent de `APP_URL` : choisir le domaine définitif avant la prospection.
- OpenStreetMap (Overpass) sera testé ici pour la première fois : lancer une recherche et vérifier la page *Agents*.

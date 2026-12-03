# PIXELVIL — GUIDE DE PRODUCTION D'UN ÉPISODE (de A à Z)

Méthodes **validées** le 2026-12-03 (EP001). Ne pas réinventer une méthode qui fonctionne.
Toutes les commandes se lancent depuis le dossier `PIXELVIL/` avec l'interpréteur du projet :

```bash
cd PIXELVIL && export PV=/opt/pixelvil-venv/bin/python
```

## 0. Installation (une fois par machine)

```bash
python3 -m venv /opt/pixelvil-venv
/opt/pixelvil-venv/bin/pip install bpy==5.3.0 numpy pillow scipy
```
Prérequis : `ffmpeg`/`ffprobe` dans le PATH. Clé ElevenLabs : `export ELEVENLABS_API_KEY=...`
(jamais dans un fichier). Les images rendues (`RENDERS/*/frames`) ne sont pas dans Git : les régénérer
avec l'étape 6 si besoin.

## 1. Début de session (obligatoire)

1. Lire `PROJECT_MEMORY.md`, ce guide, le dernier `HISTORY/EPxxx_REPORT.md`, `HISTORY/CHANGELOG.md`.
2. Lire `WORLD/village_state.json` (surtout `pending_vote`, `sites`, `episodes`).
3. Contrôler le village officiel : `$PV SCRIPTS/validate_world.py` → doit afficher `"ok": true`.
   En cas d'échec : NE RIEN MODIFIER, restaurer `WORLD/village_backup.blend` ou le dernier
   `HISTORY/backups/village_after_EPxxx.blend`, puis recontrôler.

## 2. Récupérer et comprendre la demande

- Le propriétaire fournit le **commentaire gagnant** (texte + nombre de likes). Ne jamais l'inventer.
- L'inscrire dans `EPISODES/EP00N/episode.json` > `winning_comment`.
- Traduire la demande en modifications **autorisées** (`authorized_changes` : `add`, `remove`, `move`, `change`).
  Par défaut : uniquement des ajouts.

## 3. Créer le dossier de l'épisode

Copier la structure de `EPISODES/EP001/` (jamais l'écraser) : `episode.json` (titre, fps 24, durée 75–80 s,
répliques avec repères `cue`, titres, étiquettes, bulles, question de vote) et `choreography.py`
(mise en scène : `run(ctx)`).

## 4. Modifier le village (éléments permanents)

**Ajouter un bâtiment** (sauvegarde + contrôle + retour arrière automatiques) :
```bash
$PV SCRIPTS/add_building.py --episode EP002 --type bakery --site site_A \
    --name "La boulangerie de Pixelvil" --reason "Commentaire gagnant EP001 : '...' (N likes)"
```
Types existants : `abandoned_house`, `bakery`, `grand_house`, `watermill`. Terrains réservés :
`site_A` (boulangerie), `site_B` (grande maison), `site_C` (moulin, berge). Hors site : `--pos x y --rot deg`.
**Nouveau type de bâtiment** : ajouter une NOUVELLE fonction dans `pvlib/models.py` + entrée dans
`BUILDINGS` ; ne jamais modifier une fonction déjà utilisée.

**Ajouter des Mofus d'abonnés** (CSV `pseudo,date_abonnement,espece`, modèle `CONFIG/subscribers_template.csv`) :
```bash
$PV SCRIPTS/add_character.py --episode EP002 --csv CONFIG/abonnes_EP002.csv --dry-run   # vérifier
$PV SCRIPTS/add_character.py --episode EP002 --csv CONFIG/abonnes_EP002.csv
```
Doublons ignorés (pseudo normalisé). Espèce/couleur/accessoire dérivés du pseudo si non fournis
(même pseudo → même Mofu). Placement automatique sur une case libre autour du village.
Aucune donnée TikTok n'est récupérée automatiquement : le CSV est fourni par le propriétaire.

**Tester avant d'agir** : toute expérimentation se fait dans une COPIE du dossier (chemins absolus) :
```bash
mkdir -p /tmp/pvtest && tar --exclude=./RENDERS --exclude=./EXPORTS --exclude=./AUDIO -cf - . | tar -xf - -C /tmp/pvtest
```

## 5. Animer l'épisode

```bash
$PV SCRIPTS/animate_scene.py --episode EP002
```
Contrôle le village, l'ouvre en lecture, crée `EP002_SCENE` + `CAM_EP002`, exécute `choreography.py`,
exporte `tracks.json` (positions écran pour bulles/étiquettes) et `sfx_events.json`, enregistre
`EPISODES/EP002/EP002_scene.blend`. **Le village officiel n'est jamais ré-enregistré ici.**

Outils de mise en scène (`pvlib/anim.py`) — temps en secondes :
- `ctx.mofu("Champi")` → `place`, `hidden_until`, `appear`, `vanish`, `hop_to(t, (x,y))`, `jump_joy`,
  `look_around`, `tilt_head`, `face_point`, `face_camera`, `call_out` (bouche + cri), `smile_open`, `blink` ;
  `finalize(fin)` ajoute clignements et respiration.
- `ctx.cam.key(t, (x,y), tilt, yaw, ortho, cut=False)` ; plan large île : `(3.5,1.5), 57, 45, 74`.
- Effets : `burst` (étincelles/éclaboussures/poussière), `fireflies`, `pop_scale`.
- `ctx.events.append({"t": 12.0, "sfx": "pop"})` pour un bruitage ; `ctx.track(nom, fn)` pour une piste 2D.
- Chaque animation doit avoir une raison narrative.

Vérifier des images-clés avant le rendu complet :
```bash
$PV SCRIPTS/render_episode.py --episode EP002 --times 1 10 20 30 40 50 60 70
```
(sortie `RENDERS/EP002/tests/`, fond transparent : composer sur un ciel pour juger).

## 6. Rendu complet

```bash
$PV SCRIPTS/render_episode.py --episode EP002 > RENDERS/EP002/render_log.txt 2>&1
```
Reprise automatique si interrompu. Option `--start/--end` pour une plage.

## 7. Voix off Nolan (ElevenLabs)

```bash
$PV SCRIPTS/generate_voice.py --check                 # vérifie l'accès à la voix officielle
$PV SCRIPTS/generate_voice.py --episode EP002         # 2 prises par réplique + horodatage
```
- Voix **exclusive** : « Nolan - Dynamic advertising », `xIS5V9lKfJu3LtLnlTVI` (`VOICE_CONFIG.json`).
  Le script refuse toute autre voix et s'arrête en cas d'erreur (aucun repli).
- Les répliques suivent le texte exact de `episode.json`. Pas d'accélération artificielle (speed 1.0) :
  la durée s'ajuste par les repères `cue` et les pauses.
- Écouter les prises (`AUDIO/VOICES/EP002/Lxx_takeN.mp3`) ; pour imposer une prise, modifier `chosen`
  dans `voice_selection.json`. Une fois des réglages validés à l'écoute, les inscrire dans
  `VOICE_CONFIG.json > validated_history`.
- **Plan gratuit (402)** : générer dans l'interface web ElevenLabs avec la même voix et les mêmes réglages,
  en laissant ~0,5 s de silence entre les répliques, enregistrer dans `AUDIO/VOICES/EP002/manual/`, puis
  `$PV SCRIPTS/generate_voice.py --episode EP002 --import AUDIO/VOICES/EP002/manual/narration.mp3`
  (sous-titres alors calés proportionnellement, moins précis qu'avec l'API).

## 8. Musique et bruitages

```bash
$PV SCRIPTS/generate_sound.py --library               # (une fois) bruitages, jingle, ambiance
$PV SCRIPTS/generate_sound.py --music EP002           # après avoir ajouté EP002 dans EPISODE_MUSIC
```
Ajouter l'entrée `EPISODE_MUSIC["EP002"]` (durée, sections, montées, jingle) dans `generate_sound.py`.
Garder le thème, le tempo (112 BPM), la tonalité (Fa majeur) et la signature « Pi-xel-vil ! ».

## 9. Montage et export

```bash
$PV SCRIPTS/edit_video.py --episode EP002             # --limit 10 pour un test rapide
```
Produit `EXPORTS/EP002/PIXELVIL_EP002_FINAL.mp4` (+ `.srt`, mix, rapport) si la voix existe, sinon
`…_APERCU_SANS_VOIX.mp4` (marqué, non publiable). Synchronisation : chaque réplique démarre à son
`cue` (ou 0,15 s après la précédente si elle déborde) ; sous-titres mot à mot depuis l'horodatage.

## 10. Contrôle qualité

```bash
$PV SCRIPTS/qa_check.py --episode EP002
```
Résolution 1080×1920, 9:16, durée 61–89 s (cible 75–80), H.264/AAC 48 kHz, synchro audio/vidéo,
−14 LUFS ±1, crête ≤ −1 dBTP, voix Nolan présente, sous-titres, continuité du village, éléments
précédents conservés. Verdict **PUBLIABLE** seulement si tout passe. Regarder aussi la vidéo en entier
(animations, cohérence graphique, lisibilité des sous-titres, mixage).

## 11. Clôture

```bash
$PV SCRIPTS/finalize_episode.py --episode EP002
```
Puis rédiger `HISTORY/EP002_REPORT.md` (modèle : EP001), ajouter une entrée à `HISTORY/CHANGELOG.md`,
mettre à jour `PROJECT_MEMORY.md` (§ 15 état + prochaine tâche), commiter et pousser.

## 12. Continuité — aide-mémoire

- `village.blend` n'est modifié QUE par `add_building.py` / `add_character.py` (et `create_world.py` une seule fois).
- Toute modification = sauvegarde avant + `validate_world.py --against` après.
- Un élément ne disparaît jamais parce que la caméra change ; tout est dans l'état.
- Nouvelles empreintes enregistrées à la clôture (`--write-manifest` ne remplace jamais une empreinte existante).

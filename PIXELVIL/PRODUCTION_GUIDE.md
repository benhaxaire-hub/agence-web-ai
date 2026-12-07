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
Prérequis : `ffmpeg`/`ffprobe` dans le PATH ; connecteur Higgsfield pour la voix (aucune clé dans un fichier). Les images rendues (`RENDERS/*/frames`) ne sont pas dans Git : les régénérer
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
Types existants : `abandoned_house`, `bakery`, `grand_house`, `watermill`, `water_park_stage1` (EP002).
Bâtiment pas encore terminé : `--status "en chantier (étape 1)"` (défaut : `construit`). Terrains réservés :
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

**Abonnés dont on ne connaît que le nombre** (EP002) :
```bash
$PV SCRIPTS/add_character.py --episode EP002 --anonymous 6 --dry-run
$PV SCRIPTS/add_character.py --episode EP002 --anonymous 6
```
Crée « Abonné n°k » (k continue la numérotation), `owner: null`, apparence stable dérivée du numéro.
Leur donner un nom plus tard = changement autorisé (`authorized_changes.change`) dans l'épisode concerné.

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
# Mode HD (par défaut depuis l'EP002, ~6 h) : images natives 1080x1920 dans RENDERS/<EP>/frames_hd/
$PV SCRIPTS/render_episode.py --episode EP002 --hd > RENDERS/EP002/render_hd.log 2>&1
```
Reprise automatique si interrompu. Option `--start/--end` pour une plage.

## 7. Voix off — Nolan (Higgsfield)

Voix **exclusive** depuis le 2026-12-04 : preset Higgsfield « Nolan » `f6220329-670e-59b3-81c4-3583926c577e`,
modèle `seed_audio_1_5` avec les paramètres de `VOICE_CONFIG.json > model.parameters_used` (`voice_style`,
`pitch_rate 2`, `speech_rate 40`, `format mp3`). Ne jamais changer de voix ni de réglage sans autorisation.

1. Générer avec les outils Higgsfield (`generate_audio_batch`) : une requête par réplique **et** par prise
   (2 prises), `model seed_audio_1_5`, `prompt` = `speak` s'il existe, sinon texte EXACT de `episode.json`, `voice_type preset`,
   `voice_id` ci-dessus + `voice_style`, `pitch_rate`, `speech_rate`, `format` de `VOICE_CONFIG.json`, `use_unlim false`.
   Limite : 6 tâches simultanées (soumettre par lots de 6). Attendre avec `jobs_wait`. ~0,32 crédit par prise.
2. Télécharger chaque résultat dans `AUDIO/VOICES/EP002/higgsfield_v3/Lxx_takeN.mp3` et écrire `jobs.json`
   (modèle : `AUDIO/VOICES/EP001/higgsfield_v3/jobs.json`, avec `job_id`, `file`, `duration`).
3. Importer :
```bash
$PV SCRIPTS/generate_voice.py --episode EP002 --import-higgsfield --hf-dir higgsfield_v3
```
   Choix automatique de la prise qui tient dans son créneau ; mots calés sur les pauses réelles puis
   proportionnellement (pas d'horodatage fourni par Higgsfield). Pour imposer une prise : `chosen` dans
   `voice_selection.json`.
- Champ facultatif `speak` d'une réplique : texte PRONONCÉ quand il diffère du texte affiché (ex. pseudo
  « Rbz04 » prononcé « Erre-Bé-Zède zéro quatre ») ; les sous-titres gardent `text`.
- Ancien mode ElevenLabs (`--check`, `--episode`) : désactivé tant que `VOICE_CONFIG.json` désigne Higgsfield.

## 8. Musique et bruitages

```bash
$PV SCRIPTS/generate_sound.py --library               # (une fois) bruitages, jingle, ambiance
$PV SCRIPTS/generate_sound.py --music EP002           # après avoir ajouté EP002 dans EPISODE_MUSIC
```
Ajouter l'entrée `EPISODE_MUSIC["EP002"]` (durée, sections, montées, jingle) dans `generate_sound.py`.
Garder le thème, le tempo (112 BPM), la tonalité (Fa majeur) et la signature « Pi-xel-vil ! ».

## 9. Montage et export

```bash
$PV SCRIPTS/edit_video.py --episode EP002             # --limit 10 pour un test rapide (nom …_TEST)
$PV SCRIPTS/edit_video.py --episode EP002 --hd        # montage HD -> PIXELVIL_EP002_FINAL_HD.mp4
```
Produit `EXPORTS/EP002/PIXELVIL_EP002_FINAL.mp4` (+ `.srt`, mix, rapport) si la voix existe, sinon
`…_APERCU_SANS_VOIX.mp4` (marqué, non publiable). Synchronisation : chaque réplique démarre à son
`cue` (ou 0,15 s après la précédente si elle déborde) ; sous-titres mot à mot depuis l'horodatage.

Éléments facultatifs de `episode.json` (EP002) :
- `comment_card` `{t0, t1, y, header, author, text}` : carte du commentaire gagnant (pseudo exact, emoji et
  caractères spéciaux via polices de secours ; **jamais de nombre de likes inventé**).
- `gauge` `{t0, t1, y, label, keys:[[t, niveau 0..1]], status:[[t0, t1, texte, couleur, clignote]]}` : jauge sans chiffre.
- `labels[].t1` (disparition) et `labels[].scale` (étiquette réduite) ; `cta` `{t0, text}` (défaut = EP001).
- `comment_cards` (liste, EP003) : plusieurs cartes, `likes` = nombre RÉEL lu sur une capture, `author` facultatif.
- `sfx_gain` `{nom_du_bruitage: gain}` (EP004) : gain d'un bruitage pour CET épisode seulement
  (ex. `{"coin": 0.15}` ≈ −10 dB, le créateur trouvait les pièces trop fortes) ; défaut 0,5.

Version « mixte » (EP003, quand le rendu HD ne peut pas finir à temps) : rendre la fin en basse
résolution, créer un dossier `RENDERS/<EP>/frames_mix/` de liens (images HD puis images basse résolution),
puis `edit_video.py --episode <EP> --hd --frames-dir frames_mix` → `…_FINAL_MIXTE.mp4` (les images basse
résolution sont agrandies sans lissage ; n'écrase pas la version HD).

## 10. Contrôle qualité

```bash
$PV SCRIPTS/qa_check.py --episode EP002
```
Résolution 1080×1920, 9:16, durée 61–89 s (cible 75–80), H.264/AAC 48 kHz, synchro audio/vidéo,
−14 LUFS ±1, crête ≤ −1 dBTP, voix Nolan présente, sous-titres, continuité du village, éléments
précédents conservés (dont la voix : identifiant de `VOICE_CONFIG.json`). Verdict **PUBLIABLE** seulement si tout passe. Regarder aussi la vidéo en entier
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

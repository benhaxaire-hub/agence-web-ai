# PIXELVIL — JOURNAL DES MODIFICATIONS

Ne jamais supprimer d'entrée. Format : date · épisode · modification · raison · fichiers · retours en arrière.

## 2026-12-03 · EP000 (genèse) / EP001

### Création du projet
- **Modification** : architecture complète `PIXELVIL/`, bibliothèque `SCRIPTS/pvlib/`, configuration, documentation.
- **Raison** : lancement de la série.
- **Fichiers** : tout le dossier `PIXELVIL/`.

### Genèse du monde (`create_world.py`, exécuté une seule fois)
- **Modification** : île flottante voxel 52×52 (rivière, étang-source, colline, cascade), 280 éléments de nature
  (`nat_0001`–`nat_0280`), maison abandonnée `bld_0001` en (8.5, 9.5), chemin `path_0001`, terrains réservés
  `site_A` (2, 12), `site_B` (14, 6.5), `site_C` (11.08, −2.71, rot −153.4°), 5 Mofus fondateurs
  `mofu_0001`–`mofu_0005` (Champi, Feuillette, Galet, Braise, Plouf).
- **Raison** : décor de départ décrit dans le cahier des charges (forêt, rivière, terrain presque vide, maison abandonnée).
- **Fichiers** : `WORLD/village.blend`, `village_state.json`, `terrain_grid.json`, `camera_reference.json`,
  `world_manifest.json`, `HISTORY/states/state_after_EP000_genesis.json`.
- **Retours en arrière** : avant validation de la genèse, le monde a été régénéré une fois (correction de
  l'inclinaison du toit, lumière, cascade) — aucune version publiée n'existait.

### Incident de test (corrigé)
- **Modification** : l'arbre `nat_0005` a été déplacé de +1 m en Y dans `WORLD/village.blend` par une commande
  de test lancée par erreur dans le dossier officiel (copie de test échouée faute de `rsync`).
- **Détection** : `validate_world.py` (« DÉPLACÉ : nat_0005 ») ; l'ajout de bâtiment qui suivait a été refusé.
- **Retour en arrière** : position restaurée depuis `village_state.json` ([-5.5, -17.5, 0]) ; validation OK.
  Les tests se font désormais uniquement dans une copie, avec chemins absolus.

### EP001 — « J'ai créé un village... et vous allez décider de son avenir. »
- **Modification** : aucune modification permanente du village pendant l'épisode (scène d'épisode séparée :
  porte animée, hologrammes des 3 projets, cadres au sol, effets — tous temporaires).
- **Fichiers** : `EPISODES/EP001/*`, `AUDIO/MUSIC/theme_EP001.flac`, `AUDIO/SFX/*`, `EXPORTS/EP001/*`.
- **Vote** : 1 boulangerie (site_A) · 2 grande maison (site_B) · 3 moulin au bord de la rivière (site_C) —
  ouvert à la publication d'EP001.
- **Clôture (2026-12-04)** : `finalize_episode.py` → `HISTORY/states/state_after_EP001.json`,
  `HISTORY/backups/village_after_EP001.blend`, `WORLD/village_backup.blend`, manifeste mis à jour.
  `validate_world.py` : OK. Vidéo : `PIXELVIL_EP001_APERCU_SANS_VOIX.mp4` — **NON PUBLIABLE** (voix Nolan
  bloquée, HTTP 402) ; tous les autres contrôles qualité passent.

### 2026-12-04 — Changement de voix officielle (autorisé) et version finale EP001
- **Modification** : voix officielle ElevenLabs « Nolan - Dynamic advertising » (bloquée, 402) remplacée par
  Higgsfield « Nolan » (`f6220329-670e-59b3-81c4-3583926c577e`, `text2speech_v2` / `elevenlabs`).
- **Autorisation** : propriétaire du projet, 2026-12-04 (« Nolan higgsfield »), après avoir été informé que
  ce n'est pas forcément la même voix. Ancienne configuration archivée dans `VOICE_CONFIG.json > previous_voices`.
- **Fichiers** : `VOICE_CONFIG.json`, `SCRIPTS/generate_voice.py` (`--import-higgsfield`), `edit_video.py`
  (voix lue dans la sélection), `qa_check.py` (contrôle par identifiant), `AUDIO/VOICES/EP001/*`,
  `EXPORTS/EP001/PIXELVIL_EP001_FINAL.mp4/.srt`.
- **Résultat** : contrôle qualité **PUBLIABLE** ; clôture relancée (`state_after_EP001.json`, sauvegardes).
  Village inchangé, validation OK.

### 2026-12-04 — Voix Nolan v2 : plus aiguë et plus expressive
- **Modification** : réglage vocal (même voix Nolan, même preset) : `text2speech_v2` → `seed_audio_1_5` avec
  `voice_style` enthousiaste et `pitch_rate 2`. Narration EP001 régénérée (`AUDIO/VOICES/EP001/higgsfield_v2/`).
- **Raison** : retour du propriétaire (« pas assez expressive et trop grave ») ; essai A retenu.
- **Fichiers** : `VOICE_CONFIG.json` (ancien réglage dans `previous_model_settings`), `generate_voice.py`
  (`--hf-dir`, meilleur calage des mots), `EXPORTS/EP001/PIXELVIL_EP001_FINAL.mp4/.srt` (remplacés ; v1 dans Git).
- **Résultat** : contrôle qualité PUBLIABLE ; village inchangé, validation OK.

### 2026-12-04 — Voix Nolan v3 : débit plus rapide
- **Modification** : `speech_rate 40` ajouté au réglage vocal (même voix, même style, même hauteur) ; import qui
  préfère la prise la plus courte. Narration EP001 régénérée (`AUDIO/VOICES/EP001/higgsfield_v3/`).
- **Raison** : retour du propriétaire (« la voix ne parle pas assez vite ») ; essais +20/+40 mesurés.
- **Fichiers** : `VOICE_CONFIG.json`, `SCRIPTS/generate_voice.py`, `EXPORTS/EP001/PIXELVIL_EP001_FINAL.mp4/.srt`.
- **Résultat** : 17,3 lettres/s ; contrôle qualité PUBLIABLE ; village inchangé, validation OK.

## 2026-12-05 · EP002 — « Vous avez demandé un parc aquatique... mais la caisse est presque vide ! »

### Demande communautaire
- Commentaire le plus liké sous l'EP001 (transmis par le propriétaire) : **@Rbz04ⵣ 🎭** « Un Park aquatique au
  départ de la rivière » — nombre de likes non communiqué (rien d'affiché ni d'inventé). Hors des 3 options :
  la règle « le commentaire le plus liké décide » prime ; terrains A/B/C laissés libres.
- Consigne : expliquer qu'il manque de l'argent et qu'il faut beaucoup d'abonnés. 6 abonnés, pseudos inconnus.

### Village (ajouts uniquement, sauvegarde + contrôle automatiques)
- **`bld_0002`** « Le parc aquatique de la source », type `water_park_stage1`, (−11, 12.5, 0), statut
  « en chantier (étape 1) » — posé sur l'étang-source (seule emprise libre ; aucune nature touchée).
  Sauvegarde : `HISTORY/backups/village_before_EP002_bld_0002.blend`.
- **`mofu_0006`–`mofu_0011`** « Abonné n°1 » à « Abonné n°6 » (`owner: null`), placement automatique.
  Sauvegarde : `HISTORY/backups/village_before_EP002_mofus.blend`.
- Aucun élément déplacé, modifié ou supprimé ; palette inchangée ; validation OK ; manifeste complété
  (nouveaux maillages/matériaux seulement).

### Scripts (ajouts compatibles, EP001 reproductible à l'identique)
- `pvlib/models.py` : nouveau modèle `water_park_stage1` (aucune fonction existante modifiée).
- `add_building.py --status` ; `add_character.py --anonymous N`.
- `edit_video.py` : `comment_card`, `gauge` (+ plages `hidden`), étiquettes `t1`/`scale`, `cta` configurable,
  polices de secours (DejaVu Sans, Noto Color Emoji) pour « ⵣ » et les emoji.
- `generate_sound.py` : bruitages ajoutés `coin`, `sad` (`--additions`) ; musique EP002. Anciens sons identiques (MD5).
- `generate_voice.py` : champ `speak` (texte prononcé ≠ texte affiché).
- `finalize_episode.py` : archive le vote précédent dans `vote_history`.

### Règle d'histoire introduite
- Caisse du village : chaque nouveau Mofu (abonné) apporte une pièce ; jauge sans chiffre. Le grand toboggan
  sera terminé plus tard (nouveau type `water_park_stage2`, jamais modifier l'étape 1).

### Production
- Voix Nolan v3 (inchangée) : 32 prises (~10 crédits). Rendu 1 848 images ; images 86–288 puis 883–1225
  re-rendues après corrections de cadrage (carte du commentaire, tirelire masquée par un buisson).
- Incident : un test de montage de 12 s a été commité sous le nom FINAL (commit f5767bd) → retiré aussitôt (390d822).
- **Résultat** : `EXPORTS/EP002/PIXELVIL_EP002_FINAL.mp4` — 77,0 s, −14,0 LUFS, −1,4 dBTP — contrôle qualité
  **PUBLIABLE** ; clôture : `state_after_EP002.json`, `village_after_EP002.blend`.

### 2026-12-05 — Règle « caisse du village » validée
- **Modification** : la règle d'histoire de l'EP002 (« chaque nouveau Mofu = une pièce dans la caisse du
  village », jauge sans chiffre) devient une règle permanente de la série.
- **Raison** : validation du propriétaire (« je valide la règle des pièces »).
- **Fichiers** : `PROJECT_MEMORY.md` (§ 1, § 14, § 15), `HISTORY/EP002_REPORT.md`, `EPISODES/EP002/episode.json`
  (métadonnée seulement ; vidéo et village inchangés).

### 2026-12-06 — EP002 en HD (rendu natif 1080×1920)
- **Modification** : nouveau mode de rendu HD (`render_episode.py --hd`, `edit_video.py --hd`, `render_hd` dans
  `CONFIG/project_config.json`) ; EP002 entièrement re-rendu en 1080×1920 natif → `EXPORTS/EP002/PIXELVIL_EP002_FINAL_HD.mp4`.
- **Raison** : demande du propriétaire (« c'est pixelisé un peu flou »).
- **Fichiers** : `SCRIPTS/render_episode.py`, `SCRIPTS/edit_video.py`, `CONFIG/project_config.json`, `.gitignore`,
  `PROJECT_MEMORY.md` (§ 2, § 7, § 12), `PRODUCTION_GUIDE.md`, `HISTORY/EP002_REPORT.md` (§ 10),
  `EXPORTS/EP002/EP002_QA.json` et `EP002_edit_report.json` (désormais ceux de la version HD).
- **Inchangé** : village, palette, textures, proportions, caméra, scène d'épisode, audio. L'export basse
  résolution `PIXELVIL_EP002_FINAL.mp4` est conservé ; l'EP001 reste reproductible au bit près.
- **Retours en arrière** : aucun.

### 2026-12-06 — EP003 « La caisse déborde : le toboggan géant... et le champ d'Assya ! »
- **Ajouts permanents** : 13 Mofus « Abonné n°7 » à « Abonné n°19 » (19 abonnés) ; `bld_0003` toboggan géant
  (parc aquatique, étape 2, type `water_park_stage2`) ; `bld_0004` « Le champ d'Assya » (type `crop_field_stage1`,
  presque fini, terrain B). Aucun élément modifié, déplacé ou supprimé.
- **Raison** : données du propriétaire (captures TikTok) — 13 nouveaux abonnés = assez de pièces pour finir le
  parc ; commentaire le plus liké de @assya.sr (3 likes) ; consigne « plus viral » (recherche, voir rapport § 1).
- **Scripts** : `pvlib/models.py` (ajouts), `add_character.py` (`keepout`), `edit_video.py` (`comment_cards`,
  `likes`, version mixte `--frames-dir`), `generate_sound.py` (musique EP003), `.gitignore`.
- **Production** : voix Nolan v3 inchangée (34 prises). Rendu HD interrompu à l'image 738 pour tenir l'heure de
  publication ; fin en basse résolution sur choix du propriétaire.
- **Résultat** : `EXPORTS/EP003/PIXELVIL_EP003_FINAL_MIXTE.mp4` — 64,0 s, −14,1 LUFS, −1,4 dBTP — **PUBLIABLE** ;
  clôture : `state_after_EP003.json`, `village_after_EP003.blend`. Rapport : `HISTORY/EP003_REPORT.md`.


### 2026-12-07 — EP004 « Tu t'abonnes, tu tombes du ciel ! Le champ d'Assya est fini... et Champi tombe à l'eau »
- **Ajouts permanents** : 3 Mofus « Abonné n°20 » à « Abonné n°22 » (22 abonnés) ; `bld_0005` champ d'Assya
  étape 2 (type `crop_field_stage2`, complète `bld_0004` sans le modifier) ; `bld_0006` pont de la rivière,
  étape 1 (type `bridge_stage1`, idée de M' 🧞).
- **Modifications autorisées** (statut uniquement) : `bld_0004` → « terminé (complété par bld_0005) » ;
  `site_B` → « construit (bld_0004 + bld_0005) ». Sauvegarde avant : `HISTORY/backups/village_state_before_EP004_status.json`.
  Aucun élément déplacé ou supprimé.
- **Raison** : données du propriétaire (capture du 2026-12-07) — 3 nouveaux abonnés = 3 pièces ; 0 commentaire
  sous l'EP003 malgré 13,6 K vues → épisode orienté conversion (recherche, voir rapport § 1–2) ; pièces trop fortes.
- **Scripts** : `pvlib/models.py` (ajouts), `edit_video.py` (`sfx_gain` par épisode), `generate_sound.py`
  (musique EP004), `.gitignore`.
- **Production** : voix Nolan v3 inchangée (32 prises). Rendu HD interrompu à l'image 1236 pour tenir 17 h 30 ;
  fin en basse résolution (version mixte).
- **Résultat** : `EXPORTS/EP004/PIXELVIL_EP004_FINAL_MIXTE.mp4` — 63,5 s, −14,1 LUFS, −1,2 dBTP — **PUBLIABLE** ;
  clôture : `state_after_EP004.json`, `village_after_EP004.blend`. Rapport : `HISTORY/EP004_REPORT.md`.

### 2026-12-09 — EP005 « Tout le monde finit le pont... et de l'autre côté, un œuf géant ! »
- **Ajouts permanents** : 2 Mofus « Abonné n°23 » et « Abonné n°24 » (24 abonnés) ; `bld_0007` pont, étape 2
  (type `bridge_stage2`, complète `bld_0006` sans le modifier) ; `bld_0008` « L'œuf mystère » (type `mystery_egg`,
  autre rive, pas encore éclos).
- **Modification autorisée** (statut uniquement) : `bld_0006` → « terminé (complété par bld_0007) ».
  Aucun élément déplacé ou supprimé.
- **Raison** : EP004 ≈ 70 vues et 0 abonné → recherche « ce que TikTok promeut » (rapport § 1) ; 2 nouveaux
  abonnés (TikTok Studio, 24 followers nets) ; histoire proposée par Claude (« Fais »), promesse d'abonnement
  gardée sur choix du créateur.
- **Scripts** : `pvlib/models.py` (ajouts), `generate_sound.py` (musique EP005), `.gitignore`.
- **Production** : voix Nolan v3 inchangée (32 prises, aucune échouée). Rendu HD complet, repris 2 fois après
  des redémarrages de l'environnement.
- **Résultat** : `EXPORTS/EP005/PIXELVIL_EP005_FINAL_HD.mp4` — 64,1 s, −14,1 LUFS, −1,4 dBTP — **PUBLIABLE** ;
  clôture : `state_after_EP005.json`, `village_after_EP005.blend`. Rapport : `HISTORY/EP005_REPORT.md`.

### 2026-12-11 — EP006 « L'œuf éclot : c'est un bébé dragon ! (et le village lui construit un bar à sirops) »
- **Ajouts permanents** : 4 Mofus « Abonné n°25 » à « Abonné n°28 » (28 abonnés) ; `bld_0009` coquille de l'œuf
  éclos (type `hatched_egg_shell`, dans le nid de `bld_0008`) ; `bld_0010` « Le bar à sirops » (type `syrup_bar`,
  (2.2, −3.1)) ; `bld_0011` « Le bébé dragon » (type `baby_dragon`, (4.0, −2.55), pas encore de nom).
- **Modification autorisée** : `bld_0008` — pièce `egg` masquée (pas supprimée) + statut « éclos (EP006) »
  (nouveau script `hide_part.py`, sauvegarde `village_before_EP006_hide_bld_0008__egg.blend`).
  Aucun élément déplacé ou supprimé.
- **Raison** : commentaire le plus liké sous l'EP005 « Un dragon » (userr_d69k, 1 like) + « Un bar » (Ethan.hct),
  repris à la demande du créateur ; 4 nouveaux abonnés (capture du profil, 28 followers). Accroche changée
  (l'œuf éclot dès l'image 1, promesse d'abonnement seulement à la fin) après le constat EP003 13,6 K vues /
  EP004-EP005 < 100 vues.
- **Scripts** : `pvlib/models.py` (ajouts), `hide_part.py` (nouveau), `generate_sound.py` (musique EP006).
- **Production** : voix Nolan v3 inchangée (17 prises, 1 par réplique). Version mixte demandée (« aujourd'hui ») :
  HD native 0–4,1 s (images 1–100), basse résolution ensuite.
- **Résultat** : `EXPORTS/EP006/PIXELVIL_EP006_FINAL_MIXTE.mp4` — 63,1 s, −14,1 LUFS, −1,2 dBTP — **PUBLIABLE** ;
  clôture : `state_after_EP006.json`, `village_after_EP006.blend`. Rapport : `HISTORY/EP006_REPORT.md`.

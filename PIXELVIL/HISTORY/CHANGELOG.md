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

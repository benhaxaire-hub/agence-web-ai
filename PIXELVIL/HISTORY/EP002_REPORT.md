# EP002 — RAPPORT DE PRODUCTION

**Titre** : « Vous avez demandé un parc aquatique... mais la caisse est presque vide ! »
**Date** : 2026-12-05 · **Statut** : **PUBLIABLE** — **version à publier : `EXPORTS/EP002/PIXELVIL_EP002_FINAL_HD.mp4`**
(rendu natif HD, contrôle qualité du 2026-12-06). Première version basse résolution conservée :
`EXPORTS/EP002/PIXELVIL_EP002_FINAL.mp4` (contrôle qualité du 2026-12-05).
**Demande communautaire** : commentaire le plus liké sous l'EP001, de **@Rbz04ⵣ 🎭** :
« Un Park aquatique au départ de la rivière » (nombre de likes **non communiqué** : rien d'affiché ni d'inventé).
Hors des 3 options proposées dans l'EP001 : la règle « le commentaire le plus liké décide » prime ;
les terrains `site_A/B/C` restent libres.
**Consigne du propriétaire** : faire comprendre qu'il manque un peu d'argent et qu'il faut beaucoup d'abonnés.
**Abonnés** : 6 à ce jour, pseudos non communiqués → 6 Mofus « Abonné n°1 » à « Abonné n°6 » (choix du propriétaire).

## 1. Scénario (réalisé)

| Temps | Image | Voix (repère) |
|---|---|---|
| 0–3,6 s | Vue large de l'île, plongée vers l'étang à la source de la rivière (encore vide). « VOUS L'AVEZ DEMANDÉ... » | L01 0,3 |
| 3,6–11,6 s | Au village : carte « LE COMMENTAIRE LE PLUS LIKÉ — @Rbz04ⵣ 🎭 — « Un Park aquatique au départ de la rivière » ». Les fondateurs s'emballent, Plouf saute plus haut que tout le monde. | L02 4,2 · L03 7,9 |
| 11,6–22,3 s | À la source : le parc aquatique sort de terre (13,5 s, étincelles, poussière). « LE PARC AQUATIQUE ! ». Plouf arrive en bondissant, plonge dans le bassin (éclaboussures) et flotte, bulle « YOUPI ! ». | L04 12,2 · L05 18,4 |
| 22,3–36,8 s | Au village : « 6 ABONNÉS = 6 MOFUS ! », les 6 nouveaux Mofus apparaissent un par un (26,0 → 28,0) avec étiquettes « 1 ABONNÉ » … « 6 ABONNÉ » ; ils penchent la tête (pas encore de nom) puis sautent. | L06 22,6 · L07 25,7 · L08 31,2 |
| 36,8–51 s | Au chantier : Champi regarde la tour inachevée (« ? »), une tirelire apparaît, il la secoue : une seule pièce tombe. Jauge « CAISSE DU VILLAGE — PRESQUE VIDE ! » (sans chiffre). Gros plan sur le toboggan troué : « LE TOBOGGAN ATTENDRA... », bulle « OH NON... », trombone triste, Champi et Plouf s'affaissent. | L09 37,0 · L10 39,6 · L11 45,8 |
| 51–64 s | Au village : « 1 MOFU = 1 PIÈCE ! » — chaque nouvel abonné saute et une pièce jaillit (6 tintements), la jauge remonte un peu. « ABONNE-TOI POUR AIDER ! » ; une case libre s'illumine : « ? TON MOFU ICI ? » ; tout le monde saute. | L12 51,2 · L13 57,2 |
| 64–77 s | Plan large : le parc à la source + le village. « QU'EST-CE QU'ON AJOUTE ? » → « À VOUS DE DÉCIDER ! », signature sonore, « TON IDÉE EN COMMENTAIRE + ABONNE-TOI ! ». | L14 64,4 · L15 67,6 · L16 71,2 |

## 2. Règle d'histoire introduite (à garder dans les épisodes suivants) — **validée par le propriétaire le 2026-12-05**
- **Caisse du village** : chaque nouveau Mofu (= chaque nouvel abonné) apporte une pièce. Jauge visuelle, **jamais de chiffre ni d'objectif chiffré**.
- **Parc aquatique** `bld_0002` : étape 1 (bassin + tour inachevée + toboggan troué). Le grand toboggan sera
  terminé dans un épisode futur, quand la communauté aura grandi (nouveau type `water_park_stage2`, jamais
  modifier `water_park_stage1`).

## 3. Éléments créés (permanents)
- `bld_0002` « Le parc aquatique de la source » — type `water_park_stage1`, position (−11, 12.5, 0), rot 0,
  statut « en chantier (étape 1) ». Posé sur l'étang-source : seule emprise 4×4 m libre de toute nature,
  site, bâtiment ou Mofu (aucun arbre/rocher/roseau touché). Couleurs : uniquement des clés EXISTANTES de la
  palette (palette inchangée).
- Mofus `mofu_0006` à `mofu_0011` « Abonné n°1 » à « Abonné n°6 » (`owner: null`, `anonymous_index` 1–6) :
  n°1 caillou (8.09, 4.94), n°2 goutte (9.01, 3.85), n°3 champignon (7.63, 3.12), n°4 caillou (4.91, 6.13),
  n°5 feuille (5.11, 8.01), n°6 caillou (8.79, 2.49). Apparence dérivée de façon stable du numéro.

## 4. Éléments modifiés / supprimés / déplacés
Aucun. (`authorized_changes` : ajouts seulement.)

## 5. Éléments temporaires (scène d'épisode uniquement)
Caméra `CAM_EP002`, apparition animée du parc (échelle, dans la scène d'épisode seulement), tirelire
`EP002_piggy`, 7 pièces, repère « ton Mofu ici » (case libre calculée par la même règle que `add_character.py`),
gerbes d'étincelles / éclaboussures / poussière.

## 6. Scripts utilisés / modifiés
- Nouveaux réglages : `add_building.py --status`, `add_character.py --anonymous N`.
- `pvlib/models.py` : AJOUT de `water_park_stage1` (+ `_slide_segment`) ; aucune fonction existante modifiée.
- `edit_video.py` : carte du commentaire (`comment_card`, polices de secours DejaVu Sans / Noto Color Emoji
  pour « ⵣ » et « 🎭 »), jauge (`gauge`), étiquettes `t1`/`scale`, `cta` configurable — EP001 inchangé par défaut.
- `generate_sound.py` : bruitages ajoutés `coin`, `sad` (`--additions`, les anciens sons sont identiques —
  vérifié par somme MD5) ; musique `EPISODE_MUSIC["EP002"]` (même thème, 112 BPM, Fa majeur, signature).
- `generate_voice.py` : champ `speak` (prononciation) distinct du texte affiché.
- `finalize_episode.py` : archive le vote précédent et son résultat dans `vote_history`.
- Chaîne : `add_building.py` → `add_character.py` → `animate_scene.py` → `render_episode.py` →
  `generate_sound.py --additions --music EP002` → voix Higgsfield → `generate_voice.py --import-higgsfield` →
  `edit_video.py` → `qa_check.py` → `finalize_episode.py`.

## 7. Paramètres vocaux
Voix officielle inchangée : Higgsfield « Nolan » `f6220329-670e-59b3-81c4-3583926c577e`, `seed_audio_1_5`,
`voice_style` officiel, `pitch_rate 2`, `speech_rate 40`, mp3. 16 répliques × 2 prises = 32 prises
(~10 crédits ; solde avant : 49,66). Prise la plus courte qui tient dans son créneau
(`AUDIO/VOICES/EP002/voice_selection.json`). L02 : texte affiché « Rbz04 », texte prononcé
« Erre-Bé-Zède zéro quatre » (champ `speak`) — **prononciation à vérifier à l'oreille**.

## 8. Fichiers générés et contrôle qualité
### Fichiers générés
- `EXPORTS/EP002/PIXELVIL_EP002_FINAL.mp4` (1080×1920, 77,0 s, H.264 + AAC 48 kHz) et `.srt`.
- `EXPORTS/EP002/EP002_QA.json`, `EP002_validate.json`, `EP002_edit_report.json`, `EP002_mix.wav`.
- `EPISODES/EP002/` : `episode.json`, `choreography.py`, `EP002_scene.blend`, `tracks.json`, `sfx_events.json`.
- `AUDIO/VOICES/EP002/higgsfield_v3/` (32 prises + `jobs.json`), `AUDIO/VOICES/EP002/voice_selection.json`.
  Prises retenues : L01 t2, L02 t2, L03 t1, L04 t2, L05 t1, L06 t1, L07 t1, L08 t2, L09 t1, L10 t1, L11 t2,
  L12 t1, L13 t2, L14 t1, L15 t2, L16 t1.
- `AUDIO/MUSIC/theme_EP002.flac`, `AUDIO/SFX/coin.wav`, `AUDIO/SFX/sad.wav`.
- Sauvegardes : `HISTORY/backups/village_before_EP002_bld_0002.blend`, `village_before_EP002_mofus.blend`,
  `village_after_EP002.blend` (= `WORLD/village_backup.blend`) ; états `HISTORY/states/state_before_EP002_*.json`,
  `state_after_EP002.json`.

### Contrôle qualité (`qa_check.py`, 2026-12-05) — **PUBLIABLE**
Résolution 1080×1920 (9:16) · durée 77,00 s (cible 75–80) · H.264 yuv420p · AAC 48 kHz · synchro audio/vidéo
77,00/77,00 s · −14,0 LUFS · crête −1,4 dBTP · voix officielle Nolan/Higgsfield · sous-titres générés ·
décalage voix/image max 0,00 s · `validate_world` OK · aucun bâtiment ni Mofu supprimé.

### Vérification visuelle
Planche de 16 images de la vidéo finale contrôlée (titres, carte du commentaire, étiquettes, jauge, bulles,
plan final + appel à l'action). La voix n'a **pas** pu être écoutée ici : prononciation de « Rbz04 »
(L02) et naturel général à valider à l'oreille par le propriétaire.

### État du village après l'épisode
2 bâtiments (`bld_0001` abandonnée, `bld_0002` en chantier étape 1), 11 Mofus, 280 éléments de nature,
terrains A/B/C libres. Vote EP001 archivé dans `vote_history` (résolu en EP002 par le commentaire gagnant).
Nouveau vote : « Qu'est-ce qu'on ajoute ensuite à Pixelvil ? » (libre) + noms des 6 Mofus « Abonné n°k ».

## 9. Problèmes et solutions
| Problème | Solution |
|---|---|
| Palette verrouillée : ajouter des couleurs aurait changé son empreinte | Parc construit uniquement avec des couleurs existantes (`accessory_3` turquoise pour l'eau du bassin, etc.) |
| Toboggan vu de face (il descendait vers la caméra) | Réorienté vers +X : vu de profil, trou bien lisible |
| Carte du commentaire puis sous-titres masquant les Mofus | Carte remontée (y 600) et plan recadré : Mofus entre la carte et les sous-titres ; images 86–288 re-rendues |
| Étiquettes « ABONNÉ » trop hautes (ambiguës) et n°5 sous le titre | Ancrage abaissé (0,8 m), titre raccourci, bulle « ? » superflue retirée (pistes 2D seulement) |
| Plouf immergé dans le bassin | Remonte à la surface après le plongeon (flotte) |
| `getbbox(embedded_color=…)` non supporté par Pillow | Emoji rendu puis recadré à sa boîte réelle |
| Test de montage de 12 s commité sous le nom FINAL | Retiré immédiatement (commit 390d822) |

## 10. Version HD (2026-12-06)
- **Demande du propriétaire** : « Augmente la qualité de la vidéo c'est pixelisé un peu flou ».
- **Cause** : l'image était rendue en 360×640 puis agrandie ×3 au plus proche voisin (gros pixels, bords en
  escalier, détails flous à l'échelle d'un téléphone).
- **Solution** : nouveau mode `--hd` (`render_episode.py`, `edit_video.py`, `CONFIG/project_config.json`
  → `render_hd`) : rendu Blender **natif 1080×1920**, ciel dessiné directement en HD, aucun agrandissement.
  Même scène d'épisode, même monde, même caméra, mêmes animations, même son, mêmes voix, mêmes textes :
  seule la définition de l'image change. Le mode basse résolution reste identique au bit près (EP001).
- **Réglages** : 12 échantillons (comparaison 12 / 20 sur l'image 700 : écart moyen 0,25/255, invisible).
- **Rendu** : 1 848 images, 11–30 s/image selon les plans (≈ 10 h au total). Incident : le conteneur s'est
  mis en veille pendant une pause de session et a interrompu le rendu à l'image 607 ; aucune image abîmée
  (toutes vérifiées), reprise à l'image 608.
- **Résultat** : `PIXELVIL_EP002_FINAL_HD.mp4` (+ `.srt`) — 1080×1920, 77,0 s, 47,6 Mo (plus léger que la
  version basse résolution : les bords en escalier coûtaient cher à l'encodage), −14,0 LUFS, −1,4 dBTP,
  décalage voix 0,00 s, `validate_world` OK — **PUBLIABLE**. Planche de 16 images vérifiée : titres, carte
  du commentaire, étiquettes, jauge, bulles, sous-titres et appel à l'action identiques à la version validée.

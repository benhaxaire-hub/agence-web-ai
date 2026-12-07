# PIXELVIL — MÉMOIRE PERMANENTE DU PROJET

> **À lire en premier à chaque session.** Ce fichier est la mémoire centrale : il doit toujours
> correspondre à la réalité des fichiers. Ordre de lecture obligatoire au démarrage :
> 1. `PROJECT_MEMORY.md` (ce fichier) · 2. `PRODUCTION_GUIDE.md` · 3. dernier `HISTORY/EPxxx_REPORT.md`
> · 4. `HISTORY/CHANGELOG.md` · 5. `WORLD/village_state.json` · 6. `python SCRIPTS/validate_world.py`
> · 7. `ls SCRIPTS/` · 8. versions logicielles (§ 5) · 9. dernière version validée (§ 13).

Dernière mise à jour : 2026-12-03 (session 1 : genèse du monde + EP001).

---

## 1. Concept

**PIXELVIL** est une série TikTok communautaire : un petit village fantastique en **pixel art 3D
isométrique**, posé sur une **île flottante dans le ciel**, peuplé de créatures non humaines, les
**MOFUS**. Chaque abonné peut devenir un habitant (son propre Mofu, à son pseudonyme).

Boucle communautaire : chaque épisode se termine par une question → les spectateurs proposent en
commentaire → **le commentaire le plus liké devient le sujet de l'épisode suivant** → le village
évolue réellement et définitivement (fichiers `WORLD/`).

**Règle de la caisse du village** (introduite en EP002, **validée par le propriétaire le 2026-12-05**) :
chaque nouveau Mofu (= chaque nouvel abonné) apporte **une pièce** dans la caisse du village. Les gros projets
(ex. le grand toboggan du parc aquatique `bld_0002`) avancent quand la caisse se remplit. Toujours une jauge
visuelle **sans chiffre ni objectif chiffré**, jamais de montant inventé ; s'abonner reste gratuit (aucun
appel au don ou à l'achat). La jauge n'avance que d'après le nombre d'abonnés réellement communiqué.

Les cinq espèces de Mofus (proportions verrouillées, `pvlib/models.py > SPECIES_SPEC`) :

| Espèce | Silhouette | Fondateur (EP001) | Personnalité |
|---|---|---|---|
| champignon | chapeau rouge à pois sur corps crème | **Champi** (`mofu_0001`) | curieux et courageux, toujours le premier à explorer |
| feuille | boule verte + pousse à 2 feuilles | **Feuillette** (`mofu_0002`, fleur) | douce et rêveuse, adore les fleurs |
| caillou | galet facetté gris + mousse | **Galet** (`mofu_0003`) | calme et solide, lent mais fiable |
| flamme | goutte orange + pointe de feu animée | **Braise** (`mofu_0004`, écharpe) | survoltée, s'enthousiasme pour tout |
| goutte | goutte d'eau bleue brillante | **Plouf** (`mofu_0005`, nœud) | farceur, adore la rivière |

Planche officielle : `ASSETS/MOFUS/mofus_lineup.png`. Les 5 fondateurs sont des personnages
officiels (`owner: null`, `role: fondateur`) ; les abonnés auront `role: habitant`.

## 2. Direction artistique (CONSTANTE — ne pas changer)

- **Netteté — mode HD (décision du propriétaire, 2026-12-05 : « c'est pixelisé un peu flou »)** : à partir
  de l'EP002, rendu Blender **natif 1080×1920** (`render_episode.py --hd`, `edit_video.py --hd`, réglages
  `CONFIG/project_config.json` → `render_hd`), sans agrandissement. Le monde, la palette, les textures, les
  proportions, la caméra et le style voxel restent strictement identiques : seule la définition change.
- Mode historique (EP001) : rendu 360×640 agrandi ×3 au plus proche voisin. Conservé pour la
  reproductibilité de l'EP001 (sortie bit à bit identique, vérifiée) ; ne plus l'utiliser sans accord.
- Monde **voxel** (cases de 1 m) : terrain en colonnes, arbres en cubes empilés, maisons en planches.
  Mofus arrondis et expressifs (grands yeux noirs avec reflet, joues roses, petits pieds).
- **Vue isométrique** orthographique : inclinaison 57°, lacet 45° (`WORLD/camera_reference.json`).
- **Île flottante** dans un ciel bleu dégradé avec nuages pixel qui dérivent ; rivière qui se jette
  dans le vide en **cascade** ; dessous de l'île en strates (herbe → terre → terre sombre → roche).
- Lumière chaude de fin d'après-midi : soleil (1.0, 0.92, 0.78) force 4.6, ambiance ciel (0.58, 0.74, 1.0) 0.6.
- Couleurs douces et lumineuses : **palette officielle** `SCRIPTS/pvlib/palette.py`
  (copie lisible `ASSETS/MATERIALS/palette_officielle.png/.json`). On peut AJOUTER des couleurs,
  jamais modifier une valeur existante (empreinte contrôlée par `validate_world.py`).
- Typographie : **Pixelify Sans Bold** (titres, sous-titres, étiquettes), contour violet nuit `#221834`,
  ombre portée ; mot prononcé en **jaune `#FFD54A`**. Licence OFL (`ASSETS/FONTS/`).
- Projets de construction (votes) : bâtiment en **« fantôme » translucide** de ses vraies couleurs,
  teinté par la couleur de l'option, posé dans un **cadre lumineux au sol**, avec étiquette numérotée.
  Couleurs d'options EP001 : 1 or `#FFCF6B`, 2 cyan `#8EEAFF`, 3 vert `#A8F08A`.

## 3. Règles de continuité (monde persistant)

PIXELVIL est **un seul village** qui grandit. Références officielles :
- `WORLD/village.blend` = référence **visuelle** (scène Blender sans aucune animation) ;
- `WORLD/village_state.json` = référence des **données** (chaque élément, id stable, position, origine) ;
- `WORLD/terrain_grid.json` = terrain figé (hauteurs, surfaces, rivière). **Jamais régénéré.**
- `WORLD/world_manifest.json` = empreintes (terrain, palette, maillages, matériaux).

Interdits : déplacer/supprimer un bâtiment, un arbre, la rivière ; changer le terrain, les
proportions des Mofus, les textures, la palette ; reconstruire un élément existant ; remplacer un
modèle par une nouvelle interprétation. Exception : décision explicite de la communauté ou
événement narratif validé, à déclarer dans `authorized_changes` de `EPISODES/EPxxx/episode.json`.

Séparation stricte :
- **permanent** → `village.blend` + `village_state.json` (bâtiments, nature, Mofus, chemins, sites) ;
- **temporaire / mise en scène / animations / événements** → uniquement `EPISODES/EPxxx/EPxxx_scene.blend`
  (collection `EPxxx_SCENE`). Le validateur refuse toute animation ou collection d'épisode dans le village.

Garde-fous automatiques : sauvegarde avant chaque modification (`HISTORY/backups/`,
`WORLD/village_backup.blend`, `HISTORY/states/`), contrôle après, **retour arrière automatique**
si un changement non autorisé est détecté (`pvlib/safety.py`).

## 4. Structure des fichiers

```
PIXELVIL/
  PROJECT_MEMORY.md  PRODUCTION_GUIDE.md  VOICE_CONFIG.json  .gitignore
  WORLD/      village.blend · village_backup.blend · village_state.json · terrain_grid.json
              camera_reference.json · world_manifest.json
  ASSETS/     MOFUS/ (mofus_library.blend, mofus_lineup.png) · BUILDINGS/ (buildings_library.blend)
              NATURE/ (nature_library.blend) · MATERIALS/ (palette) · FONTS/ (OFL)
              ANIMATIONS/ · ENVIRONMENTS/ (voir README de chaque dossier)
  EPISODES/   EP001/ episode.json · choreography.py · EP001_scene.blend · tracks.json · sfx_events.json
  AUDIO/      VOICES/EPxxx/ · MUSIC/ (theme_EPxxx.flac, pixelvil_jingle.wav) · SFX/ (*.wav, ambience_village.flac)
  RENDERS/    EPxxx/frames/*.png (NON versionnées, régénérables) · tests/
  EXPORTS/    EPxxx/ PIXELVIL_EPxxx_<FINAL|APERCU_SANS_VOIX>.mp4 + .srt, mix, QA, rapports
  HISTORY/    CHANGELOG.md · EPxxx_REPORT.md · backups/ · states/
  SCRIPTS/    create_world.py add_building.py add_character.py animate_scene.py render_episode.py
              generate_voice.py generate_sound.py edit_video.py validate_world.py qa_check.py
              finalize_episode.py export_assets.py preview_still.py · pvlib/ (bibliothèque commune)
  CONFIG/     project_config.json · voice_config.json (pointeur) · subscribers_template.csv
```
Ne jamais écraser un épisode précédent ; ne jamais supprimer d'anciennes sauvegardes.
Le dossier est versionné dans Git (dépôt `agence-web-ai`, dossier `PIXELVIL/`), branche de travail
`claude/dreamy-sagan-c1b4r6`. Les images intermédiaires (`RENDERS/*/frames`) ne sont pas versionnées.

## 5. Logiciels et versions (validés le 2026-12-03)

| Outil | Version | Rôle |
|---|---|---|
| Python | 3.13.18 | scripts |
| Blender (module `bpy`, pip) | **5.3.0** | modélisation, animation, rendu Cycles CPU |
| NumPy / Pillow / SciPy | 2.5.5 / 13.0.0 / 1.18.1 | audio, compositing |
| FFmpeg | 6.1.1 | décodage, mixage loudnorm, encodage H.264/AAC |
| ElevenLabs API | — | voix Nolan (accès API bloqué, voir § 9) |

Environnement : `python3 -m venv /opt/pixelvil-venv && /opt/pixelvil-venv/bin/pip install bpy==5.3.0 numpy pillow scipy`.
Tous les scripts se lancent avec `/opt/pixelvil-venv/bin/python SCRIPTS/<script>.py` depuis `PIXELVIL/`.
Sur un poste avec Blender installé, un script bpy peut aussi tourner via `blender -b --python SCRIPTS/<script>.py -- <args>`
(non testé ici). Machine de production actuelle : conteneur cloud, 4 CPU, 15 Go RAM, **sans GPU** :
seul Cycles CPU fonctionne en mode sans écran (EEVEE et Workbench échouent sans GPU).

## 6. Méthodes Blender (validées)

- Tous les modèles sont **générés par code** (`pvlib/models.py`) à partir de primitives (`pvlib/builder.py`,
  `MeshBuilder` : cubes, cylindres, icosphères, prismes) → un maillage multi-matériaux par modèle.
  Maillages partagés (`MESH_<type>_<variante>`) entre instances. Même code → même géométrie.
- Terrain : `pvlib/world.py > build_terrain` lit `terrain_grid.json` (grille 52×52, cases 1 m, origine −26) ;
  faces visibles seulement, bandes de matériaux sur les flancs. Eau : plan au niveau −0,15 + cascade.
- Collections : `PV_WORLD` (`PV_TERRAIN`, `PV_WATER`, `PV_NATURE`, `PV_BUILDINGS`), `PV_MOFUS`, `PV_SYSTEM`
  (soleil, caméra de référence). Épisodes : `EPxxx_SCENE`.
- Chaque objet permanent porte `pv_id` (= nom de l'objet), `pv_type`, `pv_added_in`, `pv_permanent`.
  Identifiants : `bld_0001…`, `nat_0001…`, `mofu_0001…`, `site_A…`, `terrain_main`, `river_main`, `waterfall_main`.
- Mofu = racine (Empty `mofu_xxxx`, position/rotation) → `__squash` (étirement) → `__body`, `__eyes`
  (clignement en Z), `__mouth` (ouverture en Z), `__tip` (flamme). Face avant = −Y local ;
  lacet 45° = face caméra.
- Bâtiments : face avant (porte) côté −Y local ; sous-objets animables (`bld_0001__door` charnière,
  `__wheel` du moulin, axe X local).
- Ajout de bâtiment : `add_building.py` (n'ajoute qu'un objet, ne reconstruit rien).

## 7. Rendu (`CONFIG/project_config.json`)

**Mode HD (par défaut depuis l'EP002)** : 1080×1920 natif, **12 échantillons** (rendu quasi identique à 20 :
écart moyen 0,25/255 mesuré) + débruitage OIDN, ~11–13 s/image sur 4 CPU (≈ 6 h pour 77 s), images dans
`RENDERS/<EP>/frames_hd/` (~2,5 Mo chacune). Le ciel est dessiné directement en 1080×1920 au montage.
**Mode historique (EP001)** : Cycles CPU · 360×640 · 24 i/s · 20 échantillons adaptatifs (seuil 0,05) + débruitage OIDN ·
filtre pixel 1,0 · rebonds max 4 (diffus 2, brillant 1) · fond transparent (ciel ajouté au montage) ·
gestion couleur « Standard » · ~1–2,5 s/image sur 4 CPU (≈ 45–70 min pour 76 s).
`render_episode.py` reprend là où il s'est arrêté (images existantes conservées).

## 8. Caméra

Caméra officielle `CAM_ISO_MAIN` (ne jamais modifier) : pivot (4, 2, 0), inclinaison 57°, lacet 45°,
orthographique, échelle 52, distance 90. Écran-droite = direction monde (+x,+y) ; on regarde vers (−x,+y).
Caméras d'épisode : `CAM_EPxxx` = même rig (pivot + caméra enfant), animé (cible, inclinaison, lacet,
échelle ortho). Coupes franches = clés `cut=True` (interpolation constante). Plan large de toute l'île :
cible (3.5, 1.5), échelle ~70–74.

## 9. Voix off — « Nolan » (Higgsfield) — voix officielle depuis le 2026-12-04

- **Voix officielle** : preset Higgsfield « Nolan », `voice_id f6220329-670e-59b3-81c4-3583926c577e`
  (`voice_type preset`), modèle `text2speech_v2`, variante `elevenlabs`. Autorisée par le propriétaire le
  2026-12-04 (« Nolan higgsfield ») après le blocage d'ElevenLabs. **Ce n'est pas** la voix ElevenLabs
  « Nolan - Dynamic advertising » (`xIS5V9lKfJu3LtLnlTVI`, archivée dans `VOICE_CONFIG.json > previous_voices`).
- **Réglage validé le 2026-12-04 (v2)** : modèle `seed_audio_1_5`, même preset Nolan, `voice_style` « Présentateur
  de dessin animé français, très joyeux et enthousiaste, souriant, intonations très variées, pas criard »,
  `pitch_rate 2`, `format mp3`. Motif : la v1 (`text2speech_v2`, sans réglage) était trop grave et peu expressive
  (F0 médiane 154 Hz → 207 Hz en v2). Essais comparés : `AUDIO/VOICES/EP001/tests_expressivite/essais.json`
  (B = pitch +4 si encore trop grave). Paramètres réels uniquement (`models_explore get seed_audio_1_5`).
- **v3 (2026-12-04, réglage actuel)** : + `speech_rate 40` (retour « ne parle pas assez vite » ; essais +20/+40 dans
  `AUDIO/VOICES/EP001/tests_debit/`) et sélection de la prise la plus COURTE (`selection_prefer: shortest`).
  Débit 12,2 → 17,3 lettres/s. Dossier `higgsfield_v3/`.
- **Méthode validée (EP001)** : génération avec les outils Higgsfield (`generate_audio_batch`, 1 requête par
  réplique et par prise, texte exact, ≤ 6 tâches simultanées) → téléchargement dans
  `AUDIO/VOICES/<EP>/higgsfield/` + `jobs.json` → `generate_voice.py --episode <EP> --import-higgsfield`
  --hf-dir higgsfield_v3` (choix de prise ; mots : ponctuation accrochée aux pauses proches, puis répartition sur
  le temps parlé). Coût : ~0,32 crédit/prise.
- Réseau : hôtes `d8j0ntlcm91z4.cloudfront.net`, `d1xarpci4ikg0w.cloudfront.net`, `cdn.higgsfield.ai`
  autorisés dans l'environnement `agence-web-ai`.
- **Écoute** : prises EP001 pas encore validées à l'oreille par le propriétaire.
- Le contrôle qualité vérifie que la vidéo porte l'identifiant de `VOICE_CONFIG.json > official_voice`.

## 10. Son (identité sonore)

Tout est **synthétisé** par `generate_sound.py` (aucun échantillon externe → aucun problème de droits) :
thème en Fa majeur 112 BPM (marimba, glockenspiel, basse pincée, nappe ; sections intro / wonder /
groove / curious / build / choice / finale), **signature « Pi-xel-vil ! » Do5–Fa5–La5–Do6**
(`AUDIO/MUSIC/pixelvil_jingle.wav`), bruitages (pop, pop_low, pop_fire, splash, hop, squeak, chirp,
creak, clatter, poof, ding, build, whoosh, whoosh_big), ambiance rivière + oiseaux.
Graines fixes : même commande → fichiers identiques. Mixage : voix premier plan (−17 dBFS RMS),
musique −21 dBFS RMS avec **ducking −9 dB** sous la voix, bruitages placés depuis `sfx_events.json`,
normalisation finale **−14 LUFS, crête −1,5 dBTP** (loudnorm 2 passes).

## 11. Montage (`edit_video.py`)

Ciel pixel + rendu RGBA → ×3 plus proche voisin → titres (pop élastique), badge épisode, sous-titres
dynamiques (blocs de 4 mots max, mot actif jaune et grossi), étiquettes de vote qui suivent les
bâtiments 3D (`tracks.json`), bulles (« ? », « ! », « VENEZ ! »), logo final PIXELVIL multicolore
ondulant, appel au vote « RÉPONDS 1, 2 OU 3 EN COMMENTAIRE ! ». H.264 CRF 17 yuv420p + AAC 192k.
Zone sûre TikTok : titres y≈420–470, sous-titres y≈1300, rien sous y≈1560 ni à droite de x≈900.
Sans voix → fichier `…_APERCU_SANS_VOIX.mp4` marqué « APERÇU SANS VOIX — NE PAS PUBLIER ».
Avec voix → `…_FINAL.mp4` ; la vidéo s'allonge automatiquement (dernier plan tenu) si la voix déborde,
plafonnée à 89 s.

## 12. Décisions techniques

1. Blender en module `bpy` (pip) : seul moyen d'avoir Blender dans ce conteneur sans GPU ni interface.
2. Rendu basse résolution + agrandissement plus proche voisin = look pixel art et rendu rapide (EP001).
   Remplacé le 2026-12-05 par le rendu natif HD 1080×1920 à la demande du propriétaire (image trop
   pixelisée/floue) ; 12 échantillons retenus après comparaison 12/20 (différence invisible, −40 % de temps).
3. Terrain figé dans un fichier JSON (et non régénéré par graine) pour garantir la persistance absolue.
4. Les modèles sont du code déterministe + empreintes géométriques dans le manifeste (détecte toute dérive).
5. Animations et éléments temporaires dans un fichier d'épisode séparé ; le village officiel n'est jamais
   enregistré par les scripts d'animation.
6. Île flottante : cadre « diorama » reconnaissable, extensible plus tard par un événement narratif.
7. Musique/bruitages synthétisés : identité sonore propre, zéro risque de droits.
8. Voix placée réplique par réplique sur des repères fixes : la voix se cale sur l'image sans accélération.
9. Hologrammes = copies de matériaux au niveau objet (le maillage officiel n'est jamais modifié).

## 13. Problèmes rencontrés et solutions

| Problème | Solution validée |
|---|---|
| Pas de Blender ni GPU | `pip install bpy==5.3.0` ; Cycles CPU (EEVEE/Workbench indisponibles sans GPU) |
| Voix Nolan : 402 sur l'API (offre gratuite) | Pas de substitution ; pipeline prêt ; décision demandée au propriétaire |
| Clé ElevenLabs sans `user_read` / `models_read` | Vérifications via `/v1/voices`, `/v1/shared-voices` (autorisés) |
| Toit de la maison mal incliné (débord) | Formule `rise * (d/2 - |y|)/(d/2)` dans `_gable_roof` (corrigé avant genèse) |
| Hologrammes visibles dès le début (aplatis) | Cachés à l'échelle 0 sur les 3 axes jusqu'à leur apparition (`_grow`) |
| Hologrammes délavés, illisibles | « Fantômes » aux vraies couleurs, alpha 0,78, lueur teintée + cadre coloré au sol |
| Trou musical à 2–4 s | Sections alignées sur les mesures (« wonder » démarre à 2,0 s) |
| Test : un arbre déplacé par erreur dans le village officiel | Détecté par `validate_world.py`, restauré depuis `village_state.json` ; tests toujours sur une copie |
| Couture visible pointe/corps (Braise, Plouf) | Défaut mineur (1–2 px à l'écran) conservé ; si correction : nouveau modèle versionné, jamais écraser |

## 14. État actuel du projet

- **Monde** : 280 éléments de nature, 6 bâtiments (`bld_0001` maison abandonnée ; `bld_0002` + `bld_0003` parc
  aquatique TERMINÉ ; `bld_0004` + `bld_0005` « Le champ d'Assya » TERMINÉ ; `bld_0006` pont de la rivière,
  **étape 1** — à finir avec un nouveau type `bridge_stage2`, ne jamais modifier `bridge_stage1`), 27 Mofus
  (5 fondateurs + « Abonné n°1 » à « Abonné n°22 »), terrains A/C libres, B construit. Dernière version validée :
  `HISTORY/backups/village_after_EP004.blend` = `WORLD/village_backup.blend` (2026-12-07).
- **EP001**, **EP002** (HD), **EP003** (mixte) : TERMINÉS, PUBLIABLES.
- **EP004** : TERMINÉ, PUBLIABLE (2026-12-07) — `EXPORTS/EP004/PIXELVIL_EP004_FINAL_MIXTE.mp4` : 63,5 s,
  0–51,5 s en HD, la fin en basse résolution agrandie (délai 17 h 30). HD complète possible plus tard (reprise
  du rendu à l'image 1237). Rapport (recherche « conversion », sources) : `HISTORY/EP004_REPORT.md`.
- **Statistiques** (captures) : EP001 558 vues, EP002 535, EP003 13,6 K mais 0 commentaire et +3 abonnés →
  l'EP004 vise la CONVERSION (promesse montrée dès la 1re seconde, demande de commentaire en un mot).
- **Règle d'histoire (VALIDÉE le 2026-12-05)** : caisse du village — chaque nouveau Mofu (= abonné) apporte une
  pièce ; jauge SANS chiffre (voir § 1). Les nouveaux Mofus « tombent du ciel » à leur arrivée.
- **Promesse faite dans l'EP004** : les spectateurs écrivent en commentaire le PRÉNOM de leur Mofu → les Mofus
  prennent ces prénoms dans un prochain épisode (changement autorisé `authorized_changes.change`, champ du nom).
- **Son** : pièces trop fortes selon le créateur → `sfx_gain {"coin": 0.15}` dans `episode.json` (garder pour la suite).
- **Voix** : Nolan (Higgsfield) réglage v3 (§ 9) ; champ `speak` pour les pseudos difficiles à lire.
- **Abonnés** : 22 au 2026-12-07, pseudos inconnus (`owner: null`).
- **Durée de rendu** : HD ≈ 12–16 s/image sur 4 cœurs (≈ 5–6 h pour 64 s) ; basse résolution ≈ 2,5 s/image
  avec 2 rendus en parallèle. Lancer le rendu HD au moins 7 h avant l'heure de publication.

## 15. ÉTAT ACTUEL & PROCHAINE TÂCHE

**À faire par le propriétaire** : publier `EXPORTS/EP004/PIXELVIL_EP004_FINAL_MIXTE.mp4` (description :
`EPISODES/EP004/tiktok_description.txt`), épingler « Écris le prénom de ton Mofu 👇 », répondre aux commentaires.

**Prochaine tâche (EP005)** : recevoir les prénoms commentés (et les likes), le nombre d'abonnés et les stats →
renommer les Mofus concernés (changement autorisé), accueillir les nouveaux (chute du ciel), avancer le pont
(`bridge_stage2`) si des pièces arrivent. `PRODUCTION_GUIDE.md` étapes 2 à 11.

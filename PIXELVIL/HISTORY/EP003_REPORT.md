# EP003 — RAPPORT DE PRODUCTION

**Titre** : « La caisse déborde : le toboggan géant... et le champ d'Assya ! »
**Date** : 2026-12-06 · **Statut** : TERMINÉ — PUBLIABLE (version mixte)
**Données transmises par le créateur (captures TikTok du 2026-12-06)** :
- abonnés : **19** (6 → 19, soit **13 nouveaux**), pseudos non communiqués → Mofus « Abonné n°7 » à « Abonné n°19 » ;
- commentaire le plus liké sous l'EP002 : **@assya.sr** (3 likes, badge « Premier commentaire ») :
  « Moi j'aimerais bien une culture ou on sème de graines de plein de céréales genre blé, colza , ect » ;
- autres commentaires : « Un géant toboggan » (2 likes, pseudo non visible sur la capture) ;
  « un pont pour la rivière !! » de M' 🧞 (2 likes) ;
- statistiques visibles : EP001 549 vues, EP002 524 vues, 36 likes sur l'EP002, 86 likes au total.
**Consignes du créateur** : la caisse a assez de pièces pour terminer le parc aquatique ; le champ du
commentaire gagnant doit être **presque** fini ; rendre la vidéo plus virale (« on ne prend pas assez
d'abonnés assez vite »).

## 1. Recherche « viralité » (web, 2026-12-06) et application
Sources consultées (blogs et agences ; TikTok ne publie pas les poids exacts de son algorithme) :
Hootsuite, Toptal, Influencer Marketing Hub, Socialkit (séries), Engadget / Socialbu (durée, programme
de rémunération > 1 min).
| Constat | Application dans l'EP003 |
|---|---|
| Le temps de visionnage et le taux de complétion pèsent le plus | Durée resserrée à **64 s** (au lieu de 77), toujours > 60 s |
| Accroche visuelle + sonore dans les 3 premières secondes | Plan 1 : la tirelire tremble et crache des pièces, « LA CAISSE DÉBORDE ! » dès 0,1 s |
| Un rythme soutenu retient | Un changement de plan ou un événement toutes les 2–4 s (9 plans) |
| Les séries créent de l'attente et du retour | Fin en suspens : le champ est « presque fini », il manque quelques pièces |
| Commentaires, partages et likes poussent la vidéo | Vrais commentaires affichés **avec leurs vrais likes** (3 contre 2, « c'était serré ! ») |
| Appel à l'action clair | « Abonne-toi : ton Mofu arrive au prochain épisode » + « ton idée en commentaire » |

## 2. Scénario (réalisé)
| Temps | Image | Voix |
|---|---|---|
| 0–3,6 s | Gros plan : la tirelire tremble, 26 pièces jaillissent. « LA CAISSE DÉBORDE ! » | L01 |
| 3,6–8,4 s | Village : les 13 nouveaux Mofus apparaissent un par un, une pièce s'envole au-dessus de chacun. « +13 ABONNÉS = +13 MOFUS ! » | L02 |
| 8,4–13,4 s | Tirelire : jauge « CAISSE DU VILLAGE » qui se remplit → « PLEINE ! », Champi « ! » | L03 · L04 · L05 |
| 13,4–21,5 s | Parc : l'étape 2 sort de terre (tour haute, toit rayé, drapeau, toboggan géant bleu). « LE TOBOGGAN GÉANT ! » puis carte « VOUS L'AVEZ DEMANDÉ — « Un géant toboggan » ♥ 2 » | L06 · L07 |
| 21,5–31,9 s | Plouf en haut du toboggan géant : « 3... 2... 1... », glissade autour du bassin, plongeon, « WOUHOU ! », « ENCORE ! » | L08 · L09 · L10 |
| 31,9–43,9 s | Terrain B : carte « LE COMMENTAIRE LE PLUS LIKÉ — @assya.sr ♥ 3 », puis le champ pousse. « LE CHAMP D'ASSYA ! » | L11 · L12 · L13 |
| 43,9–51,8 s | Gros plan : la parcelle pas encore semée (sac de graines, râteau). « PRESQUE FINI... », Champi « ? », jauge « IL MANQUE QUELQUES PIÈCES... » | L14 · L15 |
| 51,8–56,6 s | Village : la vraie place libre suivante s'illumine, « ? TON MOFU ICI ? » | L16 |
| 56,6–64 s | Plan large : parc + village + champ, tout le monde saute. « À TOI DE JOUER ! » + « ABONNE-TOI = TON MOFU ! / TON IDÉE EN COMMENTAIRE » | L17 |

## 3. Éléments créés (permanents)
- **Mofus** `mofu_0012` à `mofu_0024` « Abonné n°7 » à « Abonné n°19 » (`owner: null`, apparence dérivée
  du numéro). Positions : voir `WORLD/village_state.json`.
- **`bld_0003`** « Le toboggan géant (parc aquatique, étape 2) » — type `water_park_stage2`, position
  (−11, 12.5, 0) = même origine que `bld_0002`. Objet SÉPARÉ qui complète l'étape 1 sans rien lui retirer :
  les 3 tronçons manquants du petit toboggan (mêmes calculs → raccord exact), poteau et plancher de la tour,
  tour prolongée jusqu'à 4,75 m, plateforme haute, toit rayé, drapeau, toboggan géant bleu qui fait le tour
  du bassin, piliers, fanions. Couleurs : clés EXISTANTES de la palette uniquement.
- **`bld_0004`** « Le champ d'Assya » — type `crop_field_stage1`, terrain `site_B` (14, 6.5) désormais
  « construit (bld_0004) ». Champ de 5,6 × 6 m décalé vers +X (Plouf habite en (11.0, 6.4)) : blé, colza,
  maïs, épouvantail, clôture ; dernière colonne semée à moitié (sac de graines ouvert, râteau, lisse de
  clôture pas encore posée). Zone réservée déclarée (`keepout`) pour que les futurs Mofus ne s'installent
  pas dans le champ.

## 4. Éléments modifiés / supprimés / déplacés
Aucun. L'étape 1 du parc (`bld_0002`) reste intacte (y compris la barrière de chantier et les tronçons
de réserve posés sur le sable, qui font désormais partie du décor permanent).

## 5. Éléments temporaires (scène d'épisode uniquement)
Caméra `CAM_EP003`, tirelire `EP003_piggy`, 39 pièces, apparition animée (échelle) de `bld_0003` et
`bld_0004`, déplacements des fondateurs (Champi, Galet au parc ; Feuillette, Braise au champ ; tous
autour de la place libre), glissade de Plouf, repère « ton Mofu ici », étincelles / éclaboussures / terre.

## 6. Scripts modifiés
- `pvlib/models.py` : AJOUT de `water_park_stage2`, `giant_slide_path`, `crop_field_stage1` (+ entrées
  `BUILDINGS`, dont `keepout`) ; aucune fonction existante modifiée.
- `add_character.py` : la zone occupée par un bâtiment tient compte d'un `keepout` décentré s'il existe
  (sinon rayon 3,6 m comme avant → aucune place existante changée).
- `edit_video.py` : `comment_cards` (plusieurs cartes), `likes` (nombre réel), auteur facultatif ;
  `comment_card` unique toujours accepté (EP002 inchangé).
- `generate_sound.py` : musique `EPISODE_MUSIC["EP003"]` (même thème) ; bruitages existants inchangés (MD5).

## 7. Voix
Voix officielle inchangée : Higgsfield « Nolan » `f6220329-670e-59b3-81c4-3583926c577e`, `seed_audio_1_5`,
`voice_style` officiel, `pitch_rate 2`, `speech_rate 40`, mp3. 17 répliques × 2 prises = 34 prises
(solde avant : 38,46 crédits). Sélection : `AUDIO/VOICES/EP003/voice_selection.json`.

## 8. Fichiers générés et contrôle qualité
- **Version livrée** : `EXPORTS/EP003/PIXELVIL_EP003_FINAL_MIXTE.mp4` (+ `.srt`) — 1080×1920, 64,0 s,
  −14,1 LUFS, −1,4 dBTP, voix calée (écart max 0,00 s), continuité OK → **PUBLIABLE**
  (seul avertissement : durée hors de la cible 75–80 s, choix volontaire, voir § 1).
- **Pourquoi « mixte »** : le propriétaire devait publier vers 17 h ; le rendu HD (≈ 15–20 s/image sur 4
  cœurs CPU) aurait fini vers 20 h 30. Sur son choix (« Version rapide mixte ») : images 1–738 (0–30,7 s) en
  HD native (`frames_hd/`), images 739–1536 en basse résolution 360×640 (`frames/`, 2 rendus en parallèle,
  ≈ 33 min) agrandies ×3 (NEAREST) au montage (`edit_video.py --hd --frames-dir frames_mix`).
- **Version HD complète** : possible plus tard sans rien refaire — `render_episode.py --episode EP003 --hd`
  reprend à l'image 739 (les 738 images HD sont conservées), puis `edit_video.py --episode EP003 --hd`
  → `PIXELVIL_EP003_FINAL_HD.mp4` (n'écrase pas la version mixte).
- Clôture : `HISTORY/states/state_after_EP003.json`, `HISTORY/backups/village_after_EP003.blend`
  (= `WORLD/village_backup.blend`), manifeste du monde mis à jour (nouveaux maillages enregistrés).

## 9. Problèmes et solutions
| Problème | Solution |
|---|---|
| Plouf invisible sur la plateforme du sommet (caché par le toit vu d'en haut) | Il attend sur le toboggan lui-même (point 7 du tracé), hors de l'ombre du toit |
| Partie inachevée du champ cachée par un chêne existant (`nat_0115`) | Cultures en colonnes ; parcelle inachevée côté caméra, sac de graines au fond (visible) |
| Plouf (maison en (11.0, 6.4)) dans l'emprise du terrain B | Champ décalé vers +X dans le modèle + `keepout` pour le placement des Mofus |
| Titre sur le toit de la tour ; carte du commentaire sur Feuillette et Braise | Cadrages recentrés (images-tests puis montage-test sur images clairsemées) |
| Limite Higgsfield de 6 générations simultanées | Envoi par lots de 6 (aucune prise refusée facturée) |

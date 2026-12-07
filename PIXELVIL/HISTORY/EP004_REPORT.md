# EP004 — RAPPORT DE PRODUCTION

**Titre** : « Tu t'abonnes, tu tombes du ciel ! Le champ d'Assya est fini... et Champi tombe à l'eau »
**Date** : 2026-12-07 · **Statut** : TERMINÉ — PUBLIABLE (version mixte)
**Données transmises par le créateur (capture du profil TikTok @pixelville6, 2026-12-07)** :
- abonnés : **22** (19 → 22, soit **3 nouveaux**), pseudos non communiqués → Mofus « Abonné n°20 » à « Abonné n°22 » ;
- vues : EP001 558, EP002 535, **EP003 13,6 K** ; 103 likes au total ;
- **aucun commentaire sous l'EP003** → pas de commentaire gagnant pour cet épisode.
**Consignes du créateur** : se renseigner sur ce qui attire ce genre de série, trouver un moyen plus
attractif pour faire plus de vues, de commentaires et d'abonnés ; **baisser le bruit des pièces** (trop fort).

## 1. Diagnostic
L'EP003 a été très vu (13,6 K, ×25 par rapport aux deux premiers) mais a très peu converti :
**0 commentaire** et **+3 abonnés** (≈ 0,02 % des vues). L'accroche fonctionne ; ce qui manque, c'est
(1) que le nouveau spectateur comprenne immédiatement ce qu'il gagne à s'abonner, et (2) une demande de
commentaire assez facile pour qu'on y réponde (« ton idée » demande d'inventer quelque chose).

## 2. Recherche (web, 2026-12-07) et application
Sources : blogs et guides (TikTok ne publie pas les poids de son algorithme ; aucune étude chiffrée fiable
n'a été trouvée sur les séries de village) :
- Buffer — https://buffer.com/resources/how-to-get-followers-on-tiktok/
- TokPortal — https://www.tokportal.com/post/tiktok-comments-strategy-turn-us-viewers-into-fans-and-customers
- Shopify — https://www.shopify.com/blog/tiktok-comments · https://www.shopify.com/blog/get-more-followers-on-tiktok
- TikTok Newsroom (réponse vidéo aux commentaires) — https://newsroom.tiktok.com/en-us/product-tutorial-reply-to-comments-with-video
- Adobe Express — https://www.adobe.com/express/learn/blog/guide-to-tiktok-engagement
- Mediamister — https://www.mediamister.com/blog/how-to-turn-tiktok-viewers-into-followers/

| Constat | Application dans l'EP004 |
|---|---|
| Le format « série » donne une raison de s'abonner (voir la suite) | Le pont commence mais n'est pas fini → suite annoncée |
| Montrer tout de suite la promesse au spectateur qui ne connaît pas la série | 1re seconde : un Mofu tombe du ciel + « TU T'ABONNES... TU APPARAIS ICI ! » ; concept dit avant 13 s (« chaque habitant est un vrai abonné », « 22 ABONNÉS = 22 HABITANTS ») |
| Les questions faciles (un mot) obtiennent plus de réponses | Demande : « écris en commentaire le **prénom** de ton Mofu » (au lieu d'une idée à inventer) |
| La récompense personnelle et visible pousse à agir | Ton Mofu porte ton prénom dans un prochain épisode ; place libre « TON MOFU ICI ? » |
| Un moment drôle / inattendu garde l'attention au milieu | Champi tombe dans la rivière (« OH NON ! », « BRRR ! ») |
| Répondre aux commentaires (y compris en vidéo) entretient la communauté | Le commentaire réel de M' (« un pont pour la rivière !! », 2 likes) est réalisé et affiché |
| Mesurer la conversion, pas seulement les vues | Suivre abonnés gagnés ÷ vues à chaque épisode (EP003 : ≈ 0,02 %) |

À faire par le créateur (hors vidéo, non automatisable ici) : épingler un commentaire « Écris le prénom de
ton Mofu 👇 » ; répondre aux premiers commentaires.

## 3. Son des pièces
Gain du bruitage `coin` pour cet épisode : **0,15** au lieu de 0,5 (≈ −10 dB), via le nouveau champ
`episode.json → sfx_gain` (réglage par épisode ; les épisodes précédents ne changent pas).

## 4. Scénario (réalisé)
| Temps | Image | Voix |
|---|---|---|
| 0–4,3 s | L'abonné n°20 tombe du ciel. « TU T'ABONNES... TU APPARAIS ICI ! » | L01 |
| 4,3–9,8 s | Les n°21 et n°22 tombent à leur tour, étiquettes « +1 ABONNÉ N°… ». « +3 NOUVEAUX HABITANTS ! » | L02 · L03 |
| 9,8–13,5 s | Plan large, tout le monde saute. « 22 ABONNÉS = 22 HABITANTS » | L04 |
| 13,5–22,6 s | 3 pièces volent jusqu'au champ, jauge pleine, l'étape 2 du champ sort de terre. « LE CHAMP EST FINI ! » | L05 · L06 · L07 |
| 22,6–33,3 s | Champi veut traverser la rivière, saute… tombe à l'eau, ressort et s'ébroue. « OH NON ! » | L08 · L09 · L10 |
| 33,3–39,8 s | Carte « VOUS L'AVIEZ DEMANDÉ — M' 🧞 ♥ 2 : un pont pour la rivière !! » | L11 |
| 39,8–48,8 s | L'étape 1 du pont sort de terre, Champi avance sur le tablier puis s'arrête (inachevé). Jauge « IL MANQUE DES PIÈCES... » | L12 · L13 |
| 48,8–56,2 s | Place libre illuminée, « TON MOFU ICI ? » | L14 |
| 56,2–63,5 s | Plan large, tout le monde saute. « LE PRÉNOM DE TON MOFU ? » + « ABONNE-TOI = TON MOFU ! / SON PRÉNOM EN COMMENTAIRE » | L15 · L16 |

## 5. Éléments créés (permanents)
- **Mofus** `mofu_0025` « Abonné n°20 » (flamme, 12.56, 11.57), `mofu_0026` « Abonné n°21 » (caillou,
  6.33, 13.12), `mofu_0027` « Abonné n°22 » (feuille, 10.47, 13.08) — `owner: null`.
- **`bld_0005`** « Le champ d'Assya (étape 2) » — type `crop_field_stage2`, même origine que `bld_0004`
  (14, 6.5). Objet SÉPARÉ qui complète l'étape 1 sans rien lui retirer : pousses sur la parcelle
  inachevée (le sac et le râteau restent), lisses de clôture manquantes, arche fleurie au-dessus du portail.
- **`bld_0006`** « Le pont de la rivière (étape 1) » — type `bridge_stage1`, en (3.05, 1.52), rotation 50,3°,
  au bout du chemin : pieux, moitié du tablier en arc, garde-corps de ce côté, piquet + fanion et corde sur
  l'autre rive, tas de planches, rondins, caisse de clous. Sera terminé par un nouveau type `bridge_stage2`
  (ne jamais modifier `bridge_stage1`).

## 6. Éléments modifiés / supprimés / déplacés
Changements autorisés (`authorized_changes.change`) — **statut** uniquement :
- `bld_0004` → « terminé (complété par bld_0005) » ;
- `site_B` → « construit (bld_0004 + bld_0005) ».
Aucune suppression, aucun déplacement.

## 7. Éléments temporaires (scène d'épisode uniquement)
Caméra `CAM_EP004` (lacet animé : 75° pour le plan du n°21, sinon caché par le toit de la maison abandonnée),
chutes des nouveaux Mofus, 3 grosses pièces volantes, apparition animée de `bld_0005` et `bld_0006`,
plongeon / dérive de Champi, éclaboussures, faisceau et repère de la place libre, déplacements des fondateurs.

## 8. Scripts modifiés
- `pvlib/models.py` : AJOUT de `crop_field_stage2`, `bridge_stage1` et aides du pont (`BRIDGE_L`,
  `bridge_deck_z`, `_bridge_plank`, `_bridge_rail`) + entrées `BUILDINGS` ; aucune fonction existante modifiée.
- `edit_video.py` : `--frames-dir` (version mixte, ajouté pour l'EP003) ; `sfx_gain` par épisode.
- `generate_sound.py` : musique `EPISODE_MUSIC["EP004"]` (même thème) ; bruitages existants inchangés.

## 9. Voix
Voix officielle inchangée : Higgsfield « Nolan » `f6220329-670e-59b3-81c4-3583926c577e`, `seed_audio_1_5`,
`voice_style` officiel, `pitch_rate 2`, `speech_rate 40`, mp3. 16 répliques × 2 prises = 32 prises
(2 générations échouées côté Higgsfield, relancées ; solde avant : 29,02 crédits).
Sélection : `AUDIO/VOICES/EP004/voice_selection.json`.

## 10. Fichiers générés et contrôle qualité
- **Pourquoi « mixte »** : le créateur voulait la vidéo pour 17 h 30 au plus tard ; à 16 h 41 (Paris), le
  rendu HD en était à 1236/1524 images (≈ 12–16 s/image) et aurait fini trop tard avec le montage.
  Comme pour l'EP003 : images 1–1236 (0–51,5 s) en HD native (`frames_hd/`), images 1237–1524 en basse
  résolution 360×640 (`frames/`, 2 rendus en parallèle) agrandies ×3 au montage
  (`edit_video.py --hd --frames-dir frames_mix`).
- **Version HD complète** : possible plus tard sans rien refaire — `render_episode.py --episode EP004 --hd`
  reprend à l'image 1237, puis `edit_video.py --episode EP004 --hd` → `PIXELVIL_EP004_FINAL_HD.mp4`.
- **Version livrée** : `EXPORTS/EP004/PIXELVIL_EP004_FINAL_MIXTE.mp4` (+ `.srt`) — 1080×1920, 63,5 s,
  −14,1 LUFS, −1,2 dBTP, voix calée (écart max 0,00 s), continuité OK, éléments précédents conservés →
  **PUBLIABLE** (seul avertissement : durée hors de la cible 75–80 s, choix volontaire). Planche de contrôle
  visuelle vérifiée (titres, étiquettes, carte, jauge, place libre, appel final).
- Clôture : `HISTORY/states/state_after_EP004.json`, `HISTORY/backups/village_after_EP004.blend`
  (= `WORLD/village_backup.blend`) ; statuts de `bld_0004` et `site_B` mis à jour (changements autorisés).

## 11. Problèmes et solutions
| Problème | Solution |
|---|---|
| Le n°21 caché par le toit de la maison abandonnée (lacet 45°) | Plan du n°21 en lacet 75° (essais 15° et 75°) |
| Feuillette et Braise cachées sous un arbre près du portail du champ | Reprise de leurs positions de l'EP003 |
| Le n°20 pas visible à la 1re image | Hauteur de chute 3,4 m |
| Pièces trop petites à l'écran | Pièces volantes agrandies (échelle 2,6 au départ, 2,1 à l'arrivée) |
| L16 (« On se retrouve à Pixelvil ! ») chevauchait le jingle | Réplique à 58,9 s, jingle à 60,6 s |

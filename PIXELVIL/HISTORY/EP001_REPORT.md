# EP001 — RAPPORT DE PRODUCTION

**Titre** : « J'ai créé un village... et vous allez décider de son avenir. »
**Date** : 2026-12-03 · **Statut** : APERÇU SANS VOIX — **NON PUBLIABLE** (voix Nolan bloquée, voir § 9–10)
**Demande communautaire** : aucune (épisode de lancement).

## 1. Scénario (réalisé)

| Temps | Image | Voix (repère) |
|---|---|---|
| 0–3 s | Vue aérienne quasi verticale de l'île flottante, zoom rapide vers la clairière. Titre « ET SI VOUS POUVIEZ / CRÉER UN VILLAGE ? » | L01 0,3 s |
| 3–12 s | La caméra descend et s'incline : forêt (6,5 s), rivière (9,5 s), clairière presque vide avec la maison abandonnée. Badge « PIXELVIL · ÉPISODE 1 » | L02 4,8 s · L03 8,4 s |
| 12–25 s | Apparition des 5 fondateurs avec étincelles : Champi (13,0), Feuillette (13,8), Galet (14,6), Braise (15,4), Plouf jaillit de la rivière (16,2). Ils explorent : regards, petits bonds, inclinaisons de tête, Braise saute de joie, Plouf longe la berge. | L04 12,0 · L05 19,2 |
| 25–40 s | Plan rapproché : Champi repère la maison abandonnée, s'approche, la porte grince et s'ouvre (29,2), il entre (30,7), bruits à l'intérieur + bulle « ? », il ressort dans un nuage de poussière (33,0), saute de joie (« ! »), se tourne et appelle les autres (« VENEZ ! », cris 36,0 et 36,75) ; les autres réagissent. | L06 25,3 · L07 35,0 |
| 40–53 s | Les Mofus accourent devant la maison. La caméra recule et révèle les terrains disponibles : trois cadres lumineux au sol (48,6 / 49,4 / 50,2). | L08 40,5 · L09 47,8 |
| 53–65 s | Les trois projets surgissent du sol en « fantômes » colorés : **1 BOULANGERIE** (53,4, or), **2 GRANDE MAISON** (57,0, cyan), **3 MOULIN** au bord de la rivière avec sa roue qui tourne (60,5, vert). Étiquettes numérotées qui suivent les bâtiments. Les Mofus sautent. | L10 53,2 · L11 56,8 · L12 60,3 |
| 65–76 s | Recul jusqu'à l'île entière, les trois projets pulsent. « C'EST VOUS QUI DÉCIDEZ ! » → « QU'EST-CE QU'ON CONSTRUIT ? » + logo « BIENVENUE À PIXELVIL ! », les 5 Mofus sautent ensemble, signature sonore (71,0), « RÉPONDS 1, 2 OU 3 EN COMMENTAIRE ! ». | L13 65,8 · L14 69,0 |

Texte de narration : exactement le script fourni, découpé en 14 répliques (`EPISODES/EP001/episode.json`).

## 2. Durée
76,0 s prévus (cible 75–80 s, limites 61–89 s). 24 i/s, 1 824 images.

## 3. Éléments créés (permanents — genèse)
- Terrain `terrain_main` (île 52×52, ~1 450 colonnes), rivière `river_main`, cascade `waterfall_main`.
- 280 éléments de nature `nat_0001`–`nat_0280` (pins, chênes, buissons, rochers, fleurs, herbes, roseaux, champignons, troncs, souches).
- Bâtiment `bld_0001` « La maison abandonnée » (8.5, 9.5), porte animable.
- Chemin `path_0001` (maison → rivière). Terrains réservés `site_A`, `site_B`, `site_C`.
- Mofus fondateurs `mofu_0001` Champi, `mofu_0002` Feuillette, `mofu_0003` Galet, `mofu_0004` Braise, `mofu_0005` Plouf.

## 4. Éléments modifiés
Aucun élément permanent modifié pendant l'épisode. (Incident de test sur `nat_0005` détecté et annulé — voir CHANGELOG.)

## 5. Bâtiments / Mofus ajoutés
Bâtiments : `bld_0001`. Mofus : 5 fondateurs. Aucun abonné (pas encore de liste).

## 6. Éléments temporaires (scène d'épisode uniquement)
Caméra `CAM_EP001`, porte animée, 3 bâtiments-projets fantômes (`EP001_holo_*`), 3 cadres au sol, gerbes
d'étincelles / éclaboussures / poussière, 28 lucioles.

## 7. Animations
Bonds avec écrasement/étirement, sauts de joie, regards, inclinaisons de tête, cris (bouche), clignements
automatiques, respiration, flamme de Braise qui vacille, porte, roue du moulin, apparition élastique des
projets, pulsation lumineuse, 21 clés de caméra dont 4 coupes franches.

## 8. Scripts utilisés
`create_world.py` → `validate_world.py --write-manifest` → `animate_scene.py --episode EP001` →
`render_episode.py --episode EP001` → `generate_sound.py --library --music EP001` →
`generate_voice.py` (bloqué, 402) → `edit_video.py --episode EP001` → `qa_check.py --episode EP001` →
`finalize_episode.py --episode EP001` ; outils annexes : `preview_still.py`, `export_assets.py`.

## 9. Paramètres vocaux
Voix officielle Nolan - Dynamic advertising `xIS5V9lKfJu3LtLnlTVI`, `eleven_multilingual_v2`,
stability 0.32 / similarity 0.8 / style 0.55 / speaker boost / speed 1.0 (proposés, non validés à l'écoute).
**Non générée** : HTTP 402 « Free users cannot use library voices via the API ». Aucune autre voix utilisée.

## 10. Fichiers générés et contrôle qualité

### Fichiers générés
| Fichier | Contenu |
|---|---|
| `RENDERS/EP001/frames/0001–1824.png` | 1 824 images 360×640 (Cycles CPU, 4 282 s, ~2,3 s/image) — hors Git, régénérables |
| `EXPORTS/EP001/PIXELVIL_EP001_APERCU_SANS_VOIX.mp4` | 1080×1920, 76,0 s, H.264 CRF 17 + AAC 48 kHz, marqué « APERÇU SANS VOIX — NE PAS PUBLIER » |
| `EXPORTS/EP001/PIXELVIL_EP001_APERCU_SANS_VOIX.srt` | sous-titres (texte exact du script, timing estimé faute de voix) |
| `EXPORTS/EP001/EP001_mix.wav` | mixage final (musique + bruitages + ambiance, sans voix) |
| `EXPORTS/EP001/EP001_QA.json`, `EP001_validate.json`, `EP001_edit_report.json` | rapports de contrôle |
| `EPISODES/EP001/EP001_scene.blend`, `tracks.json`, `sfx_events.json` | scène animée, pistes 2D, 97 bruitages |

### Contrôle qualité (`qa_check.py`, 2026-12-04)
| Contrôle | Résultat |
|---|---|
| Résolution / format | OK — 1080×1920, 9:16 |
| Durée | OK — 76,00 s (cible 75–80, limites 61–89) |
| Codecs | OK — H.264 yuv420p, AAC 48 kHz |
| Synchronisation audio/vidéo | OK — 76,00 s / 76,00 s |
| Loudness / crête | OK — −13,8 LUFS, −1,2 dBTP |
| **Voix off Nolan** | **ÉCHEC — aucune voix** (HTTP 402, plan gratuit) |
| Sous-titres | OK (générés ; timing définitif après la voix) |
| Continuité du village | OK — `validate_world` ; aucun élément supprimé |

**Verdict : NON PUBLIABLE.** Seul motif : absence de la narration Nolan. Aucune autre voix n'a été utilisée.
Inspection visuelle (planche de 16 images, 1,5 → 75 s) : titres, bulles « ? / ! / VENEZ ! », étiquettes
numérotées, fantômes des 3 projets, logo et appel au vote lisibles et dans la zone sûre ; pas de chevauchement.

### État du village après l'épisode
Inchangé par l'épisode : 286 éléments (terrain, rivière, cascade, 280 nature, `bld_0001`, chemin, 3 terrains
réservés, 5 Mofus). Sauvegardes : `HISTORY/backups/village_after_EP001.blend`, `WORLD/village_backup.blend`,
`HISTORY/states/state_after_EP001.json`. Vote préparé, **pas encore ouvert** (`pending_vote.status`).

### Problèmes et solutions
- Hologrammes délavés / plaques visibles avant apparition → matériaux fantômes par objet + échelle 0,001 avant `_grow`.
- Trou musical 2–4 s → section « wonder » avancée ; audio rendu déterministe (`reseed`).
- Logo sans « ! » et appel au vote hors zone sûre → repositionnés (logo y=1255, vote y=1495).
- Incident de test `nat_0005` → détecté par le validateur, annulé (voir CHANGELOG).
- Défaut connu non corrigé : légère couture (1–2 px) entre corps et pointe de Braise et Plouf.

### Pour rendre l'épisode publiable
1. Débloquer la voix Nolan (forfait ElevenLabs payant **ou** génération manuelle dans l'interface web).
2. `generate_voice.py --episode EP001` (ou `--import …/narration.mp3`).
3. `edit_video.py --episode EP001` → `PIXELVIL_EP001_FINAL.mp4` (les images rendues sont réutilisées si présentes,
   sinon relancer `render_episode.py`, ~72 min).
4. `qa_check.py --episode EP001` → doit afficher PUBLIABLE ; puis `finalize_episode.py --episode EP001`.

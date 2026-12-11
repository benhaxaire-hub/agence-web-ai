# EP006 — RAPPORT DE PRODUCTION

**Titre** : « L'œuf éclot : c'est un bébé dragon ! (et le village lui construit un bar à sirops) »
**Date** : 2026-12-11 · **Statut** : EN COURS (rendu mixte)
**Données transmises par le créateur (captures du 2026-12-11)** :
- commentaires sous l'EP005 « Le pont » (84 vues, 12 J'aime, 2 commentaires) :
  **userr_d69k « Un dragon » — 1 like** (« Premier commentaire ») → le plus liké ; Ethan.hct « Un bar » — 0 like ;
- profil @pixelville6 : **28 followers** (24 → 28, soit **4 nouveaux**, pseudos inconnus → « Abonné n°25 » à
  « Abonné n°28 »), 123 J'aime ; vues : EP001 579, EP002 547, **EP003 13,6 K**, EP004 93, EP005 84.
**Choix du créateur (questionnaire du 2026-12-11)** : « Fais la suite » ; accroche « Dragon et bar » (le dragon
dès la 1re seconde, plus d'accroche « tu t'abonnes... tu apparais ici ») ; délai « Aujourd'hui, mixte ».

## 1. Constat sur les vues
| Épisode | Accroche (premier titre) | Vues |
|---|---|---|
| EP003 | « LA CAISSE DÉBORDE ! » (promesse « abonne-toi = ton Mofu » seulement à la fin) | 13,6 K |
| EP004 | « TU T'ABONNES... TU APPARAIS ICI ! » | 93 |
| EP005 | « TU T'ABONNES... TU APPARAIS ICI ! » (même vignette) | 84 |

L'accroche-promesse (et la vignette identique) est la différence la plus nette ; elle correspond à la règle
officielle du fil Pour toi sur les incitations à s'abonner (voir `EP005_REPORT.md` § 1). Pas de confirmation
TikTok Studio. Appliqué dans l'EP006 : accroche = l'événement (« L'ŒUF ÉCLOT ! » dès l'image 1), promesse
seulement à la fin (comme l'EP003), vignette différente (le dragon), question finale facile (un nom).

## 2. Scénario
| Temps | Image | Voix |
|---|---|---|
| 0–3 s | Gros plan : l'œuf tremble de plus en plus, des éclats sautent ; il éclate à 2,6 s. « L'ŒUF ÉCLOT ! » | L01 |
| 3–7,6 s | Un bébé dragon dans la coquille, ailes qui battent, les Mofus sautent. « C'EST UN BÉBÉ DRAGON ! » ; carte « TU L'AS DEVINÉ ! — userr_d69k ♥ 1 — Un dragon » | L02 · L03 |
| 7,6–13,6 s | Il gonfle la poitrine pour rugir... ATCHOUM : petite flamme, les Mofus sursautent. « OUPS ! » | L04 · L05 |
| 13,6–17 s | Tête et ailes basses, bulle « ... ». « IL A TRÈS SOIF... » | L06 |
| 17–22,6 s | L'abonné n°26 tombe du ciel, puis les n°25, 27 et 28 (plan groupé). « +4 NOUVEAUX HABITANTS ! » | L07 |
| 22,6–30,6 s | 4 pièces arrivent au sud du nid ; le bar sort de terre en 4 étapes. | L08 · L09 |
| 30,6–34,6 s | « UN BAR À SIROPS ! » ; carte « ET TON IDÉE AUSSI ! — Ethan.hct — Un bar » | L10 |
| 34,6–38,6 s | Le dragon s'envole du nid jusqu'au bar | L11 |
| 38,6–46 s | Champi lui apporte un grand verre de sirop vert, il boit à la paille ; « TROP BON ! » : flamme en forme de cœur | L12 · L13 |
| 46–54 s | Il n'a pas encore de nom (il penche la tête). « COMMENT S'APPELLE LE DRAGON ? » | L14 · L15 |
| 54–62,5 s | Plan large (nid, pont, bar, dragon), tout le monde saute. « SON NOM EN COMMENTAIRE / ABONNE-TOI = TON MOFU ! » | L16 · L17 |

## 3. Éléments créés (permanents)
- **Mofus** `mofu_0030` « Abonné n°25 » (feuille, 12.18, 12.79), `mofu_0031` « Abonné n°26 » (flamme, 0.16, 8.34),
  `mofu_0032` « Abonné n°27 » (goutte, 9.66, 14.08), `mofu_0033` « Abonné n°28 » (goutte, 13.85, 12.05),
  `owner: null` (`add_character.py --anonymous 4`).
- **`bld_0009`** « La coquille de l'œuf éclos » — type `hatched_egg_shell`, même place que `bld_0008`
  (−1.8, −0.35, 20°) : moitié basse au bord en zigzag dans le nid, chapeau tombé à côté, éclats.
- **`bld_0010`** « Le bar à sirops » — type `syrup_bar`, en (2.2, −3.1), 45°, au sud du nid (place vérifiée :
  terre ferme, hors arbres, visible en lacet 105°) : comptoir, auvent rayé rouge et blanc, enseigne au verre,
  4 grandes bouteilles de sirop, bocaux, verres, 3 tabourets champignons, grand verre du dragon.
- **`bld_0011`** « Le bébé dragon » — type `baby_dragon` (ailes séparées `wing_l` / `wing_r` pour battre), en
  (4.0, −2.55), 45°, à côté du bar ; statut « éclos, pas encore de nom ». Vert menthe, ventre crème, ailes corail,
  cornes et piquants orange (couleurs propres, la palette existante n'est pas modifiée).

## 4. Éléments modifiés / supprimés / déplacés
- **`bld_0008`** (œuf mystère) — changement autorisé : la pièce `bld_0008__egg` est **masquée** (pas supprimée :
  le maillage et son empreinte restent dans `village.blend`), statut « éclos (EP006) : coquille cassée = bld_0009,
  bébé dragon = bld_0011 ». Nouveau script `SCRIPTS/hide_part.py` (contrôle → sauvegarde → masquage → statut →
  contrôle → retour arrière si échec). Le nid reste en place.
- Aucune suppression, aucun déplacement.

## 5. Éléments temporaires (scène d'épisode)
Caméra `CAM_EP006` (lacet 105° pour l'autre rive, 45° pour les chutes), tremblement et éclosion de l'œuf (pièce
`egg` visible seulement jusqu'à 2,6 s), éclats de coquille, flamme d'éternuement, 4 pièces, croissance du bar,
vol du dragon (du nid à sa place permanente), grand verre apporté par Champi, cœur de flamme, étincelles.

## 6. Scripts modifiés / ajoutés
- `pvlib/models.py` : AJOUT de `_shell_band`, `hatched_egg_shell`, `baby_dragon`, `baby_dragon_wing_l/_r`,
  `syrup_bar` (+ entrées `BUILDINGS`) ; aucune fonction existante modifiée (`mystery_egg_nest` / `mystery_egg_egg`
  intactes).
- `hide_part.py` (nouveau) : masquer une pièce d'un bâtiment sans la supprimer.
- `generate_sound.py` : musique `EPISODE_MUSIC["EP006"]` (même thème).

## 7. Voix
Voix officielle inchangée : Higgsfield « Nolan » `f6220329-670e-59b3-81c4-3583926c577e`, `seed_audio_1_5`,
`voice_style` officiel, `pitch_rate 2`, `speech_rate 40`, mp3. 17 répliques × **1 prise** (solde avant : 8,54
crédits — une seule prise pour garder une réserve) ; 4 soumissions d'abord refusées par la limite de 6 tâches
simultanées, soumises de nouveau ; aucune génération échouée. Sélection : `AUDIO/VOICES/EP006/voice_selection.json`.

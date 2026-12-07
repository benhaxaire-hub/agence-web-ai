# ASSETS — modèles officiels réutilisables

La **source de vérité** des modèles est le code `SCRIPTS/pvlib/models.py` (déterministe) ;
les fichiers `.blend` ci-dessous en sont des exports consultables dans Blender (régénérables par
`SCRIPTS/export_assets.py`). Ne jamais modifier un modèle déjà utilisé : créer un nouveau type.

| Dossier | Contenu |
|---|---|
| `MOFUS/` | `mofus_library.blend` (5 espèces × 5 couleurs), `mofus_lineup.png` (planche officielle) |
| `BUILDINGS/` | `buildings_library.blend` : `abandoned_house` (+ porte), `bakery`, `grand_house`, `watermill` (+ roue) |
| `NATURE/` | `nature_library.blend` : pine ×3, oak ×3, bush ×4, rock ×4, flowers ×4, grass, reeds, shrooms, log, stump |
| `MATERIALS/` | `palette_officielle.png/.json` (copie lisible de `pvlib/palette.py`) ; matériaux spéciaux dans `pvlib/materials.py` (eau animée, cascade) |
| `ANIMATIONS/` | Les animations sont du code réutilisable : `pvlib/anim.py` (saut, joie, regard, cri, clignement, apparition, caméra, effets) |
| `ENVIRONMENTS/` | Ciel pixel et nuages : `edit_video.py > Sky` ; lumière : `CONFIG/project_config.json > lighting` |
| `FONTS/` | Pixelify Sans, Silkscreen — licence SIL OFL 1.1 (fichiers OFL-*.txt) |

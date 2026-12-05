"""MODÈLES OFFICIELS PIXELVIL (déterministes, réutilisables).

Règle : une fois un modèle utilisé dans le village, sa fonction ne doit plus
être modifiée (sinon les épisodes passés et futurs ne correspondraient plus).
Pour un nouveau look -> créer un NOUVEAU type (ex. 'oak_v2'), jamais écraser.
"""
import math
import random
import zlib
import bpy
from mathutils import Vector
from .builder import MeshBuilder, new_object
from .materials import get_mat
from .palette import SPECIES_VARIANTS

R = math.radians


def _rng(*parts):
    return random.Random(zlib.crc32("|".join(map(str, parts)).encode()))


def _cached(name, fn):
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    mb = MeshBuilder()
    fn(mb)
    return mb.to_mesh(name)


# ───────────────────────────── NATURE ─────────────────────────────
def nature_mesh(kind: str, variant: int):
    rng = _rng(kind, variant)

    def pine(mb):
        mb.box((0.34, 0.34, 0.9), (0, 0, 0.45), "trunk")
        n = 4 + variant % 2
        hscale = 1.0 + 0.12 * (variant % 3)
        for i in range(n):
            s = 2.1 - i * (1.7 / n)
            z = 0.85 + i * 0.55 * hscale
            mb.box((s, s, 0.62 * hscale), (0, 0, z), "pine_1" if i % 2 == 0 else "pine_2",
                   rot=(0, 0, R(45 * (i % 2))))
        mb.box((0.28, 0.28, 0.35), (0, 0, 0.85 + n * 0.55 * hscale), "pine_2")

    def oak(mb):
        mb.box((0.46, 0.46, 1.4), (0, 0, 0.7), "trunk")
        mb.box((0.2, 0.7, 0.18), (0.25, 0, 1.2), "trunk", rot=(0, 0, R(35)))
        mb.box((1.9, 1.9, 1.35), (0, 0, 2.05), "leaf_1")
        for k in range(5 + variant % 3):
            s = rng.uniform(0.75, 1.15)
            a = rng.uniform(0, 6.283)
            r = rng.uniform(0.55, 0.95)
            mb.box((s, s, s * 0.9), (math.cos(a) * r, math.sin(a) * r, rng.uniform(1.6, 2.75)),
                   rng.choice(["leaf_2", "leaf_3", "leaf_1"]), rot=(0, 0, R(rng.choice([0, 15, 30]))))

    def bush(mb):
        for k in range(3 + variant % 2):
            s = rng.uniform(0.45, 0.75)
            mb.box((s, s, s * 0.8), (rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), s * 0.4),
                   rng.choice(["leaf_1", "leaf_2", "leaf_3"]), rot=(0, 0, R(rng.uniform(0, 45))))
        if variant % 2 == 0:
            for k in range(4):
                mb.box((0.09, 0.09, 0.09), (rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.0),
                                           rng.uniform(0.3, 0.6)), "flower_red")

    def rock(mb):
        for k in range(2 + variant % 2):
            s = rng.uniform(0.45, 1.0) * (1 - k * 0.3)
            mb.box((s * 1.2, s, s * 0.75), (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), s * 0.3),
                   "rock" if k == 0 else "rock_dark", rot=(R(rng.uniform(-8, 8)), 0, R(rng.uniform(0, 90))))

    def flowers(mb):
        cols = ["flower_pink", "flower_yellow", "flower_white", "flower_purple"]
        main = cols[variant % 4]
        for k in range(7):
            x, y = rng.uniform(-0.65, 0.65), rng.uniform(-0.65, 0.65)
            h = rng.uniform(0.16, 0.3)
            mb.box((0.04, 0.04, h), (x, y, h / 2), "leaf_2")
            mb.box((0.14, 0.14, 0.1), (x, y, h + 0.03), main if k % 3 else rng.choice(cols))

    def grass(mb):
        for k in range(5):
            h = rng.uniform(0.2, 0.42)
            mb.box((0.06, 0.06, h), (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), h / 2),
                   rng.choice(["grass_1", "grass_3", "leaf_2"]),
                   rot=(R(rng.uniform(-15, 15)), R(rng.uniform(-15, 15)), 0))

    def reeds(mb):
        for k in range(5):
            h = rng.uniform(0.6, 1.0)
            x, y = rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)
            mb.box((0.05, 0.05, h), (x, y, h / 2), "reed")
            if k % 2 == 0:
                mb.box((0.09, 0.09, 0.2), (x, y, h), "wood_dark")

    def shrooms(mb):
        for k in range(3):
            x, y = rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)
            h = rng.uniform(0.12, 0.24)
            mb.cyl(0.04, 0.04, h, (x, y, h / 2), "mush_cream", segs=6)
            mb.cyl(0.13, 0.05, 0.08, (x, y, h + 0.03), "mush_red", segs=8)

    def log(mb):
        mb.cyl(0.28, 0.28, 1.8, (0, 0, 0.28), "trunk", segs=8, rot=(0, R(90), 0))
        mb.cyl(0.22, 0.22, 1.82, (0, 0, 0.28), "wood_light", segs=8, rot=(0, R(90), 0))
        mb.box((0.2, 0.2, 0.2), (0.3, 0.1, 0.6), "leaf_3")

    def stump(mb):
        mb.cyl(0.38, 0.42, 0.45, (0, 0, 0.22), "trunk", segs=8)
        mb.cyl(0.3, 0.3, 0.46, (0, 0, 0.23), "wood_light", segs=8)

    fns = dict(pine=pine, oak=oak, bush=bush, rock=rock, flowers=flowers, grass=grass,
               reeds=reeds, shrooms=shrooms, log=log, stump=stump)
    return _cached(f"MESH_{kind}_{variant}", fns[kind])


NATURE_KINDS = ["pine", "oak", "bush", "rock", "flowers", "grass", "reeds", "shrooms", "log", "stump"]


# ───────────────────────────── BÂTIMENTS ─────────────────────────────
def _gable_roof(mb, w, d, z0, rise, mat_a, mat_b, boards=6, overhang=0.35, skip=()):
    """Toit à deux pans, faîte le long de X. w (x) * d (y) emprise des murs."""
    half = d / 2 + overhang
    ang = math.atan2(rise, d / 2)
    slope_len = math.hypot(half, rise * half / (d / 2))
    bl = slope_len / boards
    for side in (-1, 1):
        for k in range(boards):
            if (side, k) in skip:
                continue
            t = (k + 0.5) / boards
            y = side * (half - t * half)
            z = z0 + rise * (d / 2 - abs(y)) / (d / 2) + 0.06
            mb.box((w + 2 * overhang, bl * 1.02, 0.14), (0, y, z),
                   mat_a if k % 2 == 0 else mat_b, rot=(side * -ang, 0, 0))
    mb.box((w + 2 * overhang + 0.05, 0.3, 0.2), (0, 0, z0 + rise + 0.1), mat_b)


def _gable_ends(mb, w, d, z0, rise, mat):
    for sx in (-1, 1):
        mb.prism(d, 0.2, rise, (sx * (w / 2 - 0.1), 0, z0), mat, rot=(0, 0, R(90)))


def abandoned_house(mb):
    W, D = 4.0, 4.0
    mb.box((W + 0.3, D + 0.3, 0.3), (0, 0, 0.15), "rock_dark")
    rng = _rng("abandoned")
    z, h = 0.3, 0.27
    rows = 8
    for r in range(rows):
        zc = z + r * h + h / 2
        for side in ("front", "back", "left", "right"):
            col = rng.choice(["wood_old", "wood_old_dark", "wood_old"])
            if side in ("front", "back"):
                y = -D / 2 + 0.1 if side == "front" else D / 2 - 0.1
                if side == "front" and zc < 1.95:      # ouverture de porte x∈[-0.5,0.5]
                    mb.box((1.5, 0.2, h * 0.92), (-1.25, y, zc), col)
                    mb.box((1.5, 0.2, h * 0.92), (1.25, y, zc), col)
                else:
                    if side == "back" and r == 5:
                        continue                      # planche manquante
                    mb.box((W, 0.2, h * 0.92), (0, y, zc), col, rot=(0, R(2 if r == 6 else 0), 0))
            else:
                x = -W / 2 + 0.1 if side == "left" else W / 2 - 0.1
                if side == "right" and r in (4, 5):   # fenêtre condamnée côté +X
                    mb.box((0.2, 1.2, h * 0.92), (x, -1.4, zc), col)
                    mb.box((0.2, 1.2, h * 0.92), (x, 1.4, zc), col)
                    continue
                mb.box((0.2, D, h * 0.92), (x, 0, zc), col)
    top = z + rows * h
    # fenêtre côté +X : fond sombre + planches en croix
    mb.box((0.12, 1.6, 0.6), (W / 2 - 0.12, 0, 1.6), "window_dark")
    mb.box((0.1, 1.9, 0.14), (W / 2 + 0.02, 0, 1.6), "wood_old", rot=(R(22), 0, 0))
    mb.box((0.1, 1.9, 0.14), (W / 2 + 0.04, 0, 1.6), "wood_old_dark", rot=(R(-22), 0, 0))
    # fenêtre façade condamnée
    mb.box((0.7, 0.1, 0.6), (-1.2, -D / 2 - 0.02, 1.55), "window_dark")
    mb.box((0.95, 0.08, 0.13), (-1.2, -D / 2 - 0.06, 1.55), "wood_old", rot=(0, R(25), 0))
    # poteaux d'angle
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box((0.28, 0.28, top - 0.3 + 0.1), (sx * (W / 2 - 0.05), sy * (D / 2 - 0.05), (top + 0.3) / 2), "wood_old_dark")
    # linteau de porte
    mb.box((1.3, 0.26, 0.2), (0, -D / 2 + 0.1, 2.0), "wood_old_dark")
    # plancher intérieur sombre
    mb.box((W - 0.4, D - 0.4, 0.05), (0, 0, 0.32), "wood_old_dark")
    _gable_ends(mb, W, D, top, 1.45, "wood_old")
    _gable_roof(mb, W, D, top, 1.45, "roof_old", "wood_old_dark", boards=6,
                skip={(-1, 3), (1, 2)})
    # cheminée à moitié écroulée
    for k, (dx, dy) in enumerate([(0, 0), (0, 0), (0.05, 0.02), (0.1, 0)]):
        mb.box((0.55, 0.55, 0.3), (1.2 + dx, 0.9 + dy, top + 0.9 + k * 0.3), "rock_dark" if k % 2 else "rock")
    # lierre
    for k in range(14):
        mb.box((0.17, 0.08, 0.17), (rng.uniform(1.2, 1.95), -D / 2 - 0.08, rng.uniform(0.4, 2.2)),
               rng.choice(["leaf_2", "leaf_1"]))
    for k in range(8):
        mb.box((0.08, 0.17, 0.17), (W / 2 + 0.08, rng.uniform(-1.9, -1.0), rng.uniform(0.4, 2.0)), "leaf_2")
    # tonneau cassé + planche appuyée
    mb.cyl(0.3, 0.3, 0.6, (1.75, -2.55, 0.3), "wood_old", segs=8)
    mb.cyl(0.32, 0.32, 0.08, (1.75, -2.55, 0.45), "metal", segs=8)
    mb.box((0.25, 0.08, 1.4), (-1.9, -2.3, 0.65), "wood_old", rot=(R(15), 0, R(10)))


def abandoned_door(mb):
    """Porte : origine sur la charnière (x=0), largeur vers +x."""
    for k in range(3):
        mb.box((0.31, 0.1, 1.6), (0.17 + k * 0.32, 0, 0.8), "wood_old_dark" if k % 2 else "wood_old")
    mb.box((0.95, 0.12, 0.12), (0.5, -0.04, 1.2), "wood_old_dark")
    mb.box((0.95, 0.12, 0.12), (0.5, -0.04, 0.4), "wood_old_dark")
    mb.box((0.08, 0.12, 0.08), (0.82, -0.08, 0.8), "metal")


def bakery(mb):
    W, D = 5.0, 4.0
    mb.box((W + 0.3, D + 0.3, 0.3), (0, 0, 0.15), "stone")
    mb.box((W, D, 1.5), (0, 0, 1.05), "stone_light")
    mb.box((W + 0.1, D + 0.1, 0.18), (0, 0, 1.85), "wood_dark")
    mb.box((W, D, 1.35), (0, 0, 2.6), "plaster")
    for x in (-2.35, -1.2, 0, 1.2, 2.35):          # colombages façade
        mb.box((0.16, 0.06, 1.35), (x, -D / 2 - 0.02, 2.6), "wood_dark")
    for y in (-1.85, -0.6, 0.6, 1.85):
        mb.box((0.06, 0.16, 1.35), (W / 2 + 0.02, y, 2.6), "wood_dark")
    mb.box((0.06, 3.4, 0.14), (W / 2 + 0.02, 0, 2.6), "wood_dark", rot=(R(20), 0, 0))
    top = 3.27
    _gable_ends(mb, W, D, top, 1.5, "plaster")
    _gable_roof(mb, W, D, top, 1.5, "roof_red", "roof_red_dark", boards=7)
    mb.box((0.6, 0.6, 1.6), (-1.6, 0.9, top + 1.2), "roof_red_dark")
    mb.box((0.7, 0.7, 0.15), (-1.6, 0.9, top + 2.05), "stone")
    # vitrine + porte
    mb.box((1.9, 0.12, 0.9), (-1.1, -D / 2 - 0.04, 1.05), "window_glow")
    mb.box((2.1, 0.16, 0.12), (-1.1, -D / 2 - 0.05, 1.55), "wood_dark")
    mb.box((0.9, 0.12, 1.3), (1.3, -D / 2 - 0.04, 0.95), "wood")
    mb.box((0.1, 0.14, 0.1), (1.6, -D / 2 - 0.1, 0.95), "metal")
    for x in (-1.4, 0, 1.4):                          # fenêtres étage
        mb.box((0.6, 0.1, 0.6), (x * 1.15, -D / 2 - 0.04, 2.65), "window_glow")
    for y in (-0.9, 0.9):
        mb.box((0.1, 0.6, 0.6), (W / 2 + 0.04, y, 2.65), "window_glow")
    # auvent rayé
    for k in range(8):
        mb.box((0.3, 0.9, 0.08), (-2.15 + k * 0.3, -D / 2 - 0.45, 1.85), "roof_red" if k % 2 else "awning_white",
               rot=(R(-25), 0, 0))
    # enseigne pain
    mb.box((0.08, 0.9, 0.08), (2.4, -D / 2 - 0.45, 2.2), "wood_dark")
    mb.box((0.9, 0.18, 0.32), (2.4, -D / 2 - 0.85, 1.9), "bread", rot=(0, R(10), 0))
    for k in range(3):
        mb.box((0.06, 0.2, 0.2), (2.15 + k * 0.25, -D / 2 - 0.86, 1.95), "wood_light", rot=(0, R(30), 0))
    # caisses de pains
    mb.box((0.8, 0.6, 0.45), (-2.0, -D / 2 - 0.7, 0.53), "wood")
    for k in range(3):
        mb.box((0.22, 0.5, 0.16), (-2.25 + k * 0.25, -D / 2 - 0.7, 0.83), "bread")


def grand_house(mb):
    W, D = 6.0, 5.0
    mb.box((W + 0.3, D + 0.3, 0.3), (0, 0, 0.15), "stone")
    mb.box((W, D, 1.7), (0, 0, 1.15), "wood_light")
    for z in (0.6, 1.0, 1.4, 1.8):
        mb.box((W + 0.04, D + 0.04, 0.05), (0, 0, z), "wood")
    mb.box((W + 0.15, D + 0.15, 0.2), (0, 0, 2.1), "wood_dark")
    mb.box((W, D, 1.6), (0, 0, 3.0), "plaster")
    top = 3.8
    _gable_ends(mb, W, D, top, 1.9, "plaster")
    _gable_roof(mb, W, D, top, 1.9, "roof_blue", "roof_blue_dark", boards=8)
    mb.box((1.2, 1.0, 0.9), (1.2, -1.5, top + 0.85), "plaster")           # lucarne
    mb.prism(1.4, 1.2, 0.6, (1.2, -1.5, top + 1.3), "roof_blue_dark", rot=(0, 0, 0))
    mb.box((0.55, 0.1, 0.5), (1.2, -2.02, top + 0.85), "window_glow")
    mb.box((0.7, 0.7, 2.2), (-2.0, 1.2, top + 1.6), "stone")
    # double porte + porche
    mb.box((1.3, 0.12, 1.4), (0, -D / 2 - 0.04, 1.0), "wood")
    mb.box((0.05, 0.14, 1.4), (0, -D / 2 - 0.08, 1.0), "wood_dark")
    mb.box((2.2, 1.0, 0.12), (0, -D / 2 - 0.5, 2.0), "roof_blue_dark", rot=(R(-12), 0, 0))
    for sx in (-1, 1):
        mb.box((0.14, 0.14, 1.7), (sx * 1.0, -D / 2 - 0.9, 1.15), "wood_dark")
    mb.box((2.4, 1.2, 0.15), (0, -D / 2 - 0.5, 0.35), "stone")
    # fenêtres + jardinières
    for x in (-2.2, 2.2):
        mb.box((0.8, 0.1, 0.8), (x, -D / 2 - 0.04, 1.2), "window_glow")
        mb.box((1.0, 0.25, 0.15), (x, -D / 2 - 0.15, 0.72), "wood")
        for k in range(4):
            mb.box((0.14, 0.14, 0.14), (x - 0.35 + k * 0.23, -D / 2 - 0.15, 0.86), "flower_pink" if k % 2 else "leaf_3")
    for x in (-2.2, -0.75, 0.75, 2.2):
        mb.box((0.65, 0.1, 0.75), (x, -D / 2 - 0.04, 3.05), "window_glow")
    for y in (-1.4, 1.4):
        mb.box((0.1, 0.8, 0.8), (W / 2 + 0.04, y, 1.2), "window_glow")
        mb.box((0.1, 0.7, 0.75), (W / 2 + 0.04, y, 3.05), "window_glow")
    # balcon
    mb.box((0.9, 2.4, 0.12), (W / 2 + 0.45, 0, 2.25), "wood_dark")
    for k in range(7):
        mb.box((0.07, 0.07, 0.5), (W / 2 + 0.85, -1.1 + k * 0.37, 2.55), "wood")
    mb.box((0.08, 2.4, 0.08), (W / 2 + 0.85, 0, 2.8), "wood_dark")


def watermill(mb):
    W, D = 4.0, 4.0
    mb.box((W + 0.3, D + 0.3, 1.3), (0, 0, 0.45), "stone")
    mb.box((W, D, 1.8), (0, 0, 2.0), "wood")
    for x in (-1.3, 0, 1.3):
        mb.box((0.12, 0.06, 1.8), (x, -D / 2 - 0.02, 2.0), "wood_dark")
    top = 2.9
    _gable_ends(mb, W, D, top, 1.6, "wood")
    _gable_roof(mb, W, D, top, 1.6, "roof_moss", "roof_moss_dark", boards=6)
    mb.box((0.9, 0.12, 1.3), (-0.8, -D / 2 - 0.04, 1.75), "wood_dark")
    mb.box((1.2, 1.0, 0.2), (-0.8, -D / 2 - 0.6, 1.0), "wood")              # palier
    mb.box((0.25, 0.4, 0.9), (-0.8, -D / 2 - 1.2, 0.55), "wood_dark")
    mb.box((0.6, 0.1, 0.6), (0.9, -D / 2 - 0.04, 2.3), "window_glow")
    mb.box((0.1, 0.6, 0.6), (-W / 2 - 0.04, 0.6, 2.3), "window_glow")
    mb.cyl(0.14, 0.14, 1.4, (W / 2 + 0.6, 0, 1.2), "metal", segs=8, rot=(0, R(90), 0))  # axe
    for k in range(3):                                                        # sacs de farine
        mb.box((0.45, 0.35, 0.55), (-1.9 + k * 0.5, -D / 2 - 0.55, 0.42), "stone_light", rot=(0, 0, R(k * 12)))


def watermill_wheel(mb):
    """Roue à aubes : origine sur l'axe, axe le long de X local."""
    Rw = 1.5
    for side in (-0.28, 0.28):
        for k in range(16):
            a = k / 16 * 2 * math.pi
            mb.box((0.1, 0.62, 0.14), (side, math.cos(a) * Rw, math.sin(a) * Rw), "wood_dark", rot=(a + R(90), 0, 0))
    for k in range(10):
        a = k / 10 * 2 * math.pi
        mb.box((0.62, 0.1, 0.42), (0, math.cos(a) * (Rw + 0.05), math.sin(a) * (Rw + 0.05)), "wood_light", rot=(a, 0, 0))
        mb.box((0.08, 0.08, Rw), (0.0, math.cos(a) * Rw / 2, math.sin(a) * Rw / 2), "wood", rot=(a - R(90), 0, 0))
    mb.cyl(0.25, 0.25, 0.7, (0, 0, 0), "metal", segs=8, rot=(0, R(90), 0))



# ── EP002 : parc aquatique (étape 1, chantier) ── AJOUT, aucun modèle existant modifié.
def _slide_segment(mb, frame, seg_len, mat_bed, mat_side):
    """Tronçon de toboggan (gouttière) dans le repère local 'frame' (X = sens de la descente)."""
    from mathutils import Matrix
    old = mb.base
    mb.base = old @ frame
    mb.box((seg_len, 0.62, 0.07), (0, 0, 0), mat_bed)
    for sy in (-1, 1):
        mb.box((seg_len, 0.07, 0.24), (0, sy * 0.31, 0.1), mat_side)
    mb.base = old


def water_park_stage1(mb):
    """Parc aquatique au départ de la rivière — ÉTAPE 1 (EP002).
    Bassin en pierre posé sur l'étang source, tour du grand toboggan à moitié construite,
    toboggan inachevé (trou au milieu), barrière de chantier. Origine = centre de l'étang.
    Couleurs : uniquement des clés EXISTANTES de la palette (palette inchangée)."""
    from mathutils import Matrix
    rng = _rng("water_park_stage1")
    H = 1.9                                   # demi-côté extérieur du bassin
    rim = 0.35
    # margelle en blocs de pierre (aspect pixel), du fond de l'étang jusqu'au-dessus du sable
    n = 8
    blk = 2 * H / n
    for k in range(n):
        c = -H + blk * (k + 0.5)
        for sx in (-1, 1):
            mat = "stone_light" if (k + (sx > 0)) % 2 == 0 else "stone"
            mb.box((blk * 0.98, rim, 0.5), (c, sx * (H - rim / 2), 0.05), mat)
            mat = "stone" if (k + (sx > 0)) % 2 == 0 else "stone_light"
            mb.box((rim, blk * 0.98, 0.5), (sx * (H - rim / 2), c, 0.05), mat)
    # bordure carrelée blanche
    for sx in (-1, 1):
        mb.box((2 * H + 0.06, rim + 0.06, 0.06), (0, sx * (H - rim / 2), 0.33), "awning_white")
        mb.box((rim + 0.06, 2 * H + 0.06, 0.06), (sx * (H - rim / 2), 0, 0.33), "awning_white")
    # eau du bassin (turquoise) + reflets
    inner = 2 * (H - rim)
    mb.box((inner, inner, 0.36), (0, 0, 0.02), "accessory_3")
    for k in range(9):
        x, y = rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3)
        mb.box((rng.choice((0.32, 0.48)), 0.1, 0.02), (x, y, 0.205), "drop_shine")
    # ligne d'eau flottante (rouge / blanc)
    for k in range(10):
        x = -H + rim + (k + 0.5) * inner / 10
        mb.box((inner / 10 * 0.9, 0.12, 0.08), (x, -0.35, 0.22), "flower_red" if k % 2 else "awning_white")
    # bouée
    for k in range(12):
        a = k / 12 * 2 * math.pi
        mb.box((0.17, 0.12, 0.1), (-0.45 + 0.3 * math.cos(a), -1.0 + 0.3 * math.sin(a), 0.24),
               "flower_red" if k % 2 else "awning_white", rot=(0, 0, a + R(90)))
    # échelle de bassin (côté caméra +X)
    for dy in (-0.22, 0.22):
        mb.box((0.06, 0.06, 0.7), (H - rim - 0.08, -0.9 + dy, 0.42), "metal")
        mb.box((0.34, 0.06, 0.06), (H - rim + 0.06, -0.9 + dy, 0.78), "metal")
    # tour du grand toboggan (coin du fond, contre la colline), à moitié construite
    tx, ty, tw = -1.25, 1.25, 0.95
    for sx in (-1, 1):
        for sy in (-1, 1):
            hgt = 2.7 if (sx, sy) != (1, -1) else 2.0             # un poteau pas encore à hauteur
            mb.box((0.17, 0.17, hgt), (tx + sx * tw / 2, ty + sy * tw / 2, 0.3 + hgt / 2 - 0.3), "wood")
    for z in (0.9, 1.6):                                         # traverses
        mb.box((tw + 0.17, 0.1, 0.1), (tx, ty + tw / 2, z), "wood_dark")
        mb.box((0.1, tw + 0.17, 0.1), (tx - tw / 2, ty, z), "wood_dark")
    mb.box((0.08, 1.25, 0.08), (tx - tw / 2 - 0.02, ty, 1.25), "wood_dark", rot=(R(40), 0, 0))
    for k in range(3):                                           # plancher : 3 planches sur 6
        mb.box((tw + 0.1, tw / 6 * 0.92, 0.07), (tx, ty + tw / 2 - (k + 0.5) * tw / 6, 2.2), "wood_light")
    for k in range(6):                                           # échelle côté -Y (face caméra)
        mb.box((0.5, 0.08, 0.07), (tx - 0.05, ty - tw / 2 - 0.06, 0.45 + k * 0.3), "wood_light")
    mb.box((0.06, 0.06, 0.9), (tx - tw / 2, ty + tw / 2, 2.65), "wood_light")   # garde-corps entamé
    mb.box((tw, 0.06, 0.06), (tx, ty + tw / 2, 2.55), "wood_light")
    # toboggan : de la tour vers le bassin, avec un TROU au milieu (pas encore payé !)
    p0 = Vector((tx + 0.55, ty - 0.05, 2.15))                   # descend vers +X : vu de profil
    p1 = Vector((1.15, 0.95, 0.42))
    d = p1 - p0
    horiz = math.hypot(d.x, d.y)
    pitch = math.atan2(-d.z, horiz)
    yaw = math.atan2(d.y, d.x)
    N = 9
    seg = d.length / N
    rotm = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y")
    for k in range(N):
        if k in (3, 4, 5):
            continue
        c = p0 + d * ((k + 0.5) / N)
        frame = Matrix.Translation(c) @ rotm
        _slide_segment(mb, frame, seg * 1.02, "accessory_2", "flower_yellow")
    # piliers du bas du toboggan
    for k in (6, 8):
        c = p0 + d * ((k + 0.5) / N)
        mb.box((0.12, 0.12, c.z - 0.15), (c.x, c.y, (c.z + 0.15) / 2), "wood_dark")
    # tronçons en attente posés au sol (côté -X, sur le sable)
    for k in range(3):
        mb.box((1.0, 0.62, 0.07), (-2.35, 0.25 + k * 0.05, 0.05 + k * 0.08), "accessory_2", rot=(0, 0, R(80 + k * 6)))
    for k in range(4):                                           # pile de planches
        mb.box((1.2, 0.18, 0.1), (-2.3, -0.75 + (k % 2) * 0.03, 0.05 + k * 0.1), "wood_light" if k % 2 else "wood",
               rot=(0, 0, R(88 + k * 3)))
    # barrière de chantier jaune / noir (devant, côté -Y)
    bx0, bx1, by = -1.3, 0.7, -H - 0.35
    for x in (bx0, bx1):
        mb.box((0.1, 0.1, 0.8), (x, by, 0.4), "metal")
        mb.box((0.32, 0.32, 0.08), (x, by, 0.04), "rock_dark")
    nst = 8
    for k in range(nst):
        x = bx0 + (k + 0.5) * (bx1 - bx0) / nst
        mb.box(((bx1 - bx0) / nst, 0.07, 0.2), (x, by - 0.06, 0.62), "flower_yellow" if k % 2 == 0 else "window_dark")
    # petit panneau de chantier (planche vierge + bandes)
    mb.box((0.08, 0.08, 1.0), (1.5, -2.35, 0.5), "wood_dark")
    mb.box((0.7, 0.07, 0.5), (1.5, -2.41, 0.95), "wood_light")
    for k in range(4):
        mb.box((0.16, 0.08, 0.08), (1.24 + k * 0.17, -2.43, 0.74), "flower_yellow" if k % 2 == 0 else "window_dark")


BUILDINGS = {
    "abandoned_house": dict(fn=abandoned_house, footprint=(4.4, 4.4),
                            parts={"door": dict(fn=abandoned_door, loc=(-0.5, -1.96, 0.3))}),
    "bakery": dict(fn=bakery, footprint=(5.4, 5.6), parts={}),
    "grand_house": dict(fn=grand_house, footprint=(7.4, 6.4), parts={}),
    "watermill": dict(fn=watermill, footprint=(5.0, 5.4),
                      parts={"wheel": dict(fn=watermill_wheel, loc=(2.6, 0, 1.2))}),
    "water_park_stage1": dict(fn=water_park_stage1, footprint=(5.0, 5.0), parts={}),
}


def building_meshes(btype):
    spec = BUILDINGS[btype]
    main = _cached(f"MESH_bld_{btype}", spec["fn"])
    parts = {k: (_cached(f"MESH_bld_{btype}_{k}", v["fn"]), v["loc"]) for k, v in spec["parts"].items()}
    return main, parts


# ───────────────────────────── MOFUS ─────────────────────────────
SPECIES = ["champignon", "feuille", "caillou", "flamme", "goutte"]
ACCESSORIES = ["aucun", "fleur", "noeud", "echarpe"]
# Proportions VERROUILLÉES par espèce (hauteur des yeux, rayon du corps)
SPECIES_SPEC = {
    "champignon": dict(eye_z=0.25, body_r=0.24, front=-0.235),
    "feuille": dict(eye_z=0.31, body_r=0.26, front=-0.245),
    "caillou": dict(eye_z=0.29, body_r=0.29, front=-0.27),
    "flamme": dict(eye_z=0.29, body_r=0.25, front=-0.24),
    "goutte": dict(eye_z=0.29, body_r=0.26, front=-0.25),
}
HEAD_HEIGHT = {"champignon": 0.72, "feuille": 0.78, "caillou": 0.6, "flamme": 0.85, "goutte": 0.85}


def _mofu_body(species, variant, accessory):
    key = f"MESH_mofu_{species}_{variant}_{accessory}"
    col_hex = SPECIES_VARIANTS[species][variant % len(SPECIES_VARIANTS[species])]
    cmat = get_mat(f"mofu_{species}_v{variant}", col_hex)
    sp = SPECIES_SPEC[species]

    def build(mb):
        if species == "champignon":
            mb.sphere(0.24, (0, 0, 0.25), "mush_cream", scale=(1, 1, 1.1))
            mb.sphere(0.36, (0, 0, 0.53), cmat, scale=(1, 1, 0.55))
            for a, e in [(0, 0.55), (72, 0.35), (144, 0.5), (216, 0.4), (288, 0.6), (30, 0.95)]:
                ra = R(a)
                rr = 0.36 * math.cos(e) * 0.98
                z = 0.53 + 0.36 * 0.55 * math.sin(e)
                mb.sphere(0.06, (math.cos(ra) * rr, math.sin(ra) * rr, z), "mush_dot", scale=(1, 1, 0.5), subdiv=1)
        elif species == "feuille":
            mb.sphere(0.26, (0, 0, 0.29), cmat, scale=(1, 0.95, 1.1))
            mb.box((0.04, 0.04, 0.14), (0, 0, 0.62), "leaf_body_dark")
            mb.sphere(0.16, (-0.1, 0, 0.72), "leaf_body_dark", scale=(1, 0.35, 0.45), rot=(0, R(35), 0))
            mb.sphere(0.13, (0.09, 0, 0.7), cmat, scale=(1, 0.35, 0.45), rot=(0, R(-40), 0))
        elif species == "caillou":
            mb.sphere(0.29, (0, 0, 0.27), cmat, scale=(1.1, 1, 0.92), subdiv=1, smooth=False)
            for dx, dy in [(-0.06, 0.02), (0.05, 0.06), (0.0, -0.04), (0.1, -0.02)]:
                mb.box((0.1, 0.1, 0.07), (dx, dy, 0.53), "pebble_moss")
        elif species == "flamme":
            mb.sphere(0.25, (0, 0, 0.27), cmat)
            mb.cyl(0.2, 0.0, 0.3, (0, 0.02, 0.56), cmat, segs=10, smooth=True)
        elif species == "goutte":
            mb.sphere(0.26, (0, 0, 0.27), cmat)
            mb.cyl(0.205, 0.0, 0.34, (0, 0.0, 0.58), cmat, segs=12, smooth=True)
            mb.sphere(0.05, (-0.13, -0.15, 0.42), "drop_shine", scale=(1, 0.5, 1.4), subdiv=1)
        f = sp["front"]
        for sx in (-1, 1):
            mb.sphere(0.042, (sx * 0.16, f + 0.025, sp["eye_z"] - 0.07), "mofu_cheek", scale=(1.2, 0.4, 0.7), subdiv=1)
            mb.sphere(0.06, (sx * 0.1, -0.04, 0.03), "mofu_feet", scale=(1.2, 1.5, 0.55), subdiv=1)
        if accessory == "fleur":
            mb.box((0.1, 0.1, 0.1), (0.17, -0.05, HEAD_HEIGHT[species] - 0.12), "flower_pink")
            mb.box((0.05, 0.05, 0.05), (0.17, -0.1, HEAD_HEIGHT[species] - 0.12), "flower_yellow")
        elif accessory == "noeud":
            for sx in (-1, 1):
                mb.box((0.11, 0.06, 0.09), (sx * 0.07, 0.05, HEAD_HEIGHT[species] - 0.04), "accessory_1", rot=(0, R(sx * 20), 0))
        elif accessory == "echarpe":
            mb.cyl(sp["body_r"] * 0.98, sp["body_r"] * 0.9, 0.07, (0, 0, 0.13), "accessory_3", segs=12)
            mb.box((0.07, 0.05, 0.16), (0.1, sp["front"] + 0.03, 0.06), "accessory_3")

    return _cached(key, build)


def _mofu_eyes(species):
    sp = SPECIES_SPEC[species]

    def build(mb):
        for sx in (-1, 1):
            mb.sphere(0.05, (sx * 0.085, 0, 0), "mofu_eye", scale=(0.9, 0.6, 1.25), subdiv=2)
            mb.sphere(0.017, (sx * 0.085 - 0.015, -0.028, 0.025), "mofu_eye_shine", subdiv=1)
    return _cached(f"MESH_mofu_eyes_{species}", build), (0, sp["front"] + 0.005, sp["eye_z"])


def _mofu_mouth(species):
    sp = SPECIES_SPEC[species]

    def build(mb):
        mb.sphere(0.03, (0, 0, 0), "mofu_mouth", scale=(1.4, 0.5, 0.8), subdiv=1)
    return _cached("MESH_mofu_mouth", build), (0, sp["front"] + 0.012, sp["eye_z"] - 0.085)


def _flame_tip():
    def build(mb):
        mb.cyl(0.12, 0.0, 0.26, (0, 0, 0.13), "flame_tip", segs=8, smooth=True)
    return _cached("MESH_mofu_flame_tip", build)


def build_mofu(mofu: dict, collection):
    """Crée la hiérarchie d'un Mofu. Retourne l'objet racine (Empty).

    racine (position/rotation) -> squash (étirement) -> corps, yeux, bouche [, flamme]
    """
    pid = mofu["id"]
    sp = mofu["species"]
    var = mofu["appearance"]["color_variant"]
    acc = mofu["appearance"]["accessory"]
    root = bpy.data.objects.new(pid, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.3
    collection.objects.link(root)
    x, y, z = mofu["home"]
    root.location = (x, y, z)
    root.rotation_euler = (0, 0, R(mofu.get("facing_deg", 45)))
    squash = bpy.data.objects.new(f"{pid}__squash", None)
    squash.empty_display_size = 0.1
    collection.objects.link(squash)
    squash.parent = root
    body = new_object(f"{pid}__body", _mofu_body(sp, var, acc), collection, parent=squash)
    em, eloc = _mofu_eyes(sp)
    eyes = new_object(f"{pid}__eyes", em, collection, loc=eloc, parent=squash)
    mm, mloc = _mofu_mouth(sp)
    mouth = new_object(f"{pid}__mouth", mm, collection, loc=mloc, parent=squash)
    mouth.scale = (1, 1, 0.6)
    if sp == "flamme":
        new_object(f"{pid}__tip", _flame_tip(), collection, loc=(0, 0.02, 0.5), parent=squash)
    for o in [root, squash, body, eyes, mouth]:
        o["pv_id"] = pid
    root["pv_type"] = "mofu"
    root["pv_species"] = sp
    root["pv_name"] = mofu["name"]
    root["pv_permanent"] = True
    return root

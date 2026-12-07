"""EP004 — « Tu t'abonnes, tu tombes du ciel ! Le champ d'Assya est fini... et Champi tombe à l'eau »

Mise en scène (secondes) — voix, titres et overlays : voir episode.json.
  0–4.3    ACCROCHE : « Abonné n°20 » tombe du ciel chez lui (la place « ton Mofu ici ? » de l'EP003)
  4.3–6.6  « Abonné n°21 » tombe du ciel
  6.6–9.8  « Abonné n°22 » tombe du ciel à côté du n°20 ; « bienvenue à vous trois »
  9.8–13.5 plan large du village : 22 abonnés = 22 habitants, tout le monde saute
  13.5–22.6 champ d'Assya : 3 pièces arrivent, l'étape 2 (bld_0005) pousse -> champ terminé
  22.6–33.3 bord de la rivière (bout du chemin) : Champi veut traverser... et tombe à l'eau, ressort, « BRRR ! »
  33.3–39.8 les fondateurs le rejoignent ; carte du commentaire de M' « un pont pour la rivière !! »
  39.8–48.8 le pont (bld_0006, étape 1) sort de l'eau ; Champi marche jusqu'au bout... il manque la moitié
  48.8–56.2 la vraie place libre suivante : « TON MOFU ICI ? » (rayon de lumière)
  56.2–63.5 plan large, tout le monde saute ; « LE PRÉNOM DE TON MOFU ? »
Éléments TEMPORAIRES (collection EP004_SCENE) : pièces, rayon de lumière, repère, gouttes/étincelles.
bld_0005 et bld_0006 sont PERMANENTS : seule leur apparition (échelle) est animée dans ce fichier d'épisode.
Les chutes du ciel, la baignade de Champi et les rassemblements sont des déplacements d'épisode uniquement.
"""
import math
import random
import sys
from pathlib import Path

from mathutils import Vector

from pvlib.anim import burst
from pvlib.builder import MeshBuilder, new_object
from pvlib.materials import get_mat
from pvlib.models import bridge_deck_z

YAW21 = 75
FIELD = (14.0, 6.5)
GATE = (15.2, 3.5)                     # entrée du champ (côté -Y)
BRIDGE = (3.05, 1.52)
BRIDGE_ROT = 50.3
U = (math.cos(math.radians(BRIDGE_ROT)), math.sin(math.radians(BRIDGE_ROT)))   # axe du pont (+ = village)
N = (-U[1], U[0])


def bridge_pt(x, off=0.0):
    return (BRIDGE[0] + x * U[0] + off * N[0], BRIDGE[1] + x * U[1] + off * N[1])


def run(ctx):
    tl, cam, col, ev = ctx.tl, ctx.cam, ctx.col, ctx.events
    rng = random.Random(4)
    END = ctx.duration
    sparkle = get_mat("sparkle")
    founders = {k: ctx.mofu(k) for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf")}
    ch, fe, ga, br, pl = (founders[k] for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf"))
    abos = [ctx.mofu(f"Abonné n°{k}") for k in range(1, 20)]
    n20, n21, n22 = (ctx.mofu(f"Abonné n°{k}") for k in (20, 21, 22))
    homes = {mo["name"]: mo["home"] for mo in ctx.state["mofus"]}
    species = {mo["name"]: mo["species"] for mo in ctx.state["mofus"]}
    everyone = [ch, fe, ga, br, pl] + abos + [n20, n21, n22]
    H = {k: homes[f"Abonné n°{k}"] for k in (20, 21, 22)}
    spot = _free_spot(ctx)

    # ───────── caméra ─────────
    K = cam.key
    K(0.0, (H[20][0], H[20][1], 0.9), 57, 45, 5.0)
    K(4.0, (H[20][0], H[20][1], 0.9), 57, 45, 4.5)
    K(4.3, (H[21][0], H[21][1], 0.9), 57, YAW21, 5.0, cut=True)       # lacet tourné : le toit de la maison
    K(6.3, (H[21][0], H[21][1], 0.9), 57, YAW21, 4.7)                 # cacherait le n°21 à 45°
    mid = ((H[20][0] + H[22][0]) / 2, (H[20][1] + H[22][1]) / 2)
    K(6.6, (mid[0], mid[1], 0.9), 57, 45, 6.8, cut=True)
    K(9.5, (mid[0], mid[1], 0.9), 57, 45, 6.3)
    K(9.8, (7.6, 8.2, 0.0), 57, 45, 18.0, cut=True)
    K(13.2, (7.6, 8.2, 0.0), 57, 45, 17.0)
    K(13.5, (15.0, 6.2, 0.3), 57, 45, 11.0, cut=True)
    K(22.3, (15.0, 6.2, 0.3), 57, 45, 10.2)
    K(22.6, (4.25, 2.6, 0.5), 57, 45, 5.6, cut=True)
    K(26.5, (4.2, 2.6, 0.5), 57, 45, 5.2)
    K(27.4, (4.1, 2.45, 0.4), 57, 45, 5.6)
    K(33.0, (4.3, 2.5, 0.4), 57, 45, 5.8)
    K(33.3, (4.6, 2.7, 1.9), 57, 45, 8.0, cut=True)             # la carte du commentaire est en haut
    K(39.5, (4.6, 2.7, 1.9), 57, 45, 7.6)
    K(39.8, (BRIDGE[0] + 0.3, BRIDGE[1] + 0.4, 0.6), 57, 45, 7.6, cut=True)
    K(42.2, (BRIDGE[0] + 0.3, BRIDGE[1] + 0.4, 0.6), 57, 45, 7.2)
    K(44.6, (BRIDGE[0] + 0.1, BRIDGE[1] + 0.2, 0.7), 57, 45, 5.6)
    K(48.5, (BRIDGE[0] + 0.1, BRIDGE[1] + 0.2, 0.7), 57, 45, 5.2)
    K(48.8, (spot[0] - 0.1, spot[1] - 0.4, 0.6), 57, 45, 7.0, cut=True)
    K(55.9, (spot[0] - 0.1, spot[1] - 0.4, 0.6), 57, 45, 6.3)
    K(56.2, (2.6, 9.4), 57, 45, 33.0, cut=True)
    K(END, (2.6, 9.4), 57, 43, 34.5)
    for t, s in [(4.3, "whoosh"), (6.6, "whoosh"), (9.8, "whoosh"), (13.5, "whoosh"), (22.6, "whoosh"),
                 (33.3, "whoosh"), (39.8, "whoosh"), (48.8, "whoosh"), (56.2, "whoosh_big")]:
        ev.append({"t": t, "sfx": s})

    for mo in everyone:
        mo.hold(0.0)
    snd = {"champignon": "pop", "feuille": "pop", "caillou": "pop_low", "flamme": "pop_fire", "goutte": "splash"}

    # ───────── 0–9.8 : les 3 nouveaux tombent du ciel ─────────
    land = {}
    for k, t0 in ((20, 0.0), (21, 4.55), (22, 6.85)):
        mo = (n20, n21, n22)[k - 20]
        land[k] = _fall(mo, ctx, t0, H[k][:2], snd[species[f"Abonné n°{k}"]], rng,
                        h=3.4 if k == 20 else 7.5, dur=0.58 if k == 20 else 0.72)   # n°20 visible dès l'image 1
    for k, mo in ((20, n20), (21, n21), (22, n22)):
        mo.turn_to(land[k] + 0.45, YAW21 if k == 21 else 45.0, 0.2)    # face à la caméra du plan
        mo.smile_open(land[k] + 0.6, 0.6)
    n20.jump_joy(2.2, n=2, h=0.4, sound="chirp")
    n21.jump_joy(land[21] + 0.7, n=2, h=0.4, sound="chirp")
    n21.face_camera(6.7)
    for k, mo in enumerate(_near(ctx, everyone, H[20], 3.2, exclude=(n20, n21, n22))):
        mo.face_point(0.9 + 0.08 * k, H[20][:2])
        mo.jump_joy(1.5 + 0.1 * k, n=2, h=0.35, sound="squeak" if k == 0 else None)
    for k, mo in enumerate((n20, n22)):                        # « bienvenue à vous trois »
        mo.face_camera(8.0)
        mo.jump_joy(8.1 + 0.08 * k, n=2, h=0.45, sound="squeak" if k == 0 else None)
    n21.jump_joy(8.15, n=2, h=0.45, sound=None)

    # ───────── 9.8–13.5 : 22 abonnés = 22 habitants ─────────
    for k, mo in enumerate(everyone):
        if mo is pl:
            continue
        mo.face_camera(9.9 + 0.015 * k)
        mo.jump_joy(10.5 + 0.035 * k, n=2, h=0.48, sound="squeak" if k == 0 else None)
    pl.face_camera(9.9)
    pl.jump_joy(10.6, n=2, h=0.4, sound="chirp")

    # ───────── 13.5–22.6 : les 3 pièces terminent le champ ─────────
    for mo, xy in ((fe, (11.95, 7.6)), (br, (12.05, 8.75))):          # visibles (cf. EP003), pas sous l'arbre
        mo.hold(13.45)
        mo.place(13.5, xy, 0.0)
        mo.face_point(13.7, (FIELD[0] + 1.2, FIELD[1]))
    target = (FIELD[0] + 2.6, FIELD[1] + 0.8, 0.9)            # la parcelle à finir (fond de la dernière colonne)
    for k in range(3):
        c = _coin(col, f"EP004_coin_{k}")
        t_arr = _coin_fly(c, tl, 13.9 + 0.5 * k, (FIELD[0] - 4.5 + 0.4 * k, FIELD[1] - 3.5 + 0.6 * k, 2.4), target)
        ev.append({"t": round(t_arr, 3), "sfx": "coin"})
    field2 = ctx.obj("bld_0005")
    _grow(field2, tl, 15.6)
    ev.append({"t": 15.6, "sfx": "build"})
    ev.append({"t": 15.6, "sfx": "ding", "gain": 0.7})
    burst(col, tl, 15.7, target, sparkle, n=30, speed=3.0, up=1.4, rng=rng, gravity=1.5, life=1.1)
    burst(col, tl, 15.6, (GATE[0], GATE[1], 1.6), get_mat("flower_pink"), n=16, speed=2.0, up=1.4, rng=rng,
          gravity=1.6, life=1.0)
    burst(col, tl, 15.6, (target[0], target[1], 0.2), get_mat("soil"), n=14, speed=2.0, up=0.6, gravity=0.8,
          rng=rng)
    fe.jump_joy(16.0, n=3, h=0.5, sound="squeak")
    br.jump_joy(16.1, n=3, h=0.55, sound=None)
    fe.face_camera(18.6)
    br.face_camera(18.7)
    fe.smile_open(19.2, 0.8)
    fe.jump_joy(20.2, n=2, h=0.45, sound="squeak")
    br.jump_joy(20.3, n=2, h=0.45, sound=None)

    # ───────── 22.6–33.3 : Champi tombe à l'eau ─────────
    ch.hold(22.55)
    ch.place(22.6, (4.45, 3.25), 220)
    t = ch.hop_to(23.0, (4.5, 2.7))
    water = (3.72, 2.3)
    ch.face_point(t + 0.1, water)
    ch.look_around(23.9, 1.2)
    ch.tilt_head(25.2)
    ch.face_point(26.0, water)
    ch._sq(26.2, (1, 1, 1))
    ch._sq(26.45, (1.2, 1.2, 0.75))                            # il prend son élan
    ch._sq(26.62, (0.85, 0.85, 1.25))
    ev.append({"t": 26.6, "sfx": "whoosh", "gain": 0.8})
    p0 = Vector(ch.pos)
    pw = Vector((water[0], water[1], -0.42))
    ch._key_loc(26.55, p0)
    ch._key_loc(26.95, (p0 + pw) / 2 + Vector((0, 0, 0.75)))
    ch._key_loc(27.3, pw)
    ch._sq(27.3, (1.3, 1.3, 0.7))
    ch._sq(27.5, (1, 1, 1))
    ev.append({"t": 27.3, "sfx": "splash", "gain": 1.0})
    burst(col, tl, 27.3, (water[0], water[1], 0.1), get_mat("drop_shine"), n=36, speed=2.4, up=2.8, rng=rng)
    burst(col, tl, 27.35, (water[0], water[1], 0.1), get_mat("water"), n=20, speed=1.9, up=2.2, rng=rng)
    drift = [(27.8, (3.78, 2.2, -0.3)), (28.3, (3.86, 2.1, -0.38)), (28.8, (3.95, 2.02, -0.3)),
             (29.2, (4.02, 1.98, -0.34))]
    for tt, p in drift:                                         # il flotte et dérive un peu
        ch._key_loc(tt, Vector(p))
    ch.face_camera(27.9)
    out = Vector((4.72, 2.28, 0.0))
    ch._key_loc(29.25, Vector(drift[-1][1]))
    ch._key_loc(29.55, (Vector(drift[-1][1]) + out) / 2 + Vector((0, 0, 0.6)))
    ch._key_loc(29.8, out)
    ch.pos = out
    ch._sq(29.8, (1.2, 1.2, 0.8))
    ch._sq(29.95, (1, 1, 1))
    ev.append({"t": 29.8, "sfx": "hop", "gain": 0.8})
    for k in range(12):                                         # il s'ébroue
        ch._sq(30.0 + 0.07 * k, (1.14, 0.9, 0.97) if k % 2 else (0.9, 1.14, 0.97))
    ch._sq(30.9, (1, 1, 1))
    burst(col, tl, 30.0, (out.x, out.y, 0.5), get_mat("drop_shine"), n=22, speed=2.2, up=1.0, rng=rng,
          gravity=2.5, life=0.7)
    ev.append({"t": 30.0, "sfx": "squeak", "gain": 0.6})
    ch.face_camera(30.95)
    ch.jump_joy(31.25, n=2, h=0.45, sound="squeak")

    # ───────── 33.3–39.8 : les fondateurs arrivent ; « vous l'aviez demandé » ─────────
    bank = {ga: (5.35, 2.05), br: (5.3, 3.05), pl: (5.75, 2.55)}
    for mo, xy in bank.items():
        mo.hold(33.25)
        mo.place(33.3, xy, 225)
        mo.face_point(33.5, water)
    ch.face_point(33.5, water)
    for k, mo in enumerate((ch, ga, br, pl)):
        mo.face_camera(35.2 + 0.06 * k)
        mo.jump_joy(35.6 + 0.08 * k, n=2, h=0.42, sound="squeak" if k == 0 else None)
    ga.look_around(37.0, 1.4)
    pl.call_out(37.4)

    # ───────── 39.8–48.8 : le pont commence ─────────
    side = {ch: bridge_pt(3.3, 0.0), ga: bridge_pt(2.7, -1.25), br: bridge_pt(2.9, 1.25), pl: bridge_pt(3.6, -1.1)}
    for mo, xy in side.items():
        mo.hold(39.75)
        mo.place(39.8, xy, BRIDGE_ROT + 180)
    bridge = ctx.obj("bld_0006")
    _grow(bridge, tl, 40.6)
    ev.append({"t": 40.6, "sfx": "build"})
    ev.append({"t": 41.0, "sfx": "build", "gain": 0.5})
    burst(col, tl, 40.7, (*bridge_pt(1.4), 1.0), sparkle, n=30, speed=3.0, up=1.5, rng=rng, gravity=1.5, life=1.1)
    burst(col, tl, 40.6, (*bridge_pt(0.0), 0.0), get_mat("drop_shine"), n=20, speed=2.0, up=1.8, rng=rng)
    for k, mo in enumerate((ga, br, pl)):
        mo.jump_joy(41.2 + 0.1 * k, n=3, h=0.5, sound="squeak" if k == 0 else None)
    # Champi marche sur le tablier jusqu'au bout (la moitié côté village)
    t = 42.3
    xs = [2.45, 1.75, 1.1, 0.5]
    ch.face_point(42.1, bridge_pt(0.0))
    for x in xs:
        px, py = bridge_pt(x)
        p = Vector((px, py, bridge_deck_z(x) + 0.04))
        ch._key_loc(t, ch.pos)
        ch._sq(t, (1.12, 1.12, 0.84))
        ch._key_loc(t + 0.18, (ch.pos + p) / 2 + Vector((0, 0, 0.3)))
        ch._key_loc(t + 0.36, p)
        ch._sq(t + 0.36, (1.14, 1.14, 0.82))
        ch._sq(t + 0.45, (1, 1, 1))
        ev.append({"t": round(t + 0.36, 3), "sfx": "creak", "gain": 0.25})
        ch.pos = p
        t += 0.55
    ch.look_around(t + 0.2, 1.3)
    ch.face_point(t + 1.6, bridge_pt(-2.6))
    ch.tilt_head(t + 1.9)
    _sad(ch, 45.6, 47.6)
    ev.append({"t": 45.6, "sfx": "sad", "gain": 0.6})
    ch.face_camera(47.7)
    for mo in (ga, br, pl):
        mo.face_point(44.0, bridge_pt(-2.6))

    # ───────── 48.8–56.2 : « ton Mofu ici ? » ─────────
    around = [(spot[0] - 0.95, spot[1] - 0.55), (spot[0] + 0.85, spot[1] - 0.6), (spot[0] - 0.4, spot[1] - 1.35),
              (spot[0] + 0.5, spot[1] - 1.45)]
    group = (fe, ga, br, pl)
    for mo, xy in zip(group, around):
        mo.hold(48.75)
        mo.place(48.8, xy, 45)
    beam = _beam(col, spot)
    _beam_anim(beam, tl, 49.4, 55.9)
    ev.append({"t": 49.4, "sfx": "whoosh_big", "gain": 0.5})
    mk = _spot_marker(col, spot)
    _pop(mk, tl, 49.9)
    ev.append({"t": 49.9, "sfx": "ding", "gain": 0.8})
    burst(col, tl, 50.0, (*spot, 0.6), sparkle, n=16, speed=1.5, up=1.4, rng=rng, gravity=1.0)
    for k, mo in enumerate(group):
        mo.face_point(49.6 + 0.05 * k, spot)
        mo.jump_joy(52.4 + 0.07 * k, n=2, h=0.42, sound="squeak" if k == 0 else None)
        mo.face_camera(54.4 + 0.05 * k)

    for mo in (ch, fe, ga, br, pl):                            # retour à la maison pour le plan large
        mo.hold(56.15)
        mo.place(56.2, homes[mo.name][:2], 45)

    # ───────── 56.2–63.5 : plan large, tout le monde saute ─────────
    for k, mo in enumerate(everyone):
        if mo is pl:
            continue
        mo.face_camera(56.3 + 0.02 * k)
        mo.jump_joy(57.4 + 0.035 * k, n=2, h=0.5, sound="squeak" if k == 0 else None)
        mo.jump_joy(60.6 + 0.03 * k, n=2, h=0.45, sound=None)
    pl.jump_joy(57.6, n=3, h=0.4, sound="chirp")
    pl.jump_joy(60.8, n=2, h=0.35, sound=None)

    for mo in everyone:
        mo.finalize(END)

    head = Vector((0, 0, 1.0))
    ctx.track("champi_head", lambda: ch.root.matrix_world.translation + head)
    ctx.track("new_20", lambda: n20.root.matrix_world.translation + Vector((0, 0, 1.15)))
    ctx.track("new_21", lambda: n21.root.matrix_world.translation + Vector((0, 0, 1.15)))
    ctx.track("new_22", lambda: n22.root.matrix_world.translation + Vector((0, 0, 1.15)))
    ctx.track("free_spot", lambda: Vector((spot[0], spot[1], 1.0)))


# ───────────────────────── utilitaires ─────────────────────────
def _free_spot(ctx):
    """Prochaine place libre réelle (même règle que add_character.py) : la place du prochain abonné."""
    here = str(Path(__file__).resolve().parents[2] / "SCRIPTS")
    if here not in sys.path:
        sys.path.insert(0, here)
    from add_character import free_spot
    return free_spot(ctx.state, ctx.grid)


def _near(ctx, mofus, xy, r, exclude=()):
    return [mo for mo in mofus if mo not in exclude and math.hypot(mo.pos.x - xy[0], mo.pos.y - xy[1]) < r]


def _fall(mo, ctx, t0, xy, sound, rng, h=7.5, dur=0.72):
    """Un nouveau Mofu tombe du ciel sur sa maison (étiré pendant la chute, écrasé à l'arrivée)."""
    tl = ctx.tl
    zg = ctx.ground(*xy)
    mo.hidden_until(max(0.0, t0 - 0.05))
    mo.yaw = 45.0
    mo._key_yaw(0.0, mo.yaw)
    mo._key_loc(0.0, Vector((xy[0], xy[1], zg + h)))
    mo._sq(t0, (0.8, 0.8, 1.35))
    for k in range(6):
        u = k / 5
        mo._key_loc(t0 + dur * u, Vector((xy[0], xy[1], zg + h * (1 - u * u))))
    t1 = t0 + dur
    mo.pos = Vector((xy[0], xy[1], zg))
    mo._sq(t1 - 0.04, (0.85, 0.85, 1.3))
    mo._sq(t1 + 0.02, (1.45, 1.45, 0.58))
    mo._sq(t1 + 0.16, (0.88, 0.88, 1.18))
    mo._sq(t1 + 0.3, (1.0, 1.0, 1.0))
    mo.events.append({"t": round(t0 + 0.05, 3), "sfx": "whoosh", "gain": 0.55})
    mo.events.append({"t": round(t1, 3), "sfx": sound})
    mo.events.append({"t": round(t1, 3), "sfx": "hop", "gain": 1.0})
    burst(ctx.col, tl, t1, (xy[0], xy[1], zg + 0.1), get_mat("stone_light"), n=14, speed=2.0, up=0.5,
          gravity=0.8, rng=rng, life=0.7)
    burst(ctx.col, tl, t1 + 0.05, (xy[0], xy[1], zg + 0.5), get_mat("sparkle"), n=12, speed=1.8, up=1.2,
          rng=rng, gravity=1.0)
    mo.visible_from = t0
    return t1


def _grow(obj, tl, t):
    """Caché jusqu'à t, puis pousse du sol (échelle Z) avec rebond — même effet que les épisodes précédents."""
    for f, s in ((1, (0.001,) * 3), (tl.f(t) - 1, (0.001,) * 3), (tl.f(t), (1, 1, 0.001)),
                 (tl.f(t + 0.55), (1, 1, 1.1)), (tl.f(t + 0.78), (1, 1, 0.96)), (tl.f(t + 1.0), (1, 1, 1))):
        obj.scale = s
        obj.keyframe_insert("scale", frame=f)


def _pop(obj, tl, t):
    for f, s in ((1, 0.001), (tl.f(t), 0.001), (tl.f(t + 0.15), 1.2), (tl.f(t + 0.28), 0.92),
                 (tl.f(t + 0.4), 1.0)):
        obj.scale = (s, s, s)
        obj.keyframe_insert("scale", frame=f)


def _sad(mo, t0, t1):
    mo._sq(t0, (1, 1, 1))
    mo._sq(t0 + 0.25, (1.12, 1.12, 0.82))
    mo._sq(t1 - 0.2, (1.1, 1.1, 0.84))
    mo._sq(t1, (1, 1, 1))


def _coin(col, name):
    import bpy
    if "MESH_EP004_coin" not in bpy.data.meshes:
        mb = MeshBuilder()
        mb.cyl(0.16, 0.16, 0.05, (0, 0, 0), "flower_yellow", segs=12, rot=(math.radians(90), 0, 0))
        mb.cyl(0.09, 0.09, 0.06, (0, 0, 0), "holo_gold", segs=10, rot=(math.radians(90), 0, 0))
        mb.to_mesh("MESH_EP004_coin")
    return new_object(name, bpy.data.meshes["MESH_EP004_coin"], col)


def _coin_fly(o, tl, t, p0, p1, dur=0.9):
    """Une pièce traverse l'écran en arc jusqu'à la parcelle, puis disparaît. Retourne l'instant d'arrivée."""
    for f, s in ((1, 0.001), (tl.f(t) - 1, 0.001), (tl.f(t), 2.6), (tl.f(t + 0.12), 2.1),
                 (tl.f(t + dur), 2.1), (tl.f(t + dur + 0.12), 0.001)):              # grosses pièces (plan large)
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=f)
    for k in range(7):
        u = k / 6
        o.location = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u,
                      p0[2] + (p1[2] - p0[2]) * u + 1.6 * math.sin(math.pi * u))
        o.keyframe_insert("location", frame=tl.f(t + dur * u))
    for tt, a in ((t, 0), (t + dur, 900)):
        o.rotation_euler = (0, 0, math.radians(a))
        o.keyframe_insert("rotation_euler", index=2, frame=tl.f(tt))
    return t + dur


def _spot_marker(col, spot):
    """Cadre lumineux « place libre pour ton Mofu » (TEMPORAIRE)."""
    mat = get_mat("marker")
    mb = MeshBuilder()
    w = 0.9
    for s in (-1, 1):
        mb.box((w, 0.1, 0.06), (0, s * w / 2, 0.04), mat)
        mb.box((0.1, w, 0.06), (s * w / 2, 0, 0.04), mat)
    me = mb.to_mesh("MESH_EP004_spot")
    return new_object("EP004_spot_marker", me, col, loc=(spot[0], spot[1], 0.02))


def _beam(col, spot):
    """Rayon de lumière venu du ciel sur la place libre (TEMPORAIRE) : « c'est toi qui tombes du ciel »."""
    mb = MeshBuilder()
    mb.box((0.5, 0.5, 9.0), (0, 0, 4.5), get_mat("holo"))
    mb.box((0.7, 0.7, 0.04), (0, 0, 0.03), get_mat("holo_gold"))
    me = mb.to_mesh("MESH_EP004_beam")
    return new_object("EP004_beam", me, col, loc=(spot[0], spot[1], 0.0))


def _beam_anim(o, tl, t0, t1):
    for f, s in ((1, (0.001, 0.001, 1)), (tl.f(t0), (0.001, 0.001, 1)), (tl.f(t0 + 0.25), (1.3, 1.3, 1)),
                 (tl.f(t0 + 0.45), (1, 1, 1)), (tl.f(t1 - 0.3), (1, 1, 1)), (tl.f(t1), (0.001, 0.001, 1))):
        o.scale = s
        o.keyframe_insert("scale", frame=f)

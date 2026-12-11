"""EP006 — « L'œuf éclot : c'est un bébé dragon ! » (+ le bar à sirops)

Mise en scène (secondes) — voix, titres et overlays : voir episode.json.
  0–3.0    ACCROCHE : gros plan sur l'œuf qui tremble de plus en plus (éclats de coquille) ; éclosion à 2.6
  3.0–7.6  c'est un bébé dragon ! (ailes qui battent, les Mofus sautent) ; carte de userr_d69k
  7.6–13.6 il veut rugir comme un grand... ATCHOUM : petite flamme, les Mofus sursautent
  13.6–17.0 il a très soif (tête basse, « ... »)
  17.0–22.6 4 nouveaux abonnés tombent du ciel : n°26 (plan seul), puis n°25, 27, 28 (plan groupé)
  22.6–30.6 4 pièces arrivent sur le terrain au sud du nid ; le village construit le BAR À SIROPS (bld_0010)
  30.6–34.6 « un bar à sirops pour le petit dragon » ; carte d'Ethan.hct
  34.6–38.6 le dragon s'envole du nid jusqu'à sa place à côté du bar (bld_0011, position permanente)
  38.6–46.0 Champi lui apporte un grand verre ; il boit ; « trop bon » -> flamme en forme de cœur
  46.0–54.0 il n'a pas encore de nom : les Mofus autour de lui, il penche la tête
  54.0–62.5 plan large (nid, pont, bar, dragon), tout le monde saute
Éléments TEMPORAIRES (collection EP006_SCENE) : éclats, pièces, verre apporté, cœur de flamme, étincelles.
bld_0009 (coquille), bld_0010 (bar) et bld_0011 (dragon) sont PERMANENTS : seules leur apparition, la
construction du bar et les mouvements du dragon sont animés ici. La pièce « egg » de bld_0008 est masquée
dans le monde depuis l'EP006 : elle n'est rendue visible ici que jusqu'à l'éclosion.
"""
import math
import random

import bpy
from mathutils import Vector

from pvlib.anim import burst, yaw_towards
from pvlib.builder import MeshBuilder, new_object
from pvlib.materials import get_mat

EGG = (-1.8, -0.35)
BAR = (2.2, -3.1)
DRAGON = (4.0, -2.55)              # place permanente du dragon (bld_0011)
YAW = 105.0                        # plans de l'autre rive (les arbres cachent l'œuf à 45°)
T_HATCH = 2.6
T_FLY0, T_FLY1 = 34.8, 37.8
NEST_Z = 0.2


def around(c, r, deg):
    a = math.radians(deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def run(ctx):
    tl, cam, col, ev = ctx.tl, ctx.cam, ctx.col, ctx.events
    rng = random.Random(6)
    END = ctx.duration
    sparkle = get_mat("sparkle")
    cream = get_mat("mush_cream")
    founders = {k: ctx.mofu(k) for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf")}
    ch, fe, ga, br, pl = (founders[k] for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf"))
    abos = [ctx.mofu(f"Abonné n°{k}") for k in range(1, 25)]
    n23, n24 = abos[22], abos[23]
    news = {k: ctx.mofu(f"Abonné n°{k}") for k in (25, 26, 27, 28)}
    homes = {mo["name"]: mo["home"] for mo in ctx.state["mofus"]}
    species = {mo["name"]: mo["species"] for mo in ctx.state["mofus"]}
    everyone = [ch, fe, ga, br, pl] + abos + list(news.values())
    egg_crew = [ch, fe, ga, br, pl, n23, n24]
    bar_crew = [ch, fe, ga, br, pl] + list(news.values())

    egg = ctx.obj("bld_0008__egg")
    shell = ctx.obj("bld_0009")
    bar = ctx.obj("bld_0010")
    dr = ctx.obj("bld_0011")
    wl, wr = ctx.obj("bld_0011__wing_l"), ctx.obj("bld_0011__wing_r")

    # ───────── caméra ─────────
    K = cam.key
    e0 = (EGG[0] + 0.35, EGG[1] - 0.1, 0.8)
    K(0.0, e0, 57, YAW, 4.0)
    K(2.55, e0, 57, YAW, 3.5)                                       # on se rapproche pendant que ça tremble
    K(3.1, (EGG[0] + 0.3, EGG[1] - 0.1, 0.8), 57, YAW, 4.8)
    K(7.4, (EGG[0] + 0.3, EGG[1] - 0.1, 0.8), 57, YAW, 4.6)
    K(10.3, (EGG[0] + 0.1, EGG[1], 0.9), 57, YAW, 3.3)              # « rugir comme un grand » : gros plan
    K(10.7, (EGG[0] + 0.3, EGG[1] - 0.1, 0.8), 57, YAW, 4.9)        # ATCHOUM : recul
    K(13.4, (EGG[0] + 0.3, EGG[1] - 0.1, 0.8), 57, YAW, 4.6)
    K(16.8, (EGG[0] + 0.15, EGG[1], 0.85), 57, YAW, 3.9)
    H26 = homes["Abonné n°26"]
    K(17.0, (H26[0], H26[1], 0.9), 57, 45, 5.0, cut=True)
    K(20.3, (H26[0], H26[1], 0.9), 57, 45, 4.6)
    grp = (11.9, 12.97, 0.5)
    K(20.4, grp, 57, 45, 7.4, cut=True)
    K(22.5, grp, 57, 45, 7.0)
    bsite = (BAR[0] + 0.05, BAR[1] + 0.25, 1.0)
    K(22.6, bsite, 57, YAW, 7.8, cut=True)
    K(26.3, bsite, 57, YAW, 7.4)
    K(30.4, bsite, 57, YAW, 7.0)
    K(34.4, bsite, 57, YAW, 6.7)
    mid = ((EGG[0] + DRAGON[0]) / 2 + 0.2, (EGG[1] + DRAGON[1]) / 2 - 0.3, 0.9)
    K(34.6, mid, 57, YAW, 9.6, cut=True)
    K(38.4, mid, 57, YAW, 9.2)
    dz = (DRAGON[0] + 0.3, DRAGON[1] + 0.1, 0.95)
    K(38.6, dz, 57, YAW, 4.4, cut=True)
    K(41.5, dz, 57, YAW, 3.9)
    K(41.8, (DRAGON[0] + 0.3, DRAGON[1] + 0.1, 1.3), 57, YAW, 5.2)
    K(45.8, (DRAGON[0] + 0.3, DRAGON[1] + 0.1, 1.2), 57, YAW, 5.0)
    qz = (DRAGON[0] - 0.2, DRAGON[1] - 0.1, 0.8)
    K(46.0, qz, 57, YAW, 5.8, cut=True)
    K(53.8, qz, 57, YAW, 5.0)
    K(54.0, (1.7, -1.7, 0.5), 57, YAW, 10.5, cut=True)
    K(END, (1.7, -1.7, 0.5), 57, YAW - 3, 11.5)
    for t, s in [(17.0, "whoosh"), (20.4, "whoosh"), (22.6, "whoosh"), (34.6, "whoosh"), (38.6, "whoosh"),
                 (46.0, "whoosh"), (54.0, "whoosh_big")]:
        ev.append({"t": t, "sfx": s})

    for mo in everyone:
        mo.hold(0.0)
    snd = {"champignon": "pop", "feuille": "pop", "caillou": "pop_low", "flamme": "pop_fire", "goutte": "splash"}

    # ───────── objets permanents : états de départ ─────────
    _vis(egg, tl, [(0.0, True), (T_HATCH, False)])                  # l'œuf (masqué dans le monde) jusqu'à l'éclosion
    _show_from(shell, tl, T_HATCH, pop=False)
    _hide_until(bar, tl, 26.6)
    dyaw = YAW
    nest = Vector((EGG[0], EGG[1], NEST_Z))
    _key(dr, "location", 0.0, nest)
    _key(dr, "rotation_euler", 0.0, (0, 0, math.radians(dyaw)))
    for o in (wl, wr):
        _key(o, "rotation_euler", 0.0, (0, 0, 0))
        o.rotation_euler = (0, 0, 0)

    # ───────── 0–3 : l'œuf éclot ─────────
    ring = {ch: (1.25, -45), ga: (1.55, -100), br: (1.6, -72), pl: (1.6, -18), fe: (1.55, 10),
            n23: (1.6, 38), n24: (1.65, -128)}
    for mo, (r, a) in ring.items():
        mo.place(0.0, around(EGG, r, a), yaw_towards(EGG[0] - around(EGG, r, a)[0], EGG[1] - around(EGG, r, a)[1]))
    _shake(egg, tl, 0.0, T_HATCH, ev)
    for t in (0.9, 1.7, 2.2):
        burst(col, tl, t, (EGG[0], EGG[1], 1.2), cream, n=6, speed=1.0, up=0.6, size=0.07, rng=rng, gravity=2.0,
              life=0.6)
        ev.append({"t": t, "sfx": "creak", "gain": 0.55})
    for k, mo in enumerate(ring):
        mo._sq(1.2 + 0.05 * k, (0.92, 0.92, 1.12))
        mo._sq(1.5 + 0.05 * k, (1, 1, 1))
    # éclosion
    burst(col, tl, T_HATCH, (EGG[0], EGG[1], 1.0), cream, n=22, speed=2.6, up=1.4, size=0.12, rng=rng, gravity=3.0)
    burst(col, tl, T_HATCH + 0.05, (EGG[0], EGG[1], 1.1), sparkle, n=20, speed=2.0, up=1.6, rng=rng, gravity=1.0)
    ev.append({"t": T_HATCH, "sfx": "poof", "gain": 0.9})
    ev.append({"t": T_HATCH + 0.05, "sfx": "pop", "gain": 0.8})
    ev.append({"t": T_HATCH + 0.3, "sfx": "ding", "gain": 0.6})
    for f, s in ((1, 0.001), (tl.f(T_HATCH) - 1, 0.001), (tl.f(T_HATCH + 0.14), 1.25), (tl.f(T_HATCH + 0.28), 0.9),
                 (tl.f(T_HATCH + 0.42), 1.0)):
        dr.scale = (s, s, s)
        dr.keyframe_insert("scale", frame=f)
    _key(dr, "location", T_HATCH, nest)
    _key(dr, "location", T_HATCH + 0.2, nest + Vector((0, 0, 0.35)))
    _key(dr, "location", T_HATCH + 0.4, nest)
    for k, mo in enumerate(ring):
        _jump_back(mo, T_HATCH + 0.05 + 0.03 * k, EGG)

    # ───────── 3–7.6 : c'est un bébé dragon ! ─────────
    _flap(wl, wr, tl, 3.1, 4.6, ev, fast=False)
    _hop(dr, 3.4, nest, 0.3, ev)
    _look(dr, 4.9, dyaw, 28, 1.6)
    for k, mo in enumerate(ring):
        mo.smile_open(3.2 + 0.05 * k, 0.6)
        mo.jump_joy(3.6 + 0.07 * k, n=3, h=0.45, sound="squeak" if k == 0 else None)
    _hop(dr, 6.6, nest, 0.25, ev)
    _flap(wl, wr, tl, 6.6, 7.4, ev, fast=True)

    # ───────── 7.6–13.6 : il veut rugir... ATCHOUM ─────────
    _key(dr, "scale", 7.8, (1, 1, 1))
    _key(dr, "scale", 9.6, (0.94, 0.94, 1.14))                     # il gonfle la poitrine
    _key(dr, "scale", 10.35, (1.06, 1.06, 0.9))
    _key(dr, "scale", 10.5, (1.12, 1.12, 0.86))                    # ATCHOUM
    _key(dr, "scale", 10.7, (0.96, 0.96, 1.06))
    _key(dr, "scale", 10.9, (1, 1, 1))
    _key(dr, "rotation_euler", 9.6, (math.radians(-10), 0, math.radians(dyaw)))
    _key(dr, "rotation_euler", 10.45, (math.radians(14), 0, math.radians(dyaw)))
    _key(dr, "rotation_euler", 10.9, (0, 0, math.radians(dyaw)))
    _flap(wl, wr, tl, 9.0, 10.3, ev, fast=False, sound=False)
    snout = nest + _fwd(dyaw, 0.75) + Vector((0, 0, 0.95))
    puff = _flame_puff(col, dyaw)
    puff.location = snout
    for f, sc_ in ((1, 0.001), (tl.f(10.44) - 1, 0.001), (tl.f(10.5), 0.7), (tl.f(10.62), 1.25), (tl.f(10.85), 1.0),
                   (tl.f(11.05), 0.001)):
        puff.scale = (sc_, sc_, sc_)
        puff.keyframe_insert("scale", frame=f)
    burst(col, tl, 10.5, snout, get_mat("flame_tip"), n=20, speed=1.9, up=0.6, size=0.13, rng=rng, gravity=0.0,
          life=0.6)
    burst(col, tl, 10.52, snout, get_mat("flower_yellow"), n=10, speed=1.0, up=0.4, size=0.08, rng=rng, gravity=0.0,
          life=0.45)
    burst(col, tl, 10.7, snout + Vector((0, 0, 0.2)), get_mat("stone_light"), n=10, speed=0.6, up=0.6, size=0.14,
          rng=rng, gravity=-0.6, life=1.1)
    ev.append({"t": 10.45, "sfx": "pop_fire", "gain": 1.0})
    ev.append({"t": 10.5, "sfx": "whoosh", "gain": 0.6})
    for k, mo in enumerate(ring):
        _jump_back(mo, 10.6 + 0.04 * k, EGG)
    for k, mo in enumerate(ring):
        mo.tilt_head(11.8 + 0.06 * k)

    # ───────── 13.6–17.0 : il a très soif ─────────
    _key(dr, "rotation_euler", 13.7, (0, 0, math.radians(dyaw)))
    _key(dr, "rotation_euler", 14.1, (math.radians(16), math.radians(6), math.radians(dyaw)))
    _key(dr, "scale", 13.7, (1, 1, 1))
    _key(dr, "scale", 14.1, (1.06, 1.06, 0.9))
    _key(dr, "rotation_euler", 16.6, (math.radians(16), math.radians(6), math.radians(dyaw)))
    _key(dr, "scale", 16.6, (1.06, 1.06, 0.9))
    for o, sgn in ((wl, 1), (wr, -1)):                              # ailes tombantes
        _key(o, "rotation_euler", 13.7, (0, 0, 0))
        _key(o, "rotation_euler", 14.1, (0, math.radians(-28 * sgn), 0))
        _key(o, "rotation_euler", 16.8, (0, math.radians(-28 * sgn), 0))
    ev.append({"t": 14.0, "sfx": "sad", "gain": 0.5})
    for k, mo in enumerate(ring):
        mo.face_point(14.4 + 0.05 * k, EGG)

    # ───────── 17–22.6 : 4 nouveaux abonnés tombent du ciel ─────────
    l26 = _fall(news[26], ctx, 17.5, H26[:2], snd[species["Abonné n°26"]], rng)
    news[26].turn_to(l26 + 0.45, 45.0, 0.2)
    news[26].smile_open(l26 + 0.6, 0.6)
    news[26].jump_joy(l26 + 0.9, n=2, h=0.4, sound="chirp")
    for k, mo in enumerate(_near(everyone, H26, 3.2, exclude=list(news.values()))):
        mo.face_point(17.9 + 0.08 * k, H26[:2])
        mo.jump_joy(18.6 + 0.1 * k, n=2, h=0.35, sound="squeak" if k == 0 else None)
    for k, (num, t0) in enumerate(((25, 20.65), (27, 21.05), (28, 21.45))):
        h = homes[f"Abonné n°{num}"]
        lt = _fall(news[num], ctx, t0, h[:2], snd[species[f"Abonné n°{num}"]], rng, h=6.0, dur=0.62)
        news[num].turn_to(lt + 0.35, 45.0, 0.2)
        news[num].jump_joy(lt + 0.5, n=2, h=0.35, sound=None)
    for k, mo in enumerate(_near(everyone, grp, 4.0, exclude=list(news.values()))):
        mo.face_camera(20.5)
        mo.jump_joy(21.2 + 0.08 * k, n=2, h=0.35, sound=None)

    # ───────── 22.6–30.6 : 4 pièces -> le bar à sirops ─────────
    # places vérifiées (terre ferme, hors arbres et hors du bar), ordre de bar_crew
    spots = [(90, 1.6), (-20, 2.4), (-10, 1.6), (-10, 2.3), (0, 1.85), (0, 2.3), (110, 2.3), (10, 2.3), (20, 2.2)]
    crew_pos = {}
    for mo, (a, r) in zip(bar_crew, spots):
        p = around(BAR, r, a)
        crew_pos[mo] = p
        mo.hold(22.55)
        mo.place(22.6, p, yaw_towards(BAR[0] - p[0], BAR[1] - p[1]))
    for mo in (n23, n24):                                           # restés près du nid
        mo.hold(22.55)
    center = (BAR[0], BAR[1], 0.8)
    for k, t in enumerate((22.9, 23.4, 23.9, 24.4)):
        c = _coin(col, f"EP006_coin_{k}")
        p0 = (BAR[0] - 3.4 + 0.5 * k, BAR[1] + 3.2, 5.0)
        arr = _coin_fly(c, tl, t, p0, center, dur=0.85)
        ev.append({"t": round(arr, 3), "sfx": "coin"})
        burst(col, tl, arr, center, sparkle, n=8, speed=1.2, up=0.8, rng=rng, gravity=1.0, life=0.6)
    for k, mo in enumerate(bar_crew):
        mo.jump_joy(24.9 + 0.05 * k, n=1, h=0.4, sound="squeak" if k == 0 else None)
    # construction en 4 étapes (une par pièce)
    steps = [(26.6, 0.28), (27.5, 0.55), (28.4, 0.8), (29.4, 1.08), (29.6, 1.0)]
    for t, z in steps:
        _key(bar, "scale", t, (1, 1, max(z, 0.001)))
        if z < 1.05:
            burst(col, tl, t, (BAR[0], BAR[1], 0.2), get_mat("stone_light"), n=12, speed=2.2, up=0.5, size=0.12,
                  rng=rng, gravity=0.9, life=0.7)
            ev.append({"t": t, "sfx": "build", "gain": 0.8})
    burst(col, tl, 29.6, (BAR[0], BAR[1], 2.4), sparkle, n=26, speed=2.4, up=1.6, rng=rng, gravity=1.0)
    ev.append({"t": 29.6, "sfx": "ding", "gain": 0.7})
    for k, mo in enumerate(bar_crew):
        t = 26.7 + (k % 4) * 0.22
        mo._sq(t, (1.15, 1.15, 0.8))
        mo._sq(t + 0.12, (0.9, 0.9, 1.15))
        mo._sq(t + 0.24, (1, 1, 1))
        mo._sq(t + 0.9, (1.15, 1.15, 0.8))
        mo._sq(t + 1.02, (0.9, 0.9, 1.15))
        mo._sq(t + 1.14, (1, 1, 1))
    for k, mo in enumerate(bar_crew):
        mo.jump_joy(29.9 + 0.05 * k, n=3, h=0.5, sound="squeak" if k == 0 else None)
    _hop(dr, 30.0, nest, 0.35, ev)
    _flap(wl, wr, tl, 30.0, 31.2, ev, fast=True, sound=False)
    _key(dr, "rotation_euler", 30.0, (0, 0, math.radians(dyaw)))
    for k, mo in enumerate(bar_crew):
        mo.face_point(31.6 + 0.04 * k, EGG)

    # ───────── 34.6–38.6 : le dragon s'envole jusqu'au bar ─────────
    fly_spots = [(90, 1.6), (-20, 2.4), (-10, 1.6), (-10, 2.3), (-25, 2.9), (100, 2.1), (110, 2.3), (85, 3.1),
                 (0, 2.3)]                                          # on libère la place d'atterrissage
    for mo, (a, r) in zip(bar_crew, fly_spots):
        p = around(BAR, r, a)
        mo.hold(34.55)
        mo.place(34.6, p)
    fly_yaw = yaw_towards(DRAGON[0] - EGG[0], DRAGON[1] - EGG[1])
    _key(dr, "rotation_euler", 34.7, (0, 0, math.radians(dyaw)))
    _key(dr, "rotation_euler", 35.0, (math.radians(12), 0, math.radians(fly_yaw)))
    _key(dr, "location", T_FLY0, nest)
    dest = Vector((DRAGON[0], DRAGON[1], ctx.ground(*DRAGON)))
    for k in range(1, 9):
        u = k / 8
        p = nest.lerp(dest, u) + Vector((0, 0, 2.3 * math.sin(math.pi * u) + 0.12 * math.sin(6 * math.pi * u)))
        _key(dr, "location", T_FLY0 + (T_FLY1 - T_FLY0) * u, p)
    _flap(wl, wr, tl, T_FLY0 - 0.2, T_FLY1, ev, fast=True)
    ev.append({"t": T_FLY0, "sfx": "whoosh", "gain": 0.7})
    _key(dr, "rotation_euler", T_FLY1 - 0.3, (math.radians(12), 0, math.radians(fly_yaw)))
    _key(dr, "rotation_euler", T_FLY1, (0, 0, math.radians(fly_yaw)))
    _key(dr, "rotation_euler", T_FLY1 + 0.3, (0, 0, math.radians(dyaw)))
    _key(dr, "scale", T_FLY1 - 0.02, (1, 1, 1))
    _key(dr, "scale", T_FLY1 + 0.06, (1.2, 1.2, 0.8))
    _key(dr, "scale", T_FLY1 + 0.22, (1, 1, 1))
    ev.append({"t": T_FLY1, "sfx": "hop", "gain": 1.0})
    burst(col, tl, T_FLY1, (dest.x, dest.y, 0.1), get_mat("sand"), n=12, speed=1.8, up=0.4, rng=rng, gravity=0.8,
          life=0.6)
    for k, mo in enumerate(bar_crew):
        mo.face_point(35.2 + 0.05 * k, ((EGG[0] + DRAGON[0]) / 2, (EGG[1] + DRAGON[1]) / 2))
        mo.face_point(37.4 + 0.05 * k, DRAGON)
        mo.jump_joy(T_FLY1 + 0.3 + 0.05 * k, n=2, h=0.4, sound="squeak" if k == 0 else None)

    # ───────── 38.6–46 : Champi apporte un grand verre ; il boit ; cœur ─────────
    gpos = (dest.x + 0.68 * math.sin(math.radians(dyaw)), dest.y - 0.68 * math.cos(math.radians(dyaw)))
    side = around(DRAGON, 1.25, 75)
    ch.hold(38.55)
    ch.place(38.6, (side[0] - 0.4, side[1] + 0.9), 180)
    ch.hop_to(38.8, side)
    glass = _glass(col)
    gz = ctx.ground(*gpos)
    for f, s in ((1, 0.001), (tl.f(39.4) - 1, 0.001), (tl.f(39.55), 1.2), (tl.f(39.7), 1.0)):
        glass.scale = (s, s, s)
        glass.keyframe_insert("scale", frame=f)
    glass.location = (gpos[0], gpos[1], gz)
    glass.rotation_euler = (0, 0, math.radians(dyaw))
    ch.face_point(39.3, gpos)
    ch._sq(39.35, (1.15, 1.15, 0.85))
    ch._sq(39.5, (1, 1, 1))
    ev.append({"t": 39.45, "sfx": "pop", "gain": 0.6})
    ch.face_camera(40.2)
    _key(dr, "rotation_euler", 39.8, (0, 0, math.radians(dyaw)))
    _key(dr, "rotation_euler", 40.2, (math.radians(22), 0, math.radians(dyaw)))     # il se penche sur la paille
    for k in range(4):
        ev.append({"t": round(40.3 + 0.32 * k, 3), "sfx": "splash", "gain": 0.25})
    _key(dr, "rotation_euler", 41.4, (math.radians(22), 0, math.radians(dyaw)))
    _key(dr, "rotation_euler", 41.7, (math.radians(-8), 0, math.radians(dyaw)))
    _key(dr, "rotation_euler", 42.0, (0, 0, math.radians(dyaw)))
    for t, s in ((41.6, (1, 1, 1)), (41.75, (0.9, 0.9, 1.18)), (41.95, (1.08, 1.08, 0.92)), (42.15, (1, 1, 1))):
        _key(dr, "scale", t, s)
    _hop(dr, 42.2, dest, 0.45, ev)
    _hop(dr, 42.8, dest, 0.45, ev)
    _flap(wl, wr, tl, 41.9, 44.0, ev, fast=True, sound=False)
    heart = _heart(col, dyaw)
    hp0 = dest + Vector((0, 0, 1.7))
    for f, s in ((1, 0.001), (tl.f(42.0) - 1, 0.001), (tl.f(42.25), 1.25), (tl.f(42.45), 1.0), (tl.f(44.6), 1.0),
                 (tl.f(45.0), 0.001)):
        heart.scale = (s, s, s)
        heart.keyframe_insert("scale", frame=f)
    for t, dz_ in ((42.0, 0.0), (45.0, 1.3)):
        heart.location = hp0 + Vector((0, 0, dz_))
        heart.keyframe_insert("location", frame=tl.f(t))
    burst(col, tl, 42.05, hp0, get_mat("flower_pink"), n=16, speed=1.8, up=1.0, rng=rng, gravity=0.8)
    burst(col, tl, 42.1, hp0, sparkle, n=14, speed=1.5, up=1.2, rng=rng, gravity=0.8)
    ev.append({"t": 42.0, "sfx": "pop_fire", "gain": 0.8})
    ev.append({"t": 42.15, "sfx": "ding", "gain": 0.6})
    for k, mo in enumerate(bar_crew):
        if mo is not ch:
            mo.jump_joy(42.4 + 0.05 * k, n=2, h=0.45, sound="squeak" if k == 1 else None)
    ch.jump_joy(42.5, n=2, h=0.5, sound="chirp")

    # ───────── 46–54 : il n'a pas encore de nom ─────────
    q_spots = [(135, 2.0), (255, 1.1), (270, 1.1), (285, 1.4), (300, 1.1), (300, 1.7), (315, 1.4), (330, 1.1),
               (150, 2.0)]                                          # autour du dragon, terre ferme (vérifié)
    glass_t = 46.0
    for f, s in ((tl.f(glass_t) - 1, 1.0), (tl.f(glass_t), 0.001)):   # le verre a été rangé (changement de plan)
        glass.scale = (s, s, s)
        glass.keyframe_insert("scale", frame=f)
    for mo, (a, r) in zip(bar_crew, q_spots):
        p = around(DRAGON, r, a)
        mo.hold(45.95)
        mo.place(46.0, p, yaw_towards(DRAGON[0] - p[0], DRAGON[1] - p[1]))
    for t, ang in ((47.2, 0), (47.5, 14), (49.0, 14), (49.3, 0), (50.6, 0), (50.9, -14), (52.2, -14), (52.5, 0)):
        _key(dr, "rotation_euler", t, (0, math.radians(ang), math.radians(dyaw)))
    for k, mo in enumerate(bar_crew):
        mo.tilt_head(47.4 + 0.06 * k)
        mo.turn_to(49.6 + 0.04 * k, YAW)
        mo.jump_joy(50.6 + 0.05 * k, n=2, h=0.4, sound="squeak" if k == 0 else None)
    _flap(wl, wr, tl, 50.6, 51.6, ev, fast=True, sound=False)

    # ───────── 54–fin : plan large, tout le monde saute ─────────
    for k, mo in enumerate(bar_crew + [n23, n24]):
        mo.turn_to(54.1 + 0.02 * k, YAW)
        mo.jump_joy(55.0 + 0.04 * k, n=2, h=0.5, sound="squeak" if k == 0 else None)
        mo.jump_joy(59.2 + 0.03 * k, n=2, h=0.45, sound=None)
    _hop(dr, 55.2, dest, 0.5, ev)
    _flap(wl, wr, tl, 55.0, 56.4, ev, fast=True, sound=False)
    _hop(dr, 59.3, dest, 0.5, ev)
    _flap(wl, wr, tl, 59.1, 60.6, ev, fast=True, sound=False)
    _key(dr, "location", END, dest)

    for mo in everyone:
        mo.finalize(END)

    ctx.track("dragon_head", lambda: dr.matrix_world.translation + Vector((0, 0, 1.75)))
    for num, mo in news.items():
        ctx.track(f"new_{num}", (lambda m: (lambda: m.root.matrix_world.translation + Vector((0, 0, 1.15))))(mo))


# ───────────────────────── utilitaires ─────────────────────────
def _key(o, path, t, val):
    import bpy as _b
    setattr(o, path, val)
    fps = _b.context.scene.render.fps
    o.keyframe_insert(path, frame=int(round(t * fps)) + 1)


def _vis(o, tl, keys):
    for t, visible in keys:
        o.hide_render = not visible
        o.hide_viewport = not visible
        o.keyframe_insert("hide_render", frame=max(1, tl.f(t)))
        o.keyframe_insert("hide_viewport", frame=max(1, tl.f(t)))


def _hide_until(o, tl, t):
    for f, s in ((1, 0.001), (tl.f(t) - 1, 0.001)):
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=f)


def _show_from(o, tl, t, pop=True):
    _hide_until(o, tl, t)
    o.scale = (1, 1, 1)
    o.keyframe_insert("scale", frame=tl.f(t))


def _fwd(yaw_deg, d):
    a = math.radians(yaw_deg)
    return Vector((d * math.sin(a), -d * math.cos(a), 0))


def _shake(o, tl, t0, t1, ev):
    """L'œuf tremble de plus en plus fort jusqu'à l'éclosion."""
    n = int((t1 - t0) / 0.08)
    for k in range(n + 1):
        u = k / n
        amp = math.radians(3 + 14 * u * u)
        s = 1 if k % 2 else -1
        o.rotation_euler = (s * amp * 0.6, -s * amp, 0)
        o.keyframe_insert("rotation_euler", frame=tl.f(t0 + (t1 - t0) * u))
    for t in (0.05, 0.6, 1.2, 1.8, 2.3):
        ev.append({"t": t, "sfx": "pop_low", "gain": 0.35})


def _flap(wl, wr, tl, t0, t1, ev, fast=True, sound=True):
    per = 0.16 if fast else 0.28
    n = max(2, int((t1 - t0) / per))
    for k in range(n + 1):
        t = t0 + k * (t1 - t0) / n
        a = math.radians(45 if k % 2 else -18)
        wl.rotation_euler = (0, a, 0)
        wr.rotation_euler = (0, -a, 0)
        wl.keyframe_insert("rotation_euler", frame=tl.f(t))
        wr.keyframe_insert("rotation_euler", frame=tl.f(t))
    wl.rotation_euler = (0, 0, 0)
    wr.rotation_euler = (0, 0, 0)
    wl.keyframe_insert("rotation_euler", frame=tl.f(t1 + 0.12))
    wr.keyframe_insert("rotation_euler", frame=tl.f(t1 + 0.12))
    if sound:
        for k in range(0, n, 3):
            ev.append({"t": round(t0 + k * (t1 - t0) / n, 3), "sfx": "whoosh", "gain": 0.18})


def _hop(o, t, base, h, ev):
    base = Vector(base)
    _key(o, "location", t, base)
    _key(o, "location", t + 0.18, base + Vector((0, 0, h)))
    _key(o, "location", t + 0.36, base)
    _key(o, "scale", t + 0.34, (1, 1, 1))
    _key(o, "scale", t + 0.4, (1.15, 1.15, 0.86))
    _key(o, "scale", t + 0.52, (1, 1, 1))
    ev.append({"t": round(t + 0.36, 3), "sfx": "hop", "gain": 0.6})


def _look(o, t, yaw, amp, dur):
    for k, d in enumerate((0, amp, amp, -amp, -amp, 0)):
        _key(o, "rotation_euler", t + dur * k / 5, (0, 0, math.radians(yaw + d)))


def _near(mofus, xy, r, exclude=()):
    return [mo for mo in mofus if mo not in exclude and math.hypot(mo.pos.x - xy[0], mo.pos.y - xy[1]) < r]


def _fall(mo, ctx, t0, xy, sound, rng, h=7.5, dur=0.72):
    """Un nouveau Mofu tombe du ciel sur sa maison (même effet que les EP004-EP005)."""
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


def _jump_back(mo, t, frm):
    d = Vector((mo.pos.x - frm[0], mo.pos.y - frm[1], 0))
    if d.length < 1e-6:
        return
    d.normalize()
    p = mo.pos + d * 0.3
    mo._key_loc(t, mo.pos)
    mo._sq(t, (0.85, 0.85, 1.25))
    mo._key_loc(t + 0.14, (mo.pos + p) / 2 + Vector((0, 0, 0.3)))
    mo._key_loc(t + 0.28, p)
    mo._sq(t + 0.28, (1.15, 1.15, 0.82))
    mo._sq(t + 0.38, (1, 1, 1))
    mo.pos = p


def _coin(col, name):
    if "MESH_EP006_coin" not in bpy.data.meshes:
        mb = MeshBuilder()
        mb.cyl(0.16, 0.16, 0.05, (0, 0, 0), "flower_yellow", segs=12, rot=(math.radians(90), 0, 0))
        mb.cyl(0.09, 0.09, 0.06, (0, 0, 0), "holo_gold", segs=10, rot=(math.radians(90), 0, 0))
        mb.to_mesh("MESH_EP006_coin")
    return new_object(name, bpy.data.meshes["MESH_EP006_coin"], col)


def _coin_fly(o, tl, t, p0, p1, dur=0.9):
    for f, s in ((1, 0.001), (tl.f(t) - 1, 0.001), (tl.f(t), 2.2), (tl.f(t + 0.12), 1.8),
                 (tl.f(t + dur), 1.8), (tl.f(t + dur + 0.12), 0.001)):
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=f)
    for k in range(7):
        u = k / 6
        o.location = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u,
                      p0[2] + (p1[2] - p0[2]) * u + 1.4 * math.sin(math.pi * u))
        o.keyframe_insert("location", frame=tl.f(t + dur * u))
    for tt, a in ((t, 0), (t + dur, 900)):
        o.rotation_euler = (0, 0, math.radians(a))
        o.keyframe_insert("rotation_euler", index=2, frame=tl.f(tt))
    return t + dur


def _glass(col):
    """Grand verre de sirop vert (objet TEMPORAIRE apporté par Champi)."""
    mb = MeshBuilder()
    gm = get_mat("syrup_2", "#6CCB86")
    mb.cyl(0.2, 0.16, 0.5, (0, 0, 0.25), "holo", segs=12)
    mb.cyl(0.18, 0.15, 0.38, (0, 0, 0.21), gm, segs=12)
    mb.box((0.05, 0.05, 0.62), (0, 0.05, 0.62), "flower_pink", rot=(math.radians(-18), 0, 0))
    mb.sphere(0.06, (0.14, -0.1, 0.46), "flower_yellow", subdiv=1)
    return new_object("EP006_glass", mb.to_mesh("MESH_EP006_glass"), col)


def _flame_puff(col, yaw):
    """Petite flamme d'éternuement : cônes orange/jaune pointés vers l'avant (-Y local). Objet TEMPORAIRE."""
    mb = MeshBuilder()
    r90 = math.radians(90)
    mb.cyl(0.26, 0.02, 0.9, (0, -0.45, 0), "flame_tip", segs=10, rot=(r90, 0, 0), smooth=True)
    mb.cyl(0.15, 0.01, 0.6, (0, -0.32, 0.02), "flower_yellow", segs=8, rot=(r90, 0, 0), smooth=True)
    for k, (dx, dz) in enumerate(((0.18, 0.12), (-0.17, 0.1), (0.05, -0.16))):
        mb.cyl(0.1, 0.0, 0.4, (dx, -0.55, dz), "flame_tip", segs=6, rot=(r90, 0, 0), smooth=True)
    o = new_object("EP006_flame", mb.to_mesh("MESH_EP006_flame"), col)
    o.rotation_euler = (0, 0, math.radians(yaw))
    return o


def _heart(col, yaw):
    """Cœur en cubes (la « flamme en forme de cœur »), face caméra. Objet TEMPORAIRE."""
    rows = ["01100110", "11111111", "11111111", "11111111", "01111110", "00111100", "00011000"]
    mb = MeshBuilder()
    s = 0.11
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == "1":
                edge = (j == 0 or i in (0, 7) or row[max(0, i - 1)] == "0" or row[min(7, i + 1)] == "0"
                        or j == len(rows) - 1)
                mb.box((s, s, s), ((i - 3.5) * s, 0, (len(rows) - 1 - j) * s - 0.3),
                       "flower_red" if edge else "flower_pink")
    o = new_object("EP006_heart", mb.to_mesh("MESH_EP006_heart"), col)
    o.rotation_euler = (0, 0, math.radians(yaw))
    return o

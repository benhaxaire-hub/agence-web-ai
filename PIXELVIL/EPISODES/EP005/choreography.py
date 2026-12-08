"""EP005 — « Tout le monde finit le pont... et de l'autre côté, un œuf géant ! »

Mise en scène (secondes) — voix, titres et overlays : voir episode.json.
  0–4.2    ACCROCHE : « Abonné n°23 » tombe du ciel sur sa place (la place « ton Mofu ici ? » de l'EP004)
  4.2–7.6  « Abonné n°24 » tombe du ciel
  7.6–11.0 plan large du village : 24 abonnés = 24 habitants
  11.0–17.6 le pont à moitié fait : 2 pièces arrivent, Champi assis au bout... il manque des planches
  17.6–21.5 tout le monde se rassemble sur la berge : « tout le monde s'y met ! »
  21.5–31.4 construction planche par planche (Galet et Braise posent, les autres encouragent) -> pont fini
  31.4–38.2 Champi traverse enfin la rivière ; carte « merci pour l'idée » (M')
  38.2–46.5 autre rive : Champi trouve un œuf géant dans un nid ; l'œuf bouge
  46.5–54.6 les autres arrivent autour de l'œuf ; il bouge encore -> « devine ce qui va en sortir »
  54.6–63.5 plan large (village, pont, œuf), tout le monde saute
Éléments TEMPORAIRES (collection EP005_SCENE) : pièces, planches/garde-corps/lanternes posés un par un (remplacés
par bld_0007 à la fin, même géométrie), étincelles. bld_0007 et bld_0008 sont PERMANENTS :
seules leur apparition et l'oscillation de l'œuf (pièce « egg ») sont animées dans ce fichier d'épisode.
"""
import math
import random
import sys
from pathlib import Path

from mathutils import Vector

from pvlib.anim import burst
from pvlib.builder import MeshBuilder, new_object
from pvlib.materials import get_mat
from pvlib.models import bridge_deck_z, bridge_stage2_planks, _bridge_plank, _bridge_rail, BRIDGE_L

BRIDGE = (3.05, 1.52)
BRIDGE_ROT = 50.3
U = (math.cos(math.radians(BRIDGE_ROT)), math.sin(math.radians(BRIDGE_ROT)))   # axe du pont (+ = village)
N = (-U[1], U[0])
EGG = (-1.8, -0.35)
YAW24 = -15.0                     # plan du n°24
YAWE = 105.0                      # plans de l'œuf
T_DONE = 28.6                     # pont terminé (échange planches temporaires -> bld_0007)


def bridge_pt(x, off=0.0):
    return (BRIDGE[0] + x * U[0] + off * N[0], BRIDGE[1] + x * U[1] + off * N[1])


def around_egg(r, deg):
    a = math.radians(deg)
    return (EGG[0] + r * math.cos(a), EGG[1] + r * math.sin(a))


def run(ctx):
    tl, cam, col, ev = ctx.tl, ctx.cam, ctx.col, ctx.events
    rng = random.Random(5)
    END = ctx.duration
    sparkle = get_mat("sparkle")
    founders = {k: ctx.mofu(k) for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf")}
    ch, fe, ga, br, pl = (founders[k] for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf"))
    abos = [ctx.mofu(f"Abonné n°{k}") for k in range(1, 23)]
    n23, n24 = ctx.mofu("Abonné n°23"), ctx.mofu("Abonné n°24")
    homes = {mo["name"]: mo["home"] for mo in ctx.state["mofus"]}
    species = {mo["name"]: mo["species"] for mo in ctx.state["mofus"]}
    everyone = [ch, fe, ga, br, pl] + abos + [n23, n24]
    crew = [ch, fe, ga, br, pl, n23, n24]
    H23, H24 = homes["Abonné n°23"], homes["Abonné n°24"]

    # ───────── caméra ─────────
    K = cam.key
    K(0.0, (H23[0], H23[1], 0.9), 57, 45, 5.0)
    K(4.0, (H23[0], H23[1], 0.9), 57, 45, 4.5)
    K(4.2, (H24[0], H24[1], 0.9), 57, YAW24, 5.0, cut=True)          # lacet -15 : un buisson cache le n°24 à 45°
    K(7.4, (H24[0], H24[1], 0.9), 57, YAW24, 4.6)
    K(7.6, (7.6, 7.6, 0.0), 57, 45, 19.0, cut=True)
    K(10.8, (7.6, 7.6, 0.0), 57, 45, 18.0)
    bc = bridge_pt(0.9)
    K(11.0, (bc[0], bc[1], 0.6), 57, 45, 6.4, cut=True)
    K(17.4, (bc[0], bc[1], 0.6), 57, 45, 5.8)
    bk = bridge_pt(3.9)
    K(17.6, (bk[0], bk[1], 0.5), 57, 45, 6.6, cut=True)
    K(21.3, (bk[0], bk[1], 0.5), 57, 45, 6.2)
    b0, b1, b2 = bridge_pt(0.4), bridge_pt(-1.3), bridge_pt(-0.1)
    K(21.5, (b0[0], b0[1], 0.5), 57, 45, 7.4, cut=True)               # suit le front du chantier
    K(27.3, (b1[0], b1[1], 0.5), 57, 45, 7.8)
    K(28.5, (b2[0], b2[1], 0.5), 57, 45, 10.8)                        # recul : le pont entier
    K(31.2, (b2[0], b2[1], 0.5), 57, 45, 11.2)
    s0, s1 = bridge_pt(1.6), bridge_pt(-2.9)
    K(31.4, (s0[0], s0[1], 0.5), 57, 45, 6.6, cut=True)
    K(32.0, (s0[0], s0[1], 0.5), 57, 45, 6.6)
    K(37.0, (s1[0], s1[1], 0.5), 57, 45, 6.4)
    K(38.0, (s1[0], s1[1], 0.5), 57, 45, 6.4)
    m = ((0.81 + EGG[0]) / 2, (-1.17 + EGG[1]) / 2)
    K(38.2, (m[0], m[1], 0.6), 57, YAWE, 6.4, cut=True)              # lacet 105 : les arbres cachent l'œuf à 45°
    K(41.6, (m[0], m[1], 0.6), 57, YAWE, 6.2)
    K(43.2, (EGG[0] + 0.3, EGG[1] - 0.2, 0.75), 57, YAWE, 4.8)
    K(46.3, (EGG[0] + 0.3, EGG[1] - 0.2, 0.75), 57, YAWE, 4.5)
    K(46.5, (EGG[0] + 0.3, EGG[1] - 0.3, 0.6), 57, YAWE, 7.0, cut=True)
    K(54.4, (EGG[0] + 0.3, EGG[1] - 0.3, 0.6), 57, YAWE, 6.2)
    K(54.6, (1.4, 1.4), 57, 45, 15.0, cut=True)                       # l'œuf, le pont et le début du village
    K(END, (1.4, 1.4), 57, 43, 16.5)
    for t, s in [(4.2, "whoosh"), (7.6, "whoosh"), (11.0, "whoosh"), (17.6, "whoosh"), (21.5, "whoosh"),
                 (31.4, "whoosh"), (38.2, "whoosh"), (46.5, "whoosh"), (54.6, "whoosh_big")]:
        ev.append({"t": t, "sfx": s})

    for mo in everyone:
        mo.hold(0.0)
    snd = {"champignon": "pop", "feuille": "pop", "caillou": "pop_low", "flamme": "pop_fire", "goutte": "splash"}

    # ───────── 0–7.6 : les 2 nouveaux tombent du ciel ─────────
    l23 = _fall(n23, ctx, 0.0, H23[:2], snd[species["Abonné n°23"]], rng, h=3.4, dur=0.58)
    l24 = _fall(n24, ctx, 4.45, H24[:2], snd[species["Abonné n°24"]], rng, h=7.5, dur=0.72)
    for t, mo, yw in ((l23, n23, 45.0), (l24, n24, YAW24)):
        mo.turn_to(t + 0.45, yw, 0.2)
        mo.smile_open(t + 0.6, 0.6)
    n23.jump_joy(2.2, n=2, h=0.4, sound="chirp")
    n24.jump_joy(l24 + 0.7, n=2, h=0.4, sound="chirp")
    for k, mo in enumerate(_near(ctx, everyone, H23, 3.2, exclude=(n23, n24))):
        mo.face_point(0.9 + 0.08 * k, H23[:2])
        mo.jump_joy(1.5 + 0.1 * k, n=2, h=0.35, sound="squeak" if k == 0 else None)
    for k, mo in enumerate(_near(ctx, everyone, H24, 3.2, exclude=(n23, n24))):
        mo.face_point(5.0 + 0.08 * k, H24[:2])
        mo.turn_to(6.6 + 0.05 * k, YAW24)
        mo.jump_joy(5.6 + 0.1 * k, n=2, h=0.35, sound=None)

    # ───────── 7.6–11.0 : 24 abonnés = 24 habitants ─────────
    for k, mo in enumerate(everyone):
        if mo is pl:
            continue
        mo.face_camera(7.7 + 0.015 * k)
        mo.jump_joy(8.3 + 0.035 * k, n=2, h=0.48, sound="squeak" if k == 0 else None)
    pl.face_camera(7.7)
    pl.jump_joy(8.4, n=2, h=0.4, sound="chirp")

    # ───────── 11.0–17.6 : le pont à moitié fait, 2 pièces arrivent ─────────
    ch.hold(10.95)
    end_x = 0.5
    pe = bridge_pt(end_x)
    ch._key_loc(11.0, Vector((pe[0], pe[1], bridge_deck_z(end_x) + 0.04)))
    ch.pos = Vector((pe[0], pe[1], bridge_deck_z(end_x) + 0.04))
    ch.yaw = BRIDGE_ROT + 180
    ch._key_yaw(11.0, ch.yaw)
    _sad(ch, 11.1, 13.9)
    ev.append({"t": 11.4, "sfx": "sad", "gain": 0.5})
    target = (*bridge_pt(-0.6), 0.9)
    for k in range(2):
        c = _coin(col, f"EP005_coin_{k}")
        t_arr = _coin_fly(c, tl, 11.6 + 0.55 * k, (bc[0] + 3.0, bc[1] - 2.2 + 0.5 * k, 2.6), target)
        ev.append({"t": round(t_arr, 3), "sfx": "coin"})
        burst(col, tl, t_arr, target, sparkle, n=14, speed=1.8, up=1.0, rng=rng, gravity=1.2, life=0.8)
    ch.face_point(12.6, target[:2])
    ch.jump_joy(13.1, n=1, h=0.35, sound="squeak")
    ch.face_point(14.4, bridge_pt(-2.6))
    ch.tilt_head(14.8)
    ch.look_around(15.6, 1.4)
    ch.face_camera(17.0)

    # ───────── 17.6–21.5 : tout le monde s'y met ─────────
    bank = {ch: bridge_pt(3.15, 0.0), ga: bridge_pt(3.6, 0.75), br: bridge_pt(3.75, -0.45),
            pl: bridge_pt(4.25, 0.25), fe: bridge_pt(4.35, -0.95), n23: bridge_pt(4.75, 0.95),
            n24: bridge_pt(4.95, -0.3)}
    for mo, xy in bank.items():
        mo.hold(17.55)
        mo.place(17.6, xy, 45)
    for k, mo in enumerate(crew):
        mo.face_camera(17.7 + 0.03 * k)
        mo.jump_joy(18.3 + 0.07 * k, n=3, h=0.5, sound="squeak" if k == 0 else None)
    ch.call_out(19.6)
    for k, mo in enumerate(crew):
        mo.face_point(20.6 + 0.04 * k, bridge_pt(-2.6))

    # ───────── 21.5–31.4 : construction planche par planche ─────────
    deck = {ch: (0.55, 0.0), pl: (1.25, 0.3), fe: (1.85, -0.3), n23: (2.4, 0.3), n24: (3.3, -0.4),
            ga: (0.3, 0.35), br: (0.35, -0.35)}
    for mo, (x, off) in deck.items():
        mo.hold(21.45)
        p = bridge_pt(x, off)
        z = bridge_deck_z(x) + 0.04 if x <= BRIDGE_L / 2 else ctx.ground(*p)
        mo._key_loc(21.5, Vector((p[0], p[1], z)))
        mo.pos = Vector((p[0], p[1], z))
        mo.yaw = BRIDGE_ROT + 180
        mo._key_yaw(21.5, mo.yaw)
    planks = bridge_stage2_planks()
    t_pl = [22.0 + 0.45 * i for i in range(len(planks))]
    plank_objs = []
    for i, ((x, mat), t) in enumerate(zip(planks, t_pl)):
        o = _temp_plank(col, i, x, mat)
        plank_objs.append(o)
        _drop(o, tl, t)
        ev.append({"t": round(t + 0.16, 3), "sfx": "pop_low" if i % 2 else "clatter", "gain": 0.55})
        burst(col, tl, t + 0.16, (*bridge_pt(x), bridge_deck_z(x) + 0.1), get_mat("wood_light"), n=6,
              speed=1.4, up=0.8, rng=rng, gravity=2.0, life=0.5)
    # Galet et Braise avancent avec le chantier (une planche sur deux)
    for i in range(1, len(planks), 2):
        for mo, off in ((ga, 0.35), (br, -0.35)):
            x = planks[i - 1][0] + 0.05
            _deck_hop(mo, t_pl[i] + 0.2 + (0.08 if mo is br else 0.0), x, off, ev)
    # les autres encouragent en rythme
    for k, mo in enumerate((ch, pl, fe, n23, n24)):
        mo.face_camera(22.2 + 0.05 * k)
        mo.jump_joy(22.6 + 0.1 * k, n=3, h=0.35, sound=None)
        mo.jump_joy(25.1 + 0.08 * k, n=4, h=0.45, sound="squeak" if k == 0 else None)
    rails = _temp_rails(col)
    _drop(rails, tl, 27.6, h=1.2)
    ev.append({"t": 27.75, "sfx": "build", "gain": 0.6})
    lanterns = _temp_lanterns(col)
    _drop(lanterns, tl, 28.05, h=1.0)
    ev.append({"t": 28.2, "sfx": "ding", "gain": 0.6})
    bridge2 = ctx.obj("bld_0007")
    for f, s in ((1, 0.001), (tl.f(T_DONE) - 1, 0.001), (tl.f(T_DONE), 1.0)):
        bridge2.scale = (s, s, s)
        bridge2.keyframe_insert("scale", frame=f)
    for o in plank_objs + [rails, lanterns]:
        for f, s in ((tl.f(T_DONE) - 1, 1.0), (tl.f(T_DONE), 0.001)):
            o.scale = (s, s, s)
            o.keyframe_insert("scale", frame=f)
    ev.append({"t": T_DONE, "sfx": "build"})
    ev.append({"t": T_DONE, "sfx": "ding", "gain": 0.8})
    for x in (-2.0, -0.6, 0.8, 2.2):
        burst(col, tl, T_DONE + 0.05, (*bridge_pt(x), 1.0), sparkle, n=14, speed=2.6, up=1.4, rng=rng,
              gravity=1.5, life=1.0)
    for k, mo in enumerate(crew):
        mo.face_camera(T_DONE + 0.1 + 0.03 * k)
        mo.jump_joy(T_DONE + 0.3 + 0.06 * k, n=3, h=0.55, sound="squeak" if k == 0 else None)

    # ───────── 31.4–38.2 : Champi traverse enfin ─────────
    cheer = {ga: bridge_pt(3.55, 0.85), br: bridge_pt(3.7, -0.6), pl: bridge_pt(4.2, 0.3),
             fe: bridge_pt(4.3, -1.0), n23: bridge_pt(4.7, 0.95), n24: bridge_pt(4.9, -0.25)}
    for mo, xy in cheer.items():
        mo.hold(31.35)
        mo.place(31.4, xy, BRIDGE_ROT + 180)
    ch.hold(31.35)
    x0 = 2.6
    p = bridge_pt(x0)
    ch._key_loc(31.4, Vector((p[0], p[1], bridge_deck_z(x0) + 0.04)))
    ch.pos = Vector((p[0], p[1], bridge_deck_z(x0) + 0.04))
    ch.yaw = BRIDGE_ROT + 180
    ch._key_yaw(31.4, ch.yaw)
    t = 31.85
    for x in (2.1, 1.6, 1.1, 0.6, 0.1, -0.4, -0.9, -1.4, -1.9, -2.4):
        _deck_hop(ch, t, x, 0.0, ev, creak=True)
        t += 0.42
    far = bridge_pt(-3.3, 0.9)                                     # hors du pin du premier plan
    ch._key_loc(t, ch.pos)
    pf = Vector((far[0], far[1], ctx.ground(*far)))
    ch._key_loc(t + 0.2, (ch.pos + pf) / 2 + Vector((0, 0, 0.45)))
    ch._key_loc(t + 0.4, pf)
    ch._sq(t + 0.4, (1.2, 1.2, 0.8))
    ch._sq(t + 0.55, (1, 1, 1))
    ch.pos = pf
    ev.append({"t": round(t + 0.4, 3), "sfx": "hop", "gain": 0.9})
    ch.face_camera(t + 0.5)
    ch.jump_joy(t + 0.75, n=3, h=0.55, sound="squeak")            # « IL A RÉUSSI ! »
    for k, mo in enumerate(cheer):
        mo.jump_joy(t + 0.8 + 0.06 * k, n=3, h=0.45, sound=None)

    # ───────── 38.2–46.5 : un œuf géant ─────────
    ch.look_around(38.5, 1.5)
    ch.face_point(40.4, EGG)
    ch.tilt_head(40.6)
    ch._sq(41.4, (0.9, 0.9, 1.2))                                  # « ! »
    ch._sq(41.6, (1, 1, 1))
    ev.append({"t": 41.4, "sfx": "ding", "gain": 0.5})
    ch.hop_to(41.9, (0.0, -0.92))
    ch.hop_to(42.5, (-0.62, -0.72))
    ch.face_point(43.1, EGG)
    egg = ctx.obj("bld_0008__egg")
    _wobble(egg, tl, 43.6, 1.0, 7.0, ev)
    _jump_back(ch, 43.75, EGG)
    ch.turn_to(44.8, YAWE)

    # ───────── 46.5–54.6 : tout le monde autour de l'œuf ─────────
    ring = {ch: (1.25, -45), ga: (1.55, -100), br: (1.6, -72), pl: (1.6, -18), fe: (1.55, 10),
            n23: (1.6, 38), n24: (1.65, -128)}
    for mo, (r, a) in ring.items():
        mo.hold(46.45)
        mo.place(46.5, around_egg(r, a), 0)
        mo.face_point(46.55, EGG)
    _wobble(egg, tl, 47.0, 1.3, 11.0, ev)
    for k, mo in enumerate(ring):
        _jump_back(mo, 47.25 + 0.04 * k, EGG)
    burst(col, tl, 48.3, (EGG[0], EGG[1], 1.2), sparkle, n=18, speed=1.6, up=1.2, rng=rng, gravity=0.8)
    ev.append({"t": 48.3, "sfx": "ding", "gain": 0.45})
    for k, mo in enumerate(ring):
        mo.turn_to(50.3 + 0.05 * k, YAWE)
        mo.tilt_head(50.9 + 0.07 * k)
    _wobble(egg, tl, 52.4, 0.9, 6.0, ev)
    for k, mo in enumerate(ring):
        mo.face_point(52.5 + 0.03 * k, EGG)
        mo.turn_to(53.6 + 0.04 * k, YAWE)

    # ───────── 54.6–63.5 : plan large, tout le monde saute ─────────
    for k, mo in enumerate(everyone):
        if mo is pl:
            continue
        mo.face_camera(54.7 + 0.02 * k)
        mo.jump_joy(55.6 + 0.035 * k, n=2, h=0.5, sound="squeak" if k == 0 else None)
        mo.jump_joy(59.9 + 0.03 * k, n=2, h=0.45, sound=None)
    pl.jump_joy(55.8, n=3, h=0.4, sound="chirp")
    pl.jump_joy(60.1, n=2, h=0.35, sound=None)
    _wobble(egg, tl, 58.0, 0.9, 8.0, ev)
    _wobble(egg, tl, 61.6, 0.9, 9.0, ev)

    for mo in everyone:
        mo.finalize(END)

    head = Vector((0, 0, 1.0))
    ctx.track("champi_head", lambda: ch.root.matrix_world.translation + head)
    ctx.track("new_23", lambda: n23.root.matrix_world.translation + Vector((0, 0, 1.15)))
    ctx.track("new_24", lambda: n24.root.matrix_world.translation + Vector((0, 0, 1.15)))


# ───────────────────────── utilitaires ─────────────────────────
def _near(ctx, mofus, xy, r, exclude=()):
    return [mo for mo in mofus if mo not in exclude and math.hypot(mo.pos.x - xy[0], mo.pos.y - xy[1]) < r]


def _fall(mo, ctx, t0, xy, sound, rng, h=7.5, dur=0.72):
    """Un nouveau Mofu tombe du ciel sur sa maison (même effet que l'EP004)."""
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


def _deck_hop(mo, t, x, off, ev, creak=False):
    """Petit saut sur le tablier jusqu'à la position x (repère du pont)."""
    px, py = bridge_pt(x, off)
    p = Vector((px, py, bridge_deck_z(x) + 0.04))
    mo._key_loc(t, mo.pos)
    mo._sq(t, (1.12, 1.12, 0.84))
    mo._key_loc(t + 0.15, (mo.pos + p) / 2 + Vector((0, 0, 0.28)))
    mo._key_loc(t + 0.3, p)
    mo._sq(t + 0.3, (1.12, 1.12, 0.84))
    mo._sq(t + 0.38, (1, 1, 1))
    mo.pos = p
    if creak:
        ev.append({"t": round(t + 0.3, 3), "sfx": "creak", "gain": 0.22})


def _jump_back(mo, t, frm):
    """Sursaut : petit bond en arrière (loin de 'frm')."""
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


def _wobble(o, tl, t, dur, amp, ev):
    """L'œuf oscille sur sa base (pièce 'egg' de bld_0008) puis revient droit."""
    n = max(3, int(dur / 0.11))
    o.rotation_euler = (0, 0, 0)
    o.keyframe_insert("rotation_euler", frame=tl.f(t))
    for k in range(1, n + 1):
        a = math.radians(amp * (1 - k / (n + 1)) * (1 if k % 2 else -1))
        o.rotation_euler = (a * 0.6, a, 0)
        o.keyframe_insert("rotation_euler", frame=tl.f(t + k * dur / (n + 1)))
    o.rotation_euler = (0, 0, 0)
    o.keyframe_insert("rotation_euler", frame=tl.f(t + dur))
    ev.append({"t": round(t, 3), "sfx": "creak", "gain": 0.6})
    ev.append({"t": round(t + 0.25, 3), "sfx": "pop_low", "gain": 0.45})


def _sad(mo, t0, t1):
    mo._sq(t0, (1, 1, 1))
    mo._sq(t0 + 0.25, (1.12, 1.12, 0.82))
    mo._sq(t1 - 0.2, (1.1, 1.1, 0.84))
    mo._sq(t1, (1, 1, 1))


def _bridge_obj(col, name, mb):
    me = mb.to_mesh(f"MESH_{name}")
    return new_object(name, me, col, loc=(BRIDGE[0], BRIDGE[1], 0.0), rot_z=BRIDGE_ROT)


def _temp_plank(col, i, x, mat):
    mb = MeshBuilder()
    _bridge_plank(mb, x, mat=mat)
    return _bridge_obj(col, f"EP005_plank_{i}", mb)


def _temp_rails(col):
    mb = MeshBuilder()
    for side in (-1, 1):
        _bridge_rail(mb, -BRIDGE_L / 2 + 0.15, 0.25, side)
    return _bridge_obj(col, "EP005_rails", mb)


def _temp_lanterns(col):
    """Mêmes lanternes que bridge_stage2 (géométrie identique : échange invisible à T_DONE)."""
    mb = MeshBuilder()
    for side in (-1, 1):
        lx, ly = -BRIDGE_L / 2 - 0.25, side * 0.85
        mb.box((0.14, 0.14, 1.25), (lx, ly, 0.62), "wood_dark")
        mb.box((0.34, 0.34, 0.06), (lx, ly, 1.27), "roof_red_dark")
        mb.box((0.24, 0.24, 0.26), (lx, ly, 1.12), "window_glow")
        mb.box((0.3, 0.3, 0.05), (lx, ly, 0.98), "wood_dark")
    return _bridge_obj(col, "EP005_lanterns", mb)


def _drop(o, tl, t, h=0.9):
    """Caché jusqu'à t, puis tombe en place depuis h au-dessus (petit rebond)."""
    for f, s in ((1, 0.001), (tl.f(t) - 1, 0.001), (tl.f(t), 1.0)):
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=f)
    for tt, z in ((t, h), (t + 0.16, 0.0), (t + 0.24, 0.05), (t + 0.32, 0.0)):
        o.location.z = z
        o.keyframe_insert("location", index=2, frame=tl.f(tt))


def _coin(col, name):
    import bpy
    if "MESH_EP005_coin" not in bpy.data.meshes:
        mb = MeshBuilder()
        mb.cyl(0.16, 0.16, 0.05, (0, 0, 0), "flower_yellow", segs=12, rot=(math.radians(90), 0, 0))
        mb.cyl(0.09, 0.09, 0.06, (0, 0, 0), "holo_gold", segs=10, rot=(math.radians(90), 0, 0))
        mb.to_mesh("MESH_EP005_coin")
    return new_object(name, bpy.data.meshes["MESH_EP005_coin"], col)


def _coin_fly(o, tl, t, p0, p1, dur=0.9):
    """Une pièce traverse l'écran en arc jusqu'au chantier, puis disparaît. Retourne l'instant d'arrivée."""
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

"""EP002 — « Vous avez demandé un parc aquatique... mais la caisse est presque vide ! »

Mise en scène (secondes) — voix, titres et overlays : voir episode.json.
  0–3.6    vue large -> plongée vers l'étang source (encore vide)
  3.6–11.6 au village : le commentaire gagnant (carte), les Mofus s'emballent
  11.6–22  à la source : le parc (bld_0002) sort de terre, Plouf saute dans le bassin
  22.3–36.6 au village : les 6 Mofus « Abonné n°1..6 » apparaissent, étiquettes, « ? »
  36.8–51  au chantier : tirelire presque vide, une seule pièce, toboggan troué -> tristesse
  51–64    au village : « 1 Mofu = 1 pièce », la jauge remonte un peu, « ton Mofu ici ? »
  64–77    plan large : le parc + le village, tout le monde saute
Éléments TEMPORAIRES (collection EP002_SCENE) : tirelire, pièces, étincelles, repère « ton Mofu ».
Le parc est un élément PERMANENT : seule son apparition (échelle) est animée dans ce fichier d'épisode.
"""
import math
import random
import sys
from pathlib import Path

from pvlib.anim import burst
from pvlib.builder import MeshBuilder, new_object
from pvlib.materials import get_mat

PARK = (-11.0, 12.5)
TOWER = (-12.25, 13.75)
SLIDE_GAP = (-10.7, 13.6)


def run(ctx):
    tl, cam, col, ev = ctx.tl, ctx.cam, ctx.col, ctx.events
    rng = random.Random(2)
    END = ctx.duration
    sparkle = get_mat("sparkle")
    founders = {k: ctx.mofu(k) for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf")}
    ch, fe, ga, br, pl = (founders[k] for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf"))
    abos = [ctx.mofu(f"Abonné n°{k}") for k in range(1, 7)]
    homes = {mo["name"]: mo["home"] for mo in ctx.state["mofus"]}
    species = {mo["name"]: mo["species"] for mo in ctx.state["mofus"]}

    # ───────── caméra ─────────
    K = cam.key
    K(0.0, (-2.0, 9.0), 50, 45, 36)
    K(3.4, (-9.9, 11.9), 57, 45, 12)
    K(3.55, (-9.9, 11.9), 57, 45, 11.8)
    K(3.95, (7.3, 7.6), 57, 45, 12.0, cut=True)          # Mofus entre la carte et les sous-titres
    K(11.55, (7.4, 7.5), 57, 45, 11.6)
    K(11.95, (-10.4, 12.2), 57, 45, 10.5, cut=True)
    K(17.0, (-10.5, 12.3), 57, 45, 9.2)
    K(22.25, (-10.4, 12.2), 57, 45, 8.8)
    K(22.65, (6.4, 5.6), 57, 45, 13.0, cut=True)
    K(30.0, (6.6, 5.6), 57, 45, 12.2)
    K(36.75, (6.6, 5.6), 57, 45, 12.0)
    K(37.15, (-9.65, 12.95), 57, 45, 8.4, cut=True)
    K(45.6, (-9.75, 13.0), 57, 45, 7.8)
    K(46.8, (-10.6, 13.2), 57, 45, 6.6)
    K(50.95, (-10.6, 13.2), 57, 45, 6.4)
    K(51.35, (6.6, 5.8), 57, 45, 13.5, cut=True)
    K(57.2, (6.5, 5.8), 57, 45, 13.0)
    K(63.6, (6.0, 6.4), 57, 45, 17.0)
    K(64.0, (5.5, 6.6), 57, 45, 17.5)
    K(67.5, (-1.5, 9.2), 57, 45, 30.0)
    K(END, (-1.5, 9.2), 57, 41, 31.5)
    for t, s in [(0.0, "whoosh_big"), (3.6, "whoosh"), (11.6, "whoosh"), (22.3, "whoosh"),
                 (36.8, "whoosh"), (51.0, "whoosh"), (64.0, "whoosh_big")]:
        ev.append({"t": t, "sfx": s})

    # les 6 nouveaux Mofus sont invisibles jusqu'à leur arrivée
    t_app = [26.0 + 0.4 * k for k in range(6)]
    for mo, t in zip(abos, t_app):
        mo.hidden_until(t)

    # ───────── 3.6–11.6 : le commentaire gagnant ─────────
    for mo in (ch, fe, ga, br, pl):
        mo.hold(0.0)
    ch.face_camera(4.3)
    ch.smile_open(4.6, 0.8)
    fe.tilt_head(5.0)
    ga.look_around(4.8, 1.6)
    pl.face_camera(5.2)
    for k, mo in enumerate((ch, fe, ga, br)):
        mo.jump_joy(8.2 + 0.1 * k, n=2, h=0.45, sound="squeak" if k == 0 else None)
    pl.jump_joy(8.0, n=3, h=0.7, sound="chirp")
    # Plouf file vers la source (téléporté pendant le panoramique)
    pl.hold(11.5)
    pl.place(11.6, (-7.7, 11.7), 45)
    pl.face_point(12.5, PARK)

    # ───────── 11.6–22 : le parc sort de terre ─────────
    park = ctx.obj("bld_0002")
    _grow(park, tl, 13.5)
    ev.append({"t": 13.5, "sfx": "build"})
    burst(col, tl, 13.7, (*PARK, 1.2), sparkle, n=26, speed=3.0, up=1.6, rng=rng, gravity=1.5, life=1.1)
    burst(col, tl, 13.5, (*PARK, 0.3), get_mat("stone_light"), n=16, speed=2.2, up=0.6, gravity=0.8, rng=rng)
    pl.jump_joy(14.6, n=2, h=0.4, sound="squeak")
    t = pl.hop_to(16.0, (-8.6, 12.4), hop_dur=0.3)
    pl.face_point(t + 0.1, PARK)
    t = pl.hop_to(17.4, (-10.0, 12.3), hop_dur=0.42, hop_h=0.75, step=0.75, sound=False)
    ev.append({"t": round(t - 0.05, 3), "sfx": "splash"})
    pl.pos.z = 0.04                                  # remonte et flotte à la surface du bassin
    pl.hold(t + 0.35)
    burst(col, tl, t - 0.05, (-10.0, 12.3, 0.25), get_mat("drop_shine"), n=20, speed=1.8, up=1.8, rng=rng)
    pl.face_camera(t + 0.2)
    pl.smile_open(t + 0.5, 1.0)
    pl.jump_joy(19.0, n=2, h=0.3, sound="chirp")

    # ───────── 22.3–36.6 : les 6 abonnés ─────────
    snd = {"champignon": "pop", "feuille": "pop", "caillou": "pop_low", "flamme": "pop_fire", "goutte": "splash"}
    for k, (mo, ta) in enumerate(zip(abos, t_app)):
        mo.appear(ta, snd[species[f"Abonné n°{k + 1}"]])
        hx, hy, _ = homes[f"Abonné n°{k + 1}"]
        burst(col, tl, ta, (hx, hy, ctx.ground(hx, hy) + 0.3), sparkle, n=12, speed=1.8, up=1.0, rng=rng, gravity=1.0)
        ev.append({"t": round(ta + 0.2, 3), "sfx": "ding", "gain": 0.45})
        mo.face_camera(ta + 0.5)
        mo.smile_open(ta + 0.7, 0.6)
    for k, mo in enumerate((ch, fe, ga, br)):
        mo.face_point(26.0 + 0.2 * k, (7.2, 4.6))
        mo.jump_joy(28.8 + 0.12 * k, n=2, h=0.45, sound="squeak" if k == 0 else None)
    for k, mo in enumerate(abos):
        mo.tilt_head(31.4 + 0.25 * k, ang=14 if k % 2 else -14)
    for k, mo in enumerate(abos):
        mo.jump_joy(34.2 + 0.1 * k, n=2, h=0.4, sound="chirp" if k == 0 else None)
    for k, mo in enumerate((ch, fe, ga, br)):
        mo.face_camera(33.0 + 0.1 * k)

    # ───────── 36.8–51 : la caisse presque vide ─────────
    ch.hold(36.7)
    ch.place(36.8, (-8.2, 12.25))
    ch.face_point(37.2, TOWER)
    ch.tilt_head(37.5)
    pl.face_point(37.6, TOWER)
    piggy = _piggy(col)
    piggy.location = (-8.65, 13.0, 0.0)                  # devant les roseaux, pas derrière le buisson
    piggy.rotation_euler = (0, 0, math.radians(200))
    _pop(piggy, tl, 40.4)
    for f, sc in ((tl.f(51.0) - 1, 1.0), (tl.f(51.0), 0.001)):   # rangée pendant le panoramique (plan large final)
        piggy.scale = (sc, sc, sc)
        piggy.keyframe_insert("scale", frame=f)
    ev.append({"t": 40.4, "sfx": "pop"})
    ch.face_point(40.8, (-8.65, 13.0))
    t = ch.hop_to(41.4, (-8.4, 12.55), hop_dur=0.28)
    ch.face_point(t + 0.05, (-8.65, 13.0))
    _shake(piggy, tl, 42.2, 1.0)
    ev += [{"t": 42.25, "sfx": "clatter", "gain": 0.6}, {"t": 42.75, "sfx": "clatter", "gain": 0.5}]
    coin = _coin(col, "EP002_coin_piggy")
    _coin_drop(coin, tl, 43.0, (-8.65, 13.0, 0.55), (-8.95, 12.55, 0.06))
    ev.append({"t": 43.05, "sfx": "coin"})
    ch.face_camera(43.8)
    _sad(ch, 44.1, 45.6)
    # le toboggan troué
    ch.face_point(46.0, SLIDE_GAP)
    pl.face_point(46.2, SLIDE_GAP)
    ev.append({"t": 48.3, "sfx": "sad"})
    _sad(ch, 48.3, 50.6)
    _sad(pl, 48.4, 50.6)

    # ───────── 51–64 : 1 Mofu = 1 pièce ─────────
    ch.hold(50.9)
    ch.place(51.0, homes["Champi"][:2], 45)
    ch.call_out(51.4, n=1)
    t_coin = [52.0, 52.9, 53.8, 54.7, 55.6, 56.5]
    for k, (mo, tc) in enumerate(zip(abos, t_coin)):
        mo.jump_joy(tc - 0.15, n=1, h=0.45, sound=None)
        hx, hy, _ = homes[f"Abonné n°{k + 1}"]
        c = _coin(col, f"EP002_coin_{k + 1}")
        _coin_rise(c, tl, tc, (hx, hy, ctx.ground(hx, hy) + 0.9))
        ev.append({"t": tc, "sfx": "coin"})
        burst(col, tl, tc + 0.1, (hx, hy, ctx.ground(hx, hy) + 1.2), get_mat("holo_gold"), n=8, speed=1.2,
              up=0.8, gravity=1.0, rng=rng, size=0.08, life=0.6)
    for k, mo in enumerate((ch, fe, ga, br)):
        mo.face_point(52.2 + 0.1 * k, (7.2, 4.6))
        mo.face_camera(56.9 + 0.1 * k)
    # « ton Mofu ici ? »
    spot = _free_spot(ctx)
    mk = _spot_marker(col, spot)
    _pop(mk, tl, 58.9)
    ev.append({"t": 58.9, "sfx": "ding", "gain": 0.8})
    burst(col, tl, 59.0, (*spot, 0.6), sparkle, n=14, speed=1.5, up=1.2, rng=rng, gravity=1.0)
    for k, mo in enumerate((ch, fe, ga, br) + tuple(abos)):
        mo.face_point(59.2 + 0.05 * k, spot)
        mo.jump_joy(61.0 + 0.07 * k, n=2, h=0.45, sound="squeak" if k == 0 else None)

    # ───────── 64–77 : le village + le parc ─────────
    for k, mo in enumerate((ch, fe, ga, br) + tuple(abos)):
        mo.face_camera(64.3 + 0.04 * k)
        mo.jump_joy(69.0 + 0.06 * k, n=2, h=0.5, sound="squeak" if k == 0 else None)
        mo.jump_joy(72.6 + 0.05 * k, n=1, h=0.4, sound=None)
    pl.face_camera(64.4)
    pl.jump_joy(69.2, n=3, h=0.45, sound="chirp")

    for mo in list(founders.values()) + abos:
        mo.finalize(END)

    # pistes 2D pour le montage (bulles, étiquettes)
    ctx.track("champi_head", lambda: ch.root.matrix_world.translation + _v(0, 0, 1.0))
    ctx.track("plouf_head", lambda: pl.root.matrix_world.translation + _v(0, 0, 1.0))
    ctx.track("ab1_head", lambda: abos[0].root.matrix_world.translation + _v(0, 0, 1.0))
    for k, mo in enumerate(abos):
        ctx.track(f"ab{k + 1}", lambda mo=mo: mo.root.matrix_world.translation + _v(0, 0, 0.8))
    ctx.track("free_spot", lambda: _v(spot[0], spot[1], 1.0))


def _v(x, y, z):
    from mathutils import Vector
    return Vector((x, y, z))


def _free_spot(ctx):
    """Prochaine place libre réelle (même règle que add_character.py) : la place du prochain abonné."""
    here = str(Path(__file__).resolve().parents[2] / "SCRIPTS")
    if here not in sys.path:
        sys.path.insert(0, here)
    from add_character import free_spot
    return free_spot(ctx.state, ctx.grid)


def _grow(obj, tl, t):
    """Caché jusqu'à t, puis pousse du sol (échelle Z) avec rebond — même effet que l'EP001."""
    for f, s in ((1, (0.001,) * 3), (tl.f(t) - 1, (0.001,) * 3), (tl.f(t), (1, 1, 0.001)),
                 (tl.f(t + 0.55), (1, 1, 1.1)), (tl.f(t + 0.78), (1, 1, 0.96)), (tl.f(t + 1.0), (1, 1, 1))):
        obj.scale = s
        obj.keyframe_insert("scale", frame=f)


def _pop(obj, tl, t):
    for f, s in ((1, 0.001), (tl.f(t), 0.001), (tl.f(t + 0.15), 1.2), (tl.f(t + 0.28), 0.92), (tl.f(t + 0.4), 1.0)):
        obj.scale = (s, s, s)
        obj.keyframe_insert("scale", frame=f)


def _shake(obj, tl, t, dur):
    rz = obj.rotation_euler.z
    n = int(dur / 0.08)
    for k in range(n + 1):
        obj.rotation_euler = (math.radians(12 * (1 if k % 2 else -1)) if 0 < k < n else 0, 0, rz)
        obj.keyframe_insert("rotation_euler", index=0, frame=tl.f(t + k * 0.08))
        obj.location.z = 0.12 if 0 < k < n and k % 2 else 0.0
        obj.keyframe_insert("location", index=2, frame=tl.f(t + k * 0.08))


def _sad(mo, t0, t1):
    """Tristesse : le Mofu s'affaisse (corps tassé), petite bouche fermée."""
    mo._sq(t0, (1, 1, 1))
    mo._sq(t0 + 0.25, (1.12, 1.12, 0.82))
    mo._sq(t1 - 0.2, (1.1, 1.1, 0.84))
    mo._sq(t1, (1, 1, 1))


def _piggy(col):
    """Tirelire du village (accessoire TEMPORAIRE d'épisode)."""
    mb = MeshBuilder()
    mb.box((0.62, 0.42, 0.4), (0, 0, 0.38), "flower_pink")
    mb.box((0.14, 0.24, 0.18), (0.36, 0, 0.36), "mofu_cheek")
    for dy in (-0.05, 0.05):
        mb.box((0.03, 0.04, 0.05), (0.43, dy, 0.36), "mofu_mouth")
    for dy in (-0.12, 0.12):
        mb.box((0.04, 0.07, 0.07), (0.29, dy, 0.48), "mofu_eye")
        mb.box((0.1, 0.1, 0.1), (0.18, dy * 1.3, 0.62), "flower_pink", rot=(0, math.radians(20), 0))
    for dx in (-0.2, 0.2):
        for dy in (-0.13, 0.13):
            mb.box((0.11, 0.11, 0.18), (dx, dy, 0.09), "mofu_cheek")
    mb.box((0.2, 0.04, 0.02), (0.0, 0, 0.585), "window_dark")
    mb.box((0.05, 0.05, 0.12), (-0.33, 0, 0.45), "mofu_cheek", rot=(0, math.radians(-30), 0))
    me = mb.to_mesh("MESH_EP002_piggy")
    return new_object("EP002_piggy", me, col)


def _coin(col, name):
    if "MESH_EP002_coin" not in __import__("bpy").data.meshes:
        mb = MeshBuilder()
        mb.cyl(0.16, 0.16, 0.05, (0, 0, 0), "flower_yellow", segs=12, rot=(math.radians(90), 0, 0))
        mb.cyl(0.09, 0.09, 0.06, (0, 0, 0), "holo_gold", segs=10, rot=(math.radians(90), 0, 0))
        mb.to_mesh("MESH_EP002_coin")
    me = __import__("bpy").data.meshes["MESH_EP002_coin"]
    o = new_object(name, me, col)
    return o


def _coin_drop(o, tl, t, p0, p1):
    o.location = p0
    for f, s in ((1, 0.001), (tl.f(t) - 1, 0.001), (tl.f(t), 1.0)):
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=f)
    keys = [(t, p0), (t + 0.25, (p0[0] + 0.12, p0[1] - 0.2, p0[2] + 0.45)), (t + 0.55, p1),
            (t + 0.7, (p1[0] + 0.02, p1[1] - 0.03, p1[2] + 0.08)), (t + 0.82, p1)]
    for tt, p in keys:
        o.location = p
        o.keyframe_insert("location", frame=tl.f(tt))
    for tt, a in ((t, 0), (t + 0.55, 540), (t + 0.82, 630)):
        o.rotation_euler = (0, 0, math.radians(a))
        o.keyframe_insert("rotation_euler", index=2, frame=tl.f(tt))
    o.rotation_euler = (math.radians(90), 0, math.radians(630))
    o.keyframe_insert("rotation_euler", index=0, frame=tl.f(t + 0.82))
    o.rotation_euler.x = 0
    o.keyframe_insert("rotation_euler", index=0, frame=tl.f(t + 0.55))


def _coin_rise(o, tl, t, p):
    """Une pièce jaillit au-dessus d'un nouveau Mofu, tourne, monte et disparaît (vers la caisse)."""
    for f, s in ((1, 0.001), (tl.f(t) - 1, 0.001), (tl.f(t), 0.2), (tl.f(t + 0.15), 1.25), (tl.f(t + 0.3), 1.0),
                 (tl.f(t + 0.9), 1.0), (tl.f(t + 1.1), 0.001)):
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=f)
    for tt, dz in ((t, 0.0), (t + 0.3, 0.35), (t + 1.1, 0.9)):
        o.location = (p[0], p[1], p[2] + dz)
        o.keyframe_insert("location", frame=tl.f(tt))
    for tt, a in ((t, 0), (t + 1.1, 720)):
        o.rotation_euler = (0, 0, math.radians(a))
        o.keyframe_insert("rotation_euler", index=2, frame=tl.f(tt))


def _spot_marker(col, spot):
    """Cadre lumineux « place libre pour ton Mofu » (TEMPORAIRE)."""
    mat = get_mat("marker")
    mb = MeshBuilder()
    w = 0.9
    for s in (-1, 1):
        mb.box((w, 0.1, 0.06), (0, s * w / 2, 0.04), mat)
        mb.box((0.1, w, 0.06), (s * w / 2, 0, 0.04), mat)
    me = mb.to_mesh("MESH_EP002_spot")
    return new_object("EP002_spot_marker", me, col, loc=(spot[0], spot[1], 0.02))

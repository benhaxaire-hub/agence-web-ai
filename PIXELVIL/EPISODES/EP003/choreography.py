"""EP003 — « La caisse déborde : le toboggan géant... et le champ d'Assya ! »

Mise en scène (secondes) — voix, titres et overlays : voir episode.json.
  0–3.5    ACCROCHE : gros plan sur la tirelire qui tremble et crache des pièces (« LA CAISSE DÉBORDE ! »)
  3.5–8.3  au village : les 13 nouveaux Mofus « Abonné n°7..19 » apparaissent (+1 pièce chacun)
  8.3–13.4 retour à la tirelire : jauge qui se remplit -> PLEINE ; Champi « ! »
  13.4–21.5 au parc : l'étape 2 (bld_0003) sort de terre -> tour haute + toboggan géant ; carte « Un géant toboggan »
  21.5–31.9 Plouf au sommet : 3, 2, 1... glissade sur le toboggan géant, plouf dans le bassin
  31.9–43.9 au terrain B : carte du commentaire de @assya.sr, le champ (bld_0004) pousse
  43.9–51.8 gros plan : la parcelle pas encore semée (sac de graines) ; jauge « il manque quelques pièces »
  51.8–56.6 au village : « ton Mofu ici ? » (vraie place libre suivante)
  56.6–64  plan large : le parc + le village + le champ, tout le monde saute
Éléments TEMPORAIRES (collection EP003_SCENE) : tirelire, pièces, étincelles, repère « ton Mofu ».
bld_0003 et bld_0004 sont PERMANENTS : seule leur apparition (échelle) est animée dans ce fichier d'épisode.
"""
import math
import random
import sys
from pathlib import Path

from mathutils import Vector

from pvlib.anim import burst, yaw_towards
from pvlib.builder import MeshBuilder, new_object
from pvlib.materials import get_mat
from pvlib.models import giant_slide_path

PARK = (-11.0, 12.5)
TOWER = (-12.25, 13.75)
FIELD = (14.0, 6.5)
SACK = (17.03, 7.75)
PIGGY = (7.0, 4.2)


def run(ctx):
    tl, cam, col, ev = ctx.tl, ctx.cam, ctx.col, ctx.events
    rng = random.Random(3)
    END = ctx.duration
    sparkle = get_mat("sparkle")
    founders = {k: ctx.mofu(k) for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf")}
    ch, fe, ga, br, pl = (founders[k] for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf"))
    old_abos = [ctx.mofu(f"Abonné n°{k}") for k in range(1, 7)]
    new_abos = [ctx.mofu(f"Abonné n°{k}") for k in range(7, 20)]
    homes = {mo["name"]: mo["home"] for mo in ctx.state["mofus"]}
    species = {mo["name"]: mo["species"] for mo in ctx.state["mofus"]}
    everyone = [ch, fe, ga, br] + old_abos + new_abos

    # ───────── caméra ─────────
    K = cam.key
    K(0.0, (PIGGY[0], PIGGY[1], 0.45), 57, 45, 4.6)
    K(3.3, (PIGGY[0], PIGGY[1], 0.45), 57, 45, 5.4)
    K(3.6, (6.0, 4.4), 57, 45, 13.8, cut=True)
    K(8.1, (6.1, 4.5), 57, 45, 13.2)
    K(8.4, (PIGGY[0] + 0.2, PIGGY[1] - 0.2, 0.3), 57, 45, 7.6, cut=True)
    K(13.0, (PIGGY[0] + 0.2, PIGGY[1] - 0.2, 0.3), 57, 45, 7.0)
    K(13.4, (-11.5, 13.1, 2.8), 57, 45, 12.4, cut=True)
    K(21.2, (-11.5, 13.1, 2.6), 57, 45, 11.8)
    # départ : Plouf attend sur le toboggan (point 7), hors de l'ombre du toit vu d'en haut
    path = [Vector((PARK[0] + p.x, PARK[1] + p.y, p.z)) for p in giant_slide_path()][7:]
    p0 = path[0]
    K(21.5, (p0.x + 0.5, p0.y - 0.1, p0.z - 0.4), 57, 45, 5.8, cut=True)
    K(25.0, (p0.x + 0.5, p0.y - 0.1, p0.z - 0.5), 57, 45, 5.5)
    t_slide = _slide_times(25.0, 27.4, len(path))
    for k in (7, 14, 21):
        p = path[k]
        K(t_slide[k], (p.x + 0.4, p.y - 0.1, p.z * 0.6 + 0.4), 57, 45, 6.6 + 0.05 * k)
    K(27.6, (-10.6, 12.2, 0.6), 57, 45, 8.6)
    K(31.6, (-10.7, 12.3, 0.8), 57, 45, 10.0)
    K(32.0, (11.25, 8.95, 0.2), 57, 45, 9.6, cut=True)          # Mofus sous la carte du commentaire
    K(38.3, (11.3, 8.9, 0.2), 57, 45, 9.4)
    K(38.8, (FIELD[0] + 1.2, FIELD[1] - 0.1, 0.3), 57, 45, 11.4)
    K(43.6, (FIELD[0] + 1.3, FIELD[1] - 0.1, 0.3), 57, 45, 10.6)
    K(43.9, (SACK[0] + 0.25, SACK[1] - 0.2, 0.4), 57, 45, 6.4, cut=True)
    K(51.5, (SACK[0] + 0.25, SACK[1] - 0.2, 0.4), 57, 45, 5.8)
    spot = _free_spot(ctx)
    K(51.9, (spot[0] - 0.1, spot[1] - 0.5), 57, 45, 8.8, cut=True)
    K(56.3, (spot[0] - 0.1, spot[1] - 0.5), 57, 45, 8.2)
    K(56.7, (2.6, 9.4), 57, 45, 33.0, cut=True)
    K(END, (2.6, 9.4), 57, 43, 34.5)
    for t, s in [(0.0, "whoosh_big"), (3.6, "whoosh"), (8.4, "whoosh"), (13.4, "whoosh"), (21.5, "whoosh"),
                 (32.0, "whoosh"), (43.9, "whoosh"), (51.9, "whoosh"), (56.7, "whoosh_big")]:
        ev.append({"t": t, "sfx": s})

    # ───────── 0–3.5 : ACCROCHE, la tirelire déborde ─────────
    t_app = [3.9 + 0.31 * k for k in range(13)]
    for mo, t in zip(new_abos, t_app):
        mo.hidden_until(t)
    for mo in everyone + [pl]:
        mo.hold(0.0)
    piggy = _piggy(col)
    piggy.location = (PIGGY[0], PIGGY[1], 0.0)
    piggy.rotation_euler = (0, 0, math.radians(-45))         # le groin face caméra
    piggy.keyframe_insert("location", frame=1)
    _shake(piggy, tl, 0.15, 3.1, amp=9)
    coins = []
    for k in range(26):
        tc = 0.3 + k * 0.105
        c = _coin(col, f"EP003_coin_f{k:02d}")
        land = _coin_fountain(c, tl, tc, (PIGGY[0], PIGGY[1], 0.62), rng)
        coins.append(c)
        if k % 2 == 0:
            ev.append({"t": round(tc + land, 3), "sfx": "coin", "gain": 0.35})
    ev.append({"t": 0.3, "sfx": "clatter", "gain": 0.7})
    ev.append({"t": 1.5, "sfx": "clatter", "gain": 0.6})
    for c in coins:                                           # rangées pendant le passage au parc
        _hide_at(c, tl, 13.4)
    for k, mo in enumerate(old_abos[:3]):
        mo.face_point(0.5 + 0.1 * k, PIGGY)
        mo.jump_joy(1.2 + 0.15 * k, n=3, h=0.35, sound="squeak" if k == 0 else None)

    # ───────── 3.5–8.3 : les 13 nouveaux Mofus (+1 pièce chacun) ─────────
    snd = {"champignon": "pop", "feuille": "pop", "caillou": "pop_low", "flamme": "pop_fire", "goutte": "splash"}
    for k, (mo, ta) in enumerate(zip(new_abos, t_app)):
        name = f"Abonné n°{k + 7}"
        mo.appear(ta, snd[species[name]])
        hx, hy, _ = homes[name]
        gz = ctx.ground(hx, hy)
        burst(col, tl, ta, (hx, hy, gz + 0.3), sparkle, n=8, speed=1.6, up=1.0, rng=rng, gravity=1.0)
        c = _coin(col, f"EP003_coin_{k + 7}")
        _coin_rise(c, tl, ta + 0.25, (hx, hy, gz + 0.9))
        ev.append({"t": round(ta + 0.3, 3), "sfx": "coin", "gain": 0.3})
        mo.face_camera(ta + 0.45)
        mo.smile_open(ta + 0.6, 0.6)
    for k, mo in enumerate([ch, fe, ga, br] + old_abos):
        mo.face_camera(4.2 + 0.08 * k)
        mo.jump_joy(5.6 + 0.09 * k, n=2, h=0.42, sound="squeak" if k == 0 else None)
    for k, mo in enumerate(new_abos):
        mo.jump_joy(t_app[-1] + 0.5 + 0.05 * k, n=2, h=0.38, sound="chirp" if k == 0 else None)

    # ───────── 8.3–13.4 : la caisse se remplit -> PLEINE ─────────
    ch.hold(8.25)
    ch.place(8.3, (PIGGY[0] + 0.75, PIGGY[1] - 0.6), 135)
    ch.face_point(8.6, PIGGY)
    ch.tilt_head(9.0)
    _pop(piggy, tl, 10.6, hide_before=False)
    ev.append({"t": 10.6, "sfx": "ding", "gain": 0.9})
    burst(col, tl, 10.65, (PIGGY[0], PIGGY[1], 0.9), get_mat("holo_gold"), n=22, speed=2.4, up=1.6, rng=rng,
          gravity=1.6, size=0.1, life=1.0)
    ch.jump_joy(10.8, n=3, h=0.5, sound="squeak")
    ch.face_camera(11.6)
    ch.smile_open(11.7, 0.8)
    _hide_at(piggy, tl, 13.4)

    # ───────── 13.4–21.5 : le parc est terminé (étape 2) ─────────
    ch.hold(13.35)
    ch.place(13.4, (-8.2, 12.25), 135)
    ga.hold(13.35)
    ga.place(13.4, (-8.1, 13.0), 150)
    stage2 = ctx.obj("bld_0003")
    _grow(stage2, tl, 14.6)
    ev.append({"t": 14.6, "sfx": "build"})
    ev.append({"t": 15.1, "sfx": "build", "gain": 0.5})
    burst(col, tl, 14.8, (*TOWER, 4.6), sparkle, n=30, speed=3.0, up=1.6, rng=rng, gravity=1.5, life=1.2)
    burst(col, tl, 14.6, (PARK[0] - 1.6, PARK[1] - 1.5, 1.2), sparkle, n=22, speed=2.6, up=1.4, rng=rng,
          gravity=1.5, life=1.1)
    burst(col, tl, 14.6, (*PARK, 0.3), get_mat("stone_light"), n=16, speed=2.2, up=0.6, gravity=0.8, rng=rng)
    for mo in (ch, ga):
        mo.face_point(13.8, TOWER)
        mo.jump_joy(16.0, n=3, h=0.5, sound="squeak" if mo is ch else None)
        mo.face_camera(17.6)
        mo.jump_joy(19.4, n=2, h=0.4, sound=None)

    # ───────── 21.5–31.9 : Plouf inaugure le toboggan géant ─────────
    d0 = path[1] - path[0]
    slide_yaw = yaw_towards(d0.x, d0.y)
    pl.hold(21.46)
    pl.pos = Vector((p0.x, p0.y, p0.z + 0.06))
    pl.yaw = _unwrap(pl.yaw, slide_yaw)
    pl.hold(21.5)
    pl.face_camera(21.8)
    pl.jump_joy(22.4, n=3, h=0.18, dur=0.32, sound="chirp")
    pl.turn_to(24.3, slide_yaw, 0.25)
    pl.hold(24.9)
    for k, p in enumerate(path):
        tk = t_slide[k]
        nxt = path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]
        pl.yaw = _unwrap(pl.yaw, yaw_towards(nxt.x, nxt.y))
        pl.pos = Vector((p.x, p.y, p.z + 0.06))
        pl._key_loc(tk, pl.pos)
        pl._key_yaw(tk, pl.yaw)
    pl._sq(25.0, (0.9, 0.9, 1.12))
    pl._sq(27.3, (0.92, 0.92, 1.1))
    ev.append({"t": 25.0, "sfx": "whoosh_big", "gain": 0.9})
    ev.append({"t": 26.2, "sfx": "whoosh", "gain": 0.8})
    land = Vector((-10.25, 11.95, 0.04))                       # dans le bassin, flotte
    mid = (pl.pos + land) / 2 + Vector((0, 0, 0.5))
    pl._key_loc(27.55, mid)
    pl.pos = land
    pl._key_loc(27.75, land)
    pl._sq(27.75, (1.25, 1.25, 0.72))
    pl._sq(27.95, (1, 1, 1))
    ev.append({"t": 27.7, "sfx": "splash", "gain": 1.0})
    burst(col, tl, 27.7, (land.x, land.y, 0.25), get_mat("drop_shine"), n=34, speed=2.4, up=2.6, rng=rng)
    burst(col, tl, 27.75, (land.x, land.y, 0.25), get_mat("water"), n=18, speed=1.8, up=2.0, rng=rng)
    pl.face_camera(28.0)
    pl.smile_open(28.1, 1.0)
    pl.jump_joy(28.3, n=3, h=0.3, sound="chirp")
    for mo in (ch, ga):
        mo.face_point(25.2, (-11.8, 11.0))
        mo.face_point(27.4, (land.x, land.y))
        mo.jump_joy(27.9, n=3, h=0.5, sound="squeak" if mo is ch else None)

    # ───────── 31.9–43.9 : le champ d'Assya ─────────
    for mo, xy in ((fe, (11.95, 7.6)), (br, (12.05, 8.75))):
        mo.hold(31.95)
        mo.place(32.0, xy, 0.0)
        mo.face_point(32.2, (FIELD[0] + 1.2, FIELD[1]))
    field = ctx.obj("bld_0004")
    _grow(field, tl, 38.9)
    ev.append({"t": 38.9, "sfx": "build"})
    burst(col, tl, 39.1, (FIELD[0] + 1.2, FIELD[1], 1.0), sparkle, n=30, speed=3.0, up=1.4, rng=rng, gravity=1.5,
          life=1.1)
    burst(col, tl, 38.9, (FIELD[0] + 1.2, FIELD[1], 0.2), get_mat("soil"), n=18, speed=2.4, up=0.6, gravity=0.8,
          rng=rng)
    fe.tilt_head(34.0)
    br.look_around(34.4, 1.4)
    fe.jump_joy(39.4, n=3, h=0.5, sound="squeak")
    br.jump_joy(39.5, n=3, h=0.55, sound=None)
    fe.face_camera(41.4)
    br.face_camera(41.5)
    fe.smile_open(41.6, 0.8)

    # ───────── 43.9–51.8 : la parcelle pas encore semée ─────────
    ch.hold(43.85)
    ch.place(43.9, (18.55, 7.95), 180)
    ch.face_point(44.2, SACK)
    ch.tilt_head(44.7)
    ch.face_camera(46.9)
    _sad(ch, 48.0, 50.2)
    ev.append({"t": 48.0, "sfx": "sad", "gain": 0.7})
    ch.jump_joy(50.5, n=2, h=0.4, sound="squeak")

    # ───────── 51.8–56.6 : « ton Mofu ici ? » ─────────
    mk = _spot_marker(col, spot)
    _pop(mk, tl, 52.6)
    ev.append({"t": 52.6, "sfx": "ding", "gain": 0.8})
    burst(col, tl, 52.7, (*spot, 0.6), sparkle, n=14, speed=1.5, up=1.2, rng=rng, gravity=1.0)
    # les fondateurs accourent autour de la place libre (déplacement d'épisode uniquement)
    around = [(spot[0] - 0.95, spot[1] - 0.55), (spot[0] + 0.85, spot[1] - 0.6), (spot[0] - 0.4, spot[1] - 1.35),
              (spot[0] + 0.5, spot[1] - 1.45)]
    for mo, xy in zip((ch, fe, br, ga), around):
        mo.hold(51.85)
        mo.place(51.9, xy, 45)
    near = (ch, fe, br, ga)
    for k, mo in enumerate(near):
        mo.face_point(52.8 + 0.05 * k, spot)
        mo.jump_joy(54.2 + 0.07 * k, n=2, h=0.42, sound="squeak" if k == 0 else None)

    for mo in (ch, fe, br, ga):                                # retour à la maison pour le plan large
        mo.hold(56.65)
        mo.place(56.7, homes[mo.name][:2], 45)

    # ───────── 56.6–64 : plan large, tout le monde saute ─────────
    for k, mo in enumerate(everyone):
        mo.face_camera(56.8 + 0.02 * k)
        mo.jump_joy(58.0 + 0.04 * k, n=2, h=0.5, sound="squeak" if k == 0 else None)
        mo.jump_joy(61.4 + 0.03 * k, n=2, h=0.45, sound=None)
    pl.jump_joy(58.2, n=3, h=0.4, sound="chirp")
    pl.jump_joy(61.6, n=2, h=0.35, sound=None)

    for mo in [ch, fe, ga, br, pl] + old_abos + new_abos:
        mo.finalize(END)

    ctx.track("champi_head", lambda: ch.root.matrix_world.translation + Vector((0, 0, 1.0)))
    ctx.track("plouf_head", lambda: pl.root.matrix_world.translation + Vector((0, 0, 1.0)))
    ctx.track("free_spot", lambda: Vector((spot[0], spot[1], 1.0)))


# ───────────────────────── utilitaires ─────────────────────────
def _unwrap(prev, new):
    while new - prev > 180:
        new -= 360
    while new - prev < -180:
        new += 360
    return new


def _slide_times(t0, t1, n):
    """Accélération en début de descente (on part lentement, puis ça file)."""
    return [t0 + (t1 - t0) * (k / (n - 1)) ** 0.8 for k in range(n)]


def _free_spot(ctx):
    """Prochaine place libre réelle (même règle que add_character.py) : la place du prochain abonné."""
    here = str(Path(__file__).resolve().parents[2] / "SCRIPTS")
    if here not in sys.path:
        sys.path.insert(0, here)
    from add_character import free_spot
    return free_spot(ctx.state, ctx.grid)


def _grow(obj, tl, t):
    """Caché jusqu'à t, puis pousse du sol (échelle Z) avec rebond — même effet que l'EP001/EP002."""
    for f, s in ((1, (0.001,) * 3), (tl.f(t) - 1, (0.001,) * 3), (tl.f(t), (1, 1, 0.001)),
                 (tl.f(t + 0.55), (1, 1, 1.1)), (tl.f(t + 0.78), (1, 1, 0.96)), (tl.f(t + 1.0), (1, 1, 1))):
        obj.scale = s
        obj.keyframe_insert("scale", frame=f)


def _pop(obj, tl, t, hide_before=True):
    seq = [(tl.f(t), 0.001 if hide_before else 1.0), (tl.f(t + 0.15), 1.2), (tl.f(t + 0.28), 0.92),
           (tl.f(t + 0.4), 1.0)]
    if hide_before:
        seq = [(1, 0.001)] + seq
    for f, s in seq:
        obj.scale = (s, s, s)
        obj.keyframe_insert("scale", frame=f)


def _hide_at(obj, tl, t):
    s = tuple(obj.scale)
    for f, v in ((tl.f(t) - 1, s), (tl.f(t), (0.001,) * 3)):
        obj.scale = v
        obj.keyframe_insert("scale", frame=f)


def _shake(obj, tl, t, dur, amp=12):
    rz = obj.rotation_euler.z
    n = int(dur / 0.08)
    for k in range(n + 1):
        obj.rotation_euler = (math.radians(amp * (1 if k % 2 else -1)) if 0 < k < n else 0, 0, rz)
        obj.keyframe_insert("rotation_euler", index=0, frame=tl.f(t + k * 0.08))
        obj.location.z = 0.1 if 0 < k < n and k % 2 else 0.0
        obj.keyframe_insert("location", index=2, frame=tl.f(t + k * 0.08))


def _sad(mo, t0, t1):
    mo._sq(t0, (1, 1, 1))
    mo._sq(t0 + 0.25, (1.12, 1.12, 0.82))
    mo._sq(t1 - 0.2, (1.1, 1.1, 0.84))
    mo._sq(t1, (1, 1, 1))


def _piggy(col):
    """Tirelire du village (accessoire TEMPORAIRE d'épisode, même dessin que l'EP002)."""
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
    me = mb.to_mesh("MESH_EP003_piggy")
    return new_object("EP003_piggy", me, col)


def _coin(col, name):
    import bpy
    if "MESH_EP003_coin" not in bpy.data.meshes:
        mb = MeshBuilder()
        mb.cyl(0.16, 0.16, 0.05, (0, 0, 0), "flower_yellow", segs=12, rot=(math.radians(90), 0, 0))
        mb.cyl(0.09, 0.09, 0.06, (0, 0, 0), "holo_gold", segs=10, rot=(math.radians(90), 0, 0))
        mb.to_mesh("MESH_EP003_coin")
    return new_object(name, bpy.data.meshes["MESH_EP003_coin"], col)


def _coin_fountain(o, tl, t, p0, rng):
    """Pièce éjectée de la tirelire : parabole, puis posée au sol. Retourne la durée de vol."""
    a = rng.uniform(0, 2 * math.pi)
    v = rng.uniform(0.7, 1.5)
    vx, vy, vz = v * math.cos(a), v * math.sin(a), rng.uniform(3.2, 4.4)
    g = 9.0
    t_land = (vz + math.sqrt(vz * vz + 2 * g * (p0[2] - 0.05))) / g
    for f, s in ((1, 0.001), (tl.f(t) - 1, 0.001), (tl.f(t), 1.0)):
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=f)
    n = 6
    for k in range(n + 1):
        u = t_land * k / n
        o.location = (p0[0] + vx * u, p0[1] + vy * u, p0[2] + vz * u - 0.5 * g * u * u)
        o.keyframe_insert("location", frame=tl.f(t + u))
    spin = rng.choice((-1, 1)) * rng.uniform(540, 900)
    for u, ax, az in ((0.0, 0, 0), (t_land, 90, spin)):
        o.rotation_euler = (math.radians(ax), 0, math.radians(az))
        o.keyframe_insert("rotation_euler", frame=tl.f(t + u))
    return t_land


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
    me = mb.to_mesh("MESH_EP003_spot")
    return new_object("EP003_spot_marker", me, col, loc=(spot[0], spot[1], 0.02))

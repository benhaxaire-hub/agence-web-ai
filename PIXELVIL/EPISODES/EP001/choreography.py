"""EP001 — « J'ai créé un village... et vous allez décider de son avenir. »

Mise en scène (secondes) — voir episode.json pour la voix et les textes.
  0–3    vue aérienne, zoom rapide vers la clairière
  3–12   la caméra descend : forêt, rivière, terrain presque vide
  12–25  apparition des 5 Mofus fondateurs, découverte des lieux
  25–40  Champi découvre la maison abandonnée, entre, ressort, appelle
  40–53  rassemblement + révélation des terrains disponibles
  53–65  les 3 projets apparaissent (hologrammes) : boulangerie, grande maison, moulin
  65–76  recul : tout le village + les 3 choix
"""
import math
import random
from pvlib.anim import MofuAnim, burst, fireflies, pop_scale, set_interp_at
from pvlib.builder import MeshBuilder, new_object
from pvlib.materials import get_mat
from pvlib import models

HOUSE = (8.5, 9.5)


def run(ctx):
    tl, cam, col, ev = ctx.tl, ctx.cam, ctx.col, ctx.events
    rng = random.Random(1)
    END = ctx.duration
    sparkle = get_mat("sparkle")
    m = {k: ctx.mofu(k) for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf")}
    ch, fe, ga, br, pl = (m[k] for k in ("Champi", "Feuillette", "Galet", "Braise", "Plouf"))

    # ───────── caméra ─────────
    cam.key(0.0, (3.0, 1.0), 22, 20, 120)
    cam.key(3.0, (6.5, 5.5), 42, 38, 30)
    cam.key(6.5, (-3.5, -1.0), 50, 48, 27)
    cam.key(9.5, (2.5, 3.0), 55, 45, 19)
    cam.key(12.0, (5.3, 3.3), 57, 45, 12.5)
    cam.key(24.8, (5.7, 3.9), 57, 45, 11.5)
    cam.key(25.3, (6.5, 5.0), 57, 45, 9.0, cut=True)
    cam.key(28.8, (8.2, 6.6), 57, 45, 8.2)
    cam.key(33.0, (8.4, 6.9), 57, 45, 8.2)
    cam.key(36.5, (8.2, 6.6), 57, 45, 9.5)
    cam.key(39.8, (8.0, 6.4), 57, 45, 10.5)
    cam.key(45.5, (8.0, 6.2), 57, 45, 12.5)
    cam.key(52.6, (7.5, 5.0), 57, 45, 31)
    cam.key(53.0, (2.3, 11.2), 57, 45, 13.5, cut=True)
    cam.key(56.3, (2.6, 11.0), 57, 45, 12.5)
    cam.key(56.6, (13.6, 6.4), 57, 45, 15.5, cut=True)
    cam.key(59.8, (13.8, 6.3), 57, 45, 14.5)
    cam.key(60.1, (10.3, -2.6), 57, 45, 14.0, cut=True)
    cam.key(62.5, (10.0, -2.4), 57, 45, 13.0)
    cam.key(64.6, (7.6, 4.8), 57, 45, 31)
    cam.key(70.5, (3.5, 1.5), 57, 45, 74)
    cam.key(END, (3.5, 1.5), 57, 41, 70)
    for t, s in [(0.0, "whoosh_big"), (46.6, "whoosh"), (53.0, "whoosh"), (56.6, "whoosh"),
                 (60.1, "whoosh"), (63.2, "whoosh"), (65.0, "whoosh_big")]:
        ev.append({"t": t, "sfx": s})

    # ───────── 12–25 : apparition des Mofus ─────────
    spawns = {ch: (6.3, 4.0, 13.0, "pop"), fe: (4.6, 5.0, 13.8, "pop"), ga: (6.6, 2.2, 14.6, "pop_low"),
              br: (3.9, 3.9, 15.4, "pop_fire"), pl: (4.4, 0.9, 16.2, "splash")}
    for mo, (x, y, t, snd) in spawns.items():
        mo.place(0.0, (x, y), 45)
        mo.hidden_until(t)
        mo.appear(t, snd)
        z = ctx.ground(x, y)
        if mo is pl:
            burst(col, tl, t, (x, y, z + 0.1), get_mat("drop_shine"), n=16, speed=1.6, up=1.6, rng=rng)
        else:
            burst(col, tl, t, (x, y, z + 0.3), sparkle, n=12, speed=1.8, up=1.0, rng=rng, gravity=1.0)
    ch.look_around(13.6, 1.8)
    ch.hop_to(16.8, (5.9, 4.5))
    ch.tilt_head(18.0)
    ch.hop_to(19.6, (6.3, 4.8))
    ch.look_around(21.0, 1.6)
    ch.face_camera(23.2)
    ch.smile_open(23.4, 0.8)
    fe.face_camera(14.3)
    fe.smile_open(14.4, 0.7)
    fe.hop_to(16.0, (5.0, 5.6))
    fe.tilt_head(17.6, ang=-14)
    fe.hop_to(19.2, (5.3, 4.8))
    fe.look_around(22.0, 1.8)
    ga.hop_to(17.0, (6.1, 2.6), hop_dur=0.42, hop_h=0.12)
    ga.face_camera(19.4)
    ga.hop_to(21.0, (5.8, 3.0), hop_dur=0.42, hop_h=0.12)
    br.jump_joy(16.0, n=2)
    br.hop_to(18.5, (3.8, 3.2), hop_dur=0.26)
    br.hop_to(20.5, (3.6, 4.2), hop_dur=0.26)
    br.jump_joy(22.5, n=1)
    pl.hop_to(16.7, (5.3, 1.7))
    pl.face_camera(18.0)
    pl.hop_to(18.9, (5.9, 2.4))
    pl.face_point(22.0, (4.4, 0.9))
    pl.jump_joy(23.5, n=1)

    # ───────── 25–40 : la maison abandonnée ─────────
    ch.hop_to(25.6, (7.6, 6.2))
    ch.face_point(26.9, HOUSE)
    ch.tilt_head(27.3)
    ch.hop_to(28.2, (8.5, 6.9))
    door = ctx.obj("bld_0001__door")
    for t, a in [(0.0, 0), (29.2, 0), (29.8, -100), (34.6, -100), (35.2, -100)]:
        door.rotation_euler = (0, 0, math.radians(a))
        door.keyframe_insert("rotation_euler", index=2, frame=tl.f(t))
    ev.append({"t": 29.2, "sfx": "creak"})
    ch.hop_to(29.9, (8.5, 8.7), hop_dur=0.3)
    ch.vanish(30.75)
    ev += [{"t": 31.2, "sfx": "clatter"}, {"t": 32.1, "sfx": "clatter", "gain": 0.8}]
    ch.place(32.9, (8.5, 7.9), 45)
    ch.appear(33.0, "poof")
    burst(col, tl, 33.0, (8.5, 7.7, 0.4), get_mat("stone_light"), n=14, speed=1.4, up=0.6, gravity=0.6, rng=rng)
    ch.hop_to(33.35, (8.5, 6.6), hop_dur=0.26, hop_h=0.35)
    ch.face_camera(34.0, 0.1)
    ch.jump_joy(34.1, n=3)
    ch.face_point(35.6, (5.0, 4.0))
    ch.call_out(36.0, n=2)
    for mo, t in ((fe, 36.5), (br, 36.6), (ga, 36.8), (pl, 36.7)):
        mo.face_point(t, (8.5, 6.6))
        mo.jump_joy(t + 0.25, n=1, h=0.3, sound=None)
    ch.face_camera(38.2)

    # ───────── 40–53 : rassemblement + terrains disponibles ─────────
    homes = {mo["name"]: mo["home"] for mo in ctx.state["mofus"]}
    br.hop_to(40.0, homes["Braise"][:2], hop_dur=0.26)
    ch.hop_to(40.2, homes["Champi"][:2])
    fe.hop_to(40.4, homes["Feuillette"][:2])
    ga.hop_to(40.6, homes["Galet"][:2], hop_dur=0.38, hop_h=0.12)
    pl.hop_to(40.8, homes["Plouf"][:2], hop_dur=0.32)
    for mo in m.values():
        mo.face_point(45.2, HOUSE)
    ch.face_camera(46.0)
    br.jump_joy(47.0, n=2, sound=None)
    sites = {s["id"]: s for s in ctx.state["sites"]}
    markers = {}
    for k, (sid, t) in enumerate([("site_A", 48.6), ("site_B", 49.4), ("site_C", 50.2)]):
        markers[sid] = _marker(col, sites[sid], _marker_mat(sid))
        pop_scale(markers[sid], tl, t, dur=0.5)
        ev.append({"t": t, "sfx": "ding", "gain": 0.8})
    ch.face_point(48.6, sites["site_A"]["center"])
    fe.face_point(49.4, sites["site_B"]["center"])
    pl.face_point(50.2, sites["site_C"]["center"])
    ga.face_camera(51.0)
    ch.face_camera(51.5)

    # ───────── 53–65 : les trois projets ─────────
    ghosts = []
    for sid, t in (("site_A", 53.4), ("site_B", 57.0), ("site_C", 60.5)):
        s = sites[sid]
        tint = OPTION_COLORS[sid]
        main, parts = models.building_meshes(s["candidate"])
        h = new_object(f"EP001_holo_{s['candidate']}", main, col, loc=(*s["center"], 0.0), rot_z=s["rot"])
        ghosts += _ghost(h, tint)
        _grow(h, tl, t)
        for pname, (pm, ploc) in parts.items():
            p = new_object(f"EP001_holo_{s['candidate']}__{pname}", pm, col, loc=ploc, parent=h)
            ghosts += _ghost(p, tint)
            if pname == "wheel":
                for tt in (t, END):
                    p.rotation_euler = (-(tt - t) * 1.3, 0, 0)
                    p.keyframe_insert("rotation_euler", index=0, frame=tl.f(tt))
                set_interp_at(p, {tl.f(t)}, "LINEAR")
        burst(col, tl, t + 0.2, (*s["center"], 2.0), sparkle, n=22, speed=3.2, up=1.6, rng=rng, gravity=1.5, life=1.1)
        ev.append({"t": t, "sfx": "build"})
    for g in set(ghosts):
        _pulse(g, tl, 53.0, END)
    br.jump_joy(63.0, n=2, sound=None)
    pl.jump_joy(63.4, n=2, sound=None)
    ch.jump_joy(63.8, n=2)
    fe.tilt_head(63.2)

    # ───────── 65–76 : tout le village ─────────
    for k, mo in enumerate(m.values()):
        mo.face_camera(65.3 + 0.1 * k)
        mo.jump_joy(69.0 + 0.08 * k, n=2, h=0.5, sound="squeak" if k == 0 else None)

    fireflies(col, tl, END, (7.0, 6.0), 9.0, sparkle, n=28)
    for mo in m.values():
        mo.finalize(END)

    # pistes 2D pour le montage (bulles, étiquettes)
    ctx.track("champi_head", lambda: ch.root.matrix_world.translation + _v(0, 0, 1.0))
    for sid, hz in (("site_A", 5.6), ("site_B", 6.6), ("site_C", 5.4)):
        c = sites[sid]["center"]
        ctx.track(sid, lambda c=c, hz=hz: _v(c[0], c[1], hz))


def _v(x, y, z):
    from mathutils import Vector
    return Vector((x, y, z))


OPTION_COLORS = {"site_A": "#ffcf6b", "site_B": "#8eeaff", "site_C": "#a8f08a"}


def _marker_mat(sid):
    import bpy
    from pvlib.palette import hex_to_linear
    name = f"PV_EP001_marker_{sid}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = hex_to_linear(OPTION_COLORS[sid])
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = 3.0
    return m


def _ghost(obj, tint_hex):
    """Version 'projet' d'un bâtiment : vraies couleurs, translucide, légère lueur teintée.
    Copie des matériaux au niveau OBJET (le maillage officiel n'est pas touché)."""
    import bpy
    from pvlib.palette import hex_to_linear
    tint = hex_to_linear(tint_hex)
    out = []
    for slot in obj.material_slots:
        base = slot.material
        name = f"{base.name}__ghost_{tint_hex[1:]}"
        g = bpy.data.materials.get(name)
        if g is None:
            g = base.copy()
            g.name = name
            b = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bc = b.inputs["Base Color"].default_value
            mix = tuple(bc[i] * 0.55 + tint[i] * 0.45 for i in range(3)) + (1.0,)
            b.inputs["Base Color"].default_value = mix
            b.inputs["Emission Color"].default_value = mix
            b.inputs["Emission Strength"].default_value = 0.5
            b.inputs["Alpha"].default_value = 0.78
        slot.link = "OBJECT"
        slot.material = g
        out.append(g)
    return out


def _grow(obj, tl, t):
    """Caché jusqu'à t, puis pousse du sol (échelle Z) avec rebond."""
    for f, s in ((1, (0.001,) * 3), (tl.f(t) - 1, (0.001,) * 3), (tl.f(t), (1, 1, 0.001)),
                 (tl.f(t + 0.55), (1, 1, 1.1)), (tl.f(t + 0.78), (1, 1, 0.96)), (tl.f(t + 1.0), (1, 1, 1))):
        obj.scale = s
        obj.keyframe_insert("scale", frame=f)


def _marker(col, site, mat):
    """Cadre lumineux posé au sol : 'terrain disponible' (élément TEMPORAIRE)."""
    w, d = site["size"]
    mb = MeshBuilder()
    for sx in (-1, 1):
        mb.box((w, 0.14, 0.08), (0, sx * d / 2, 0.06), mat)
        mb.box((0.14, d, 0.08), (sx * w / 2, 0, 0.06), mat)
        for sy in (-1, 1):
            mb.box((0.22, 0.22, 0.5), (sx * w / 2, sy * d / 2, 0.25), mat)
    me = mb.to_mesh(f"MESH_EP001_marker_{site['id']}")
    return new_object(f"EP001_marker_{site['id']}", me, col, loc=(*site["center"], 0.02), rot_z=site["rot"])


def _pulse(mat, tl, t0, t1):
    """Lueur qui 'respire' sur les projets (attire l'œil, invite à voter)."""
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    inp = b.inputs["Emission Strength"]
    t, k = t0, 0
    while t <= t1:
        inp.default_value = 0.35 if k % 2 else 0.9
        inp.keyframe_insert("default_value", frame=tl.f(t))
        t += 0.8
        k += 1

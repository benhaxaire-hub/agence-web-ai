"""Animation PIXELVIL : outils réutilisables (Mofus, caméra, effets).

Temps exprimés en SECONDES ; conversion en images via Timeline(fps).
Les animations ne sont JAMAIS enregistrées dans WORLD/village.blend :
uniquement dans EPISODES/EPxxx/EPxxx_scene.blend.
"""
import math
import random
import bpy
from mathutils import Vector

R = math.radians


class Timeline:
    def __init__(self, fps):
        self.fps = fps

    def f(self, t):
        return 1 + int(round(t * self.fps))


def set_default_interp(kind="BEZIER"):
    prefs = bpy.context.preferences.edit
    prefs.keyframe_new_interpolation_type = kind
    prefs.keyframe_new_handle_type = "AUTO_CLAMPED"


def iter_fcurves(idblock):
    ad = getattr(idblock, "animation_data", None)
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        return list(act.fcurves)
    except AttributeError:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out.extend(bag.fcurves)
        return out


def set_interp_at(idblock, frames, kind="CONSTANT", path=None):
    for fc in iter_fcurves(idblock):
        if path and not fc.data_path.startswith(path):
            continue
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) in frames:
                kp.interpolation = kind


def yaw_towards(dx, dy):
    """Lacet pour que la face avant (-Y local) regarde la direction (dx, dy)."""
    return math.degrees(math.atan2(dx, -dy))


def unwrap(prev, new):
    while new - prev > 180:
        new -= 360
    while new - prev < -180:
        new += 360
    return new


class MofuAnim:
    """Pilote un Mofu (hiérarchie racine -> squash -> corps/yeux/bouche)."""

    def __init__(self, root, tl, ground_fn, events=None, rng_seed=0):
        self.root = root
        self.tl = tl
        self.ground = ground_fn
        self.events = events if events is not None else []
        kids = {c.name.split("__")[-1]: c for c in root.children_recursive}
        self.squash = kids["squash"]
        self.eyes = kids["eyes"]
        self.mouth = kids["mouth"]
        self.tip = kids.get("tip")
        self.pos = Vector(root.location)
        self.yaw = math.degrees(root.rotation_euler.z)
        self.scale_keys = {}     # frame -> (sx,sy,sz)
        self.rng = random.Random(rng_seed)
        self.visible_from = 0.0
        self.name = root.get("pv_name", root.name)

    # ---- clés de base ----
    def _key_loc(self, t, p):
        self.root.location = p
        self.root.keyframe_insert("location", frame=self.tl.f(t))

    def _key_yaw(self, t, yaw):
        self.root.rotation_euler = (0, 0, R(yaw))
        self.root.keyframe_insert("rotation_euler", index=2, frame=self.tl.f(t))

    def _sq(self, t, s):
        self.scale_keys[self.tl.f(t)] = s

    def hold(self, t):
        self._key_loc(t, self.pos)
        self._key_yaw(t, self.yaw)

    def place(self, t, xy, yaw=None):
        z = self.ground(*xy)
        self.pos = Vector((xy[0], xy[1], z))
        if yaw is not None:
            self.yaw = unwrap(self.yaw, yaw)
        self.hold(t)

    # ---- comportements ----
    def hidden_until(self, t):
        self._sq(0.0, (0, 0, 0))
        self._sq(t, (0, 0, 0))
        self.visible_from = t

    def appear(self, t, sound="pop"):
        self._sq(t, (0, 0, 0))
        self._sq(t + 0.12, (1.25, 1.25, 1.35))
        self._sq(t + 0.24, (0.9, 0.9, 0.85))
        self._sq(t + 0.36, (1.0, 1.0, 1.0))
        self.events.append({"t": round(t, 3), "sfx": sound, "who": self.name})
        return t + 0.4

    def vanish(self, t):
        self._sq(t, (1, 1, 1))
        self._sq(t + 0.08, (0, 0, 0))

    def turn_to(self, t, yaw, dur=0.18):
        self.hold(t)
        self.yaw = unwrap(self.yaw, yaw)
        self._key_yaw(t + dur, self.yaw)
        self._key_loc(t + dur, self.pos)
        return t + dur

    def face_point(self, t, xy, dur=0.18):
        return self.turn_to(t, yaw_towards(xy[0] - self.pos.x, xy[1] - self.pos.y), dur)

    def face_camera(self, t, dur=0.2):
        return self.turn_to(t, 45.0, dur)

    def hop_to(self, t, xy, hop_dur=0.3, hop_h=0.26, step=0.55, sound=True, gain=0.35):
        """Déplacement par petits bonds jusqu'à xy. Retourne l'instant d'arrivée."""
        start = Vector(self.pos)
        target = Vector((xy[0], xy[1], 0))
        d = Vector((target.x - start.x, target.y - start.y, 0))
        dist = d.length
        if dist < 1e-3:
            return t
        t = self.turn_to(t, yaw_towards(d.x, d.y), 0.12)
        n = max(1, int(math.ceil(dist / step)))
        for k in range(1, n + 1):
            p = start + d * (k / n)
            z0 = self.pos.z
            z1 = self.ground(p.x, p.y)
            mid = (self.pos + Vector((p.x, p.y, z1))) / 2
            self._key_loc(t, self.pos)
            self._sq(t, (1.12, 1.12, 0.84))
            self._sq(t + hop_dur * 0.25, (0.92, 0.92, 1.12))
            self._key_loc(t + hop_dur * 0.5, Vector((mid.x, mid.y, max(z0, z1) + hop_h)))
            self.pos = Vector((p.x, p.y, z1))
            self._key_loc(t + hop_dur, self.pos)
            self._sq(t + hop_dur, (1.16, 1.16, 0.8))
            self._sq(t + hop_dur + 0.08, (1, 1, 1))
            if sound:
                self.events.append({"t": round(t + hop_dur, 3), "sfx": "hop", "gain": gain, "who": self.name})
            t += hop_dur + 0.04
        self._key_yaw(t, self.yaw)
        return t

    def jump_joy(self, t, n=3, h=0.55, dur=0.36, sound="squeak"):
        for k in range(n):
            self._key_loc(t, self.pos)
            self._sq(t, (1.2, 1.2, 0.75))
            self._sq(t + dur * 0.2, (0.85, 0.85, 1.25))
            self._key_loc(t + dur * 0.5, self.pos + Vector((0, 0, h)))
            self._key_loc(t + dur, self.pos)
            self._sq(t + dur, (1.2, 1.2, 0.78))
            self._sq(t + dur + 0.07, (1, 1, 1))
            if sound and k == 0:
                self.events.append({"t": round(t, 3), "sfx": sound, "who": self.name})
            t += dur + 0.06
        return t

    def look_around(self, t, dur=1.6, amp=40):
        base = self.yaw
        seq = [base + amp, base - amp, base]
        step = dur / len(seq)
        self.hold(t)
        for k, y in enumerate(seq):
            self.yaw = y
            self._key_yaw(t + step * (k + 1), y)
        self._key_loc(t + dur, self.pos)
        return t + dur

    def tilt_head(self, t, dur=0.8, ang=14):
        sq = self.squash
        sq.rotation_euler = (0, 0, 0)
        sq.keyframe_insert("rotation_euler", index=1, frame=self.tl.f(t))
        sq.rotation_euler = (0, R(ang), 0)
        sq.keyframe_insert("rotation_euler", index=1, frame=self.tl.f(t + dur * 0.3))
        sq.keyframe_insert("rotation_euler", index=1, frame=self.tl.f(t + dur * 0.7))
        sq.rotation_euler = (0, 0, 0)
        sq.keyframe_insert("rotation_euler", index=1, frame=self.tl.f(t + dur))
        return t + dur

    def call_out(self, t, n=2, sound="chirp"):
        """Bouche grande ouverte + cri (appelle les autres)."""
        for k in range(n):
            tt = t + k * 0.75
            m = self.mouth
            m.scale = (1, 1, 0.6)
            m.keyframe_insert("scale", frame=self.tl.f(tt))
            m.scale = (1.3, 1, 2.4)
            m.keyframe_insert("scale", frame=self.tl.f(tt + 0.08))
            m.keyframe_insert("scale", frame=self.tl.f(tt + 0.42))
            m.scale = (1, 1, 0.6)
            m.keyframe_insert("scale", frame=self.tl.f(tt + 0.55))
            self._sq(tt, (1, 1, 1))
            self._sq(tt + 0.1, (0.92, 0.92, 1.14))
            self._sq(tt + 0.45, (0.96, 0.96, 1.06))
            self._sq(tt + 0.6, (1, 1, 1))
            self.events.append({"t": round(tt, 3), "sfx": sound, "who": self.name})
        return t + n * 0.75

    def smile_open(self, t, dur=0.6):
        m = self.mouth
        m.scale = (1, 1, 0.6)
        m.keyframe_insert("scale", frame=self.tl.f(t))
        m.scale = (1.15, 1, 1.5)
        m.keyframe_insert("scale", frame=self.tl.f(t + 0.1))
        m.keyframe_insert("scale", frame=self.tl.f(t + dur - 0.1))
        m.scale = (1, 1, 0.6)
        m.keyframe_insert("scale", frame=self.tl.f(t + dur))

    def blink(self, t):
        e = self.eyes
        for dt, s in ((0, 1.0), (0.05, 0.1), (0.11, 1.0)):
            e.scale = (1, 1, s)
            e.keyframe_insert("scale", index=2, frame=self.tl.f(t + dt))

    def finalize(self, t_end, idle=True):
        """Clignements automatiques + respiration dans les temps morts + flamme."""
        t = max(0.6, self.visible_from + 0.8) + self.rng.uniform(0, 1.5)
        while t < t_end - 0.3:
            self.blink(t)
            t += self.rng.uniform(2.2, 4.2)
        if idle:
            busy = sorted(self.scale_keys)
            t = self.visible_from + 0.5
            phase = 0
            while t < t_end:
                f = self.tl.f(t)
                if all(abs(f - b) > int(0.35 * self.tl.fps) for b in busy):
                    self.scale_keys[f] = (1.03, 1.03, 0.97) if phase % 2 else (0.99, 0.99, 1.02)
                phase += 1
                t += 0.6
        for f in sorted(self.scale_keys):
            self.squash.scale = self.scale_keys[f]
            self.squash.keyframe_insert("scale", frame=f)
        if self.tip is not None:
            t = 0.0
            while t < t_end:
                self.tip.scale = (1 + self.rng.uniform(-0.12, 0.12), 1 + self.rng.uniform(-0.12, 0.12),
                                  1 + self.rng.uniform(-0.2, 0.25))
                self.tip.keyframe_insert("scale", frame=self.tl.f(t))
                t += 0.14


class CameraAnim:
    """Rig caméra d'épisode : pivot (cible, inclinaison, lacet) + ortho_scale."""

    def __init__(self, pivot, cam, tl):
        self.pivot, self.cam, self.tl = pivot, cam, tl
        self.cut_frames = set()

    def key(self, t, target, tilt, yaw, ortho, cut=False):
        f = self.tl.f(t)
        if cut:
            self.cut_frames.add(f - 1)
        self.pivot.location = (target[0], target[1], target[2] if len(target) > 2 else 0.0)
        self.pivot.rotation_euler = (R(tilt), 0, R(yaw))
        self.pivot.keyframe_insert("location", frame=f)
        self.pivot.keyframe_insert("rotation_euler", frame=f)
        self.cam.data.ortho_scale = ortho
        self.cam.data.keyframe_insert("ortho_scale", frame=f)

    def finalize(self):
        set_interp_at(self.pivot, self.cut_frames, "CONSTANT")
        set_interp_at(self.cam.data, self.cut_frames, "CONSTANT")


def anim_loc_keys(obj, tl, keys):
    for t, loc in keys:
        obj.location = loc
        obj.keyframe_insert("location", frame=tl.f(t))


def pop_scale(obj, tl, t, final=1.0, axis_z_only=False, dur=0.9, hide_before=True):
    seq = [(0.0, 0.0), (0.55, 1.1), (0.78, 0.96), (1.0, 1.0)]
    if hide_before:
        _sc(obj, 0.0, axis_z_only)
        obj.keyframe_insert("scale", frame=1)
    for k, v in seq:
        _sc(obj, final * (v if v > 0 else 0.001), axis_z_only)
        obj.keyframe_insert("scale", frame=tl.f(t + dur * k))


def _sc(obj, v, z_only):
    obj.scale = (1, 1, max(v, 0.001)) if z_only else (max(v, 0.001),) * 3


def burst(collection, tl, t, center, mat, n=14, speed=2.2, size=0.12, rng=None, up=1.5, life=0.9, gravity=3.0):
    """Gerbe de cubes (étincelles / éclaboussures / poussière). Objets TEMPORAIRES."""
    import bmesh
    rng = rng or random.Random(int(t * 1000))
    mname = f"MESH_fx_cube_{size:.2f}_{mat.name}"
    if mname not in bpy.data.meshes:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=size)
        me = bpy.data.meshes.new(mname)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
    me = bpy.data.meshes[mname]
    objs = []
    for k in range(n):
        o = bpy.data.objects.new(f"fx_{tl.f(t)}_{k}", me)
        collection.objects.link(o)
        a = rng.uniform(0, 2 * math.pi)
        v = rng.uniform(0.5, 1.0) * speed
        vx, vy, vz = math.cos(a) * v, math.sin(a) * v, rng.uniform(0.6, 1.0) * up * 2
        c = Vector(center)
        o.scale = (0.001,) * 3
        o.keyframe_insert("scale", frame=1)
        o.keyframe_insert("scale", frame=tl.f(t) - 1)
        steps = 5
        for s in range(steps + 1):
            tt = life * s / steps
            o.location = c + Vector((vx * tt, vy * tt, vz * tt - gravity * tt * tt))
            o.keyframe_insert("location", frame=tl.f(t + tt))
            sc = 1.0 if s < steps - 1 else (0.6 if s == steps - 1 else 0.001)
            o.scale = (sc,) * 3
            o.keyframe_insert("scale", frame=tl.f(t + tt))
        o.rotation_euler = (0, 0, 0)
        o.keyframe_insert("rotation_euler", frame=tl.f(t))
        o.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
        o.keyframe_insert("rotation_euler", frame=tl.f(t + life))
        objs.append(o)
    return objs


def fireflies(collection, tl, t_end, center, radius, mat, n=26, seed=11, zmin=0.5, zmax=2.6):
    """Lucioles magiques flottantes (ambiance)."""
    import bmesh
    rng = random.Random(seed)
    mname = "MESH_fx_firefly"
    if mname not in bpy.data.meshes:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.09)
        me = bpy.data.meshes.new(mname)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
    me = bpy.data.meshes[mname]
    for k in range(n):
        o = bpy.data.objects.new(f"fx_firefly_{k}", me)
        collection.objects.link(o)
        a = rng.uniform(0, 2 * math.pi)
        r = radius * math.sqrt(rng.random())
        cx, cy = center[0] + math.cos(a) * r, center[1] + math.sin(a) * r
        ph = rng.uniform(0, 6.28)
        t = 0.0
        while t <= t_end + 1:
            o.location = (cx + 0.5 * math.sin(t * 0.7 + ph), cy + 0.5 * math.cos(t * 0.6 + ph),
                          zmin + (zmax - zmin) * (0.5 + 0.5 * math.sin(t * 0.9 + ph)))
            o.keyframe_insert("location", frame=tl.f(t))
            s = 0.6 + 0.4 * math.sin(t * 2.3 + ph * 2)
            o.scale = (s, s, s)
            o.keyframe_insert("scale", frame=tl.f(t))
            t += 0.8

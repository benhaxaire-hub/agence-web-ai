"""Génération UNIQUE du terrain + reconstruction de la scène Blender depuis l'état.

- generate_terrain_grid() n'est appelé qu'UNE fois (create_world.py). Le résultat
  est figé dans WORLD/terrain_grid.json : le terrain n'est plus jamais régénéré.
- build_world() reconstruit exactement la même scène à partir de
  terrain_grid.json + village_state.json.
"""
import math
import random
import bpy
from mathutils import Vector
from . import models
from .builder import MeshBuilder, new_object, get_collection
from .materials import get_mat, water_mat, waterfall_mat
from .palette import hex_to_linear

R = math.radians
N = 52
ORIGIN = -26.0
WATER_LEVEL = -0.15
RIVER_POLY = [(-11.0, 12.5), (-8.0, 9.0), (-5.0, 6.5), (-2.0, 5.0), (1.0, 3.5), (4.0, 1.0),
              (6.5, -2.5), (8.5, -6.5), (10.5, -11.0), (12.5, -16.0), (14.5, -22.0), (16.0, -27.0)]
POND = ((-11.0, 12.5), 2.4)
PATHS = [[(8.5, 6.6), (7.2, 5.0), (5.6, 3.6), (4.2, 2.9)]]
SURF_MAT = {"G1": "grass_1", "G2": "grass_2", "G3": "grass_3", "S": "sand", "D": "dirt_path", "W": "soil", "R": "rock"}
SIDE_TOP = {"G1": "grass_side", "G2": "grass_side", "G3": "grass_side", "S": "sand", "D": "dirt_path", "W": "soil", "R": "rock"}


def cell_center(i, j):
    return ORIGIN + i + 0.5, ORIGIN + j + 0.5


def world_to_cell(x, y):
    return int(math.floor(x - ORIGIN)), int(math.floor(y - ORIGIN))


def _seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def poly_dist(p, poly):
    return min(_seg_dist(p, poly[k], poly[k + 1]) for k in range(len(poly) - 1))


def island_radius(theta):
    return 21.5 + 1.2 * math.sin(3 * theta + 0.7) + 0.7 * math.sin(5 * theta + 2.1) + 0.4 * math.sin(7 * theta + 4.0)


# ───────────────────────── génération (une seule fois) ─────────────────────────
def generate_terrain_grid(seed=7):
    rng = random.Random(seed)
    land = [[False] * N for _ in range(N)]
    for j in range(N):
        for i in range(N):
            x, y = cell_center(i, j)
            land[j][i] = math.hypot(x, y) < island_radius(math.atan2(y, x))
    # distance au bord (BFS)
    INF = 999
    de = [[0 if not land[j][i] else INF for i in range(N)] for j in range(N)]
    frontier = [(i, j) for j in range(N) for i in range(N) if not land[j][i]]
    while frontier:
        nxt = []
        for i, j in frontier:
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = i + di, j + dj
                if 0 <= a < N and 0 <= b < N and de[b][a] > de[j][i] + 1:
                    de[b][a] = de[j][i] + 1
                    nxt.append((a, b))
        frontier = nxt
    heights = [[None] * N for _ in range(N)]
    bottoms = [[None] * N for _ in range(N)]
    surface = [[None] * N for _ in range(N)]
    hill_c = (-14.5, 16.5)
    mounds = [((-12.0, -6.0), 3.0), ((-6.0, -12.5), 2.5), ((1.5, -15.0), 2.2), ((-17.0, 3.0), 2.5)]
    for j in range(N):
        for i in range(N):
            if not land[j][i]:
                continue
            x, y = cell_center(i, j)
            dr = poly_dist((x, y), RIVER_POLY)
            dp = math.hypot(x - POND[0][0], y - POND[0][1])
            h = 0.0
            if dr < 1.45 or dp < POND[1]:
                surf, h = "W", -0.5
            elif dr < 2.45 or dp < POND[1] + 1.0:
                surf = "S"
            else:
                r = math.hypot(x - hill_c[0], y - hill_c[1])
                h = 2.0 if r < 2.5 else 1.5 if r < 4.0 else 1.0 if r < 5.5 else 0.5 if r < 7.0 else 0.0
                for (mx, my), mr in mounds:
                    if math.hypot(x - mx, y - my) < mr:
                        h = max(h, 0.5)
                v = (math.sin(x * 0.35 + 1.3) * math.cos(y * 0.29 - 0.7) + 0.5 * math.sin((x + y) * 0.61)
                     + rng.uniform(-0.35, 0.35))
                surf = "G2" if v < -0.35 else "G3" if v > 0.45 else "G1"
                if h >= 1.5 and rng.random() < 0.3:
                    surf = "R"
                if any(poly_dist((x, y), pth) < 0.75 for pth in PATHS):
                    surf = "D"
            heights[j][i] = h
            surface[j][i] = surf
            depth = 1.5 + min(de[j][i], 11) * 0.62 + rng.uniform(0, 1.0)
            bottoms[j][i] = -round(depth * 2) / 2
    return {"size": N, "cell": 1.0, "origin": [ORIGIN, ORIGIN], "water_level": WATER_LEVEL,
            "seed": seed, "river_polyline": RIVER_POLY, "pond": [list(POND[0]), POND[1]],
            "paths": PATHS, "heights": heights, "bottoms": bottoms, "surface": surface}


def height_at(grid, x, y):
    i, j = world_to_cell(x, y)
    if not (0 <= i < N and 0 <= j < N) or grid["heights"][j][i] is None:
        return None
    h = grid["heights"][j][i]
    return WATER_LEVEL if grid["surface"][j][i] == "W" else h


def cell_surface(grid, x, y):
    i, j = world_to_cell(x, y)
    if not (0 <= i < N and 0 <= j < N):
        return None
    return grid["surface"][j][i]


# ───────────────────────── maillages du terrain ─────────────────────────
def _bands(z0, z1, top, top_mat):
    cuts = [(top - 0.3, top_mat), (top - 1.6, "soil"), (-4.5, "soil_dark"), (-999, "stone_under")]
    out = []
    hi = z1
    for limit, mat in cuts:
        lo = max(z0, limit)
        if hi > lo:
            out.append((lo, hi, mat))
        hi = min(hi, limit)
        if hi <= z0:
            break
    return out


def build_terrain(grid, col):
    mb = MeshBuilder()
    H, B, S = grid["heights"], grid["bottoms"], grid["surface"]
    for j in range(N):
        for i in range(N):
            h = H[j][i]
            if h is None:
                continue
            b = B[j][i]
            x0, y0 = ORIGIN + i, ORIGIN + j
            x1, y1 = x0 + 1, y0 + 1
            s = S[j][i]
            mb.quad([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], SURF_MAT[s])
            mb.quad([(x0, y1, b), (x1, y1, b), (x1, y0, b), (x0, y0, b)], "stone_under")
            for di, dj, face in ((1, 0, "+x"), (-1, 0, "-x"), (0, 1, "+y"), (0, -1, "-y")):
                a, c = i + di, j + dj
                nh = H[c][a] if 0 <= a < N and 0 <= c < N else None
                intervals = []
                if nh is None:
                    intervals.append((b, h))
                else:
                    nb = B[c][a]
                    if h > nh:
                        intervals.append((max(b, nh), h))
                    if b < nb:
                        intervals.append((b, min(h, nb)))
                for z0, z1 in intervals:
                    for lo, hi, mat in _bands(z0, z1, h, SIDE_TOP[s]):
                        if face == "+x":
                            pts = [(x1, y0, lo), (x1, y1, lo), (x1, y1, hi), (x1, y0, hi)]
                        elif face == "-x":
                            pts = [(x0, y1, lo), (x0, y0, lo), (x0, y0, hi), (x0, y1, hi)]
                        elif face == "+y":
                            pts = [(x1, y1, lo), (x0, y1, lo), (x0, y1, hi), (x1, y1, hi)]
                        else:
                            pts = [(x0, y0, lo), (x1, y0, lo), (x1, y0, hi), (x0, y0, hi)]
                        mb.quad(pts, mat)
    mesh = _finish_no_recalc(mb, "MESH_terrain_main")
    obj = new_object("terrain_main", mesh, col)
    obj["pv_id"] = "terrain_main"
    obj["pv_permanent"] = True
    obj["pv_locked"] = True
    return obj


def _finish_no_recalc(mb, name):
    mesh = bpy.data.meshes.new(name)
    mb.bm.to_mesh(mesh)
    mb.bm.free()
    for m in mb.mats:
        mesh.materials.append(m if isinstance(m, bpy.types.Material) else get_mat(m))
    return mesh


def build_water(grid, col):
    mb = MeshBuilder()
    wf = MeshBuilder()
    H, S = grid["heights"], grid["surface"]
    wl = WATER_LEVEL
    wmat, fmat = water_mat(), waterfall_mat()
    for j in range(N):
        for i in range(N):
            if S[j][i] != "W":
                continue
            x0, y0 = ORIGIN + i, ORIGIN + j
            x1, y1 = x0 + 1, y0 + 1
            mb.quad([(x0, y0, wl), (x1, y0, wl), (x1, y1, wl), (x0, y1, wl)], wmat)
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, c = i + di, j + dj
                if 0 <= a < N and 0 <= c < N and H[c][a] is not None:
                    continue
                zb = -9.0
                off = 0.06
                if di == 1:
                    pts = [(x1 + off, y0, zb), (x1 + off, y1, zb), (x1 + off, y1, wl), (x1 + off, y0, wl)]
                elif di == -1:
                    pts = [(x0 - off, y1, zb), (x0 - off, y0, zb), (x0 - off, y0, wl), (x0 - off, y1, wl)]
                elif dj == 1:
                    pts = [(x1, y1 + off, zb), (x0, y1 + off, zb), (x0, y1 + off, wl), (x1, y1 + off, wl)]
                else:
                    pts = [(x0, y0 - off, zb), (x1, y0 - off, zb), (x1, y0 - off, wl), (x0, y0 - off, wl)]
                wf.quad(pts, fmat)
    river = new_object("river_main", _finish_no_recalc(mb, "MESH_river_main"), col)
    fall = new_object("waterfall_main", _finish_no_recalc(wf, "MESH_waterfall_main"), col)
    for o in (river, fall):
        o["pv_id"] = o.name
        o["pv_permanent"] = True
        o["pv_locked"] = True
    return river, fall


# ───────────────────────── objets permanents ─────────────────────────
def add_nature(item, col):
    mesh = models.nature_mesh(item["type"], item["variant"])
    obj = new_object(item["id"], mesh, col, loc=item["pos"], rot_z=item.get("rot", 0), scale=item.get("scale", 1))
    _tag(obj, item, "nature")
    return obj


def add_building(item, col):
    main, parts = models.building_meshes(item["type"])
    obj = new_object(item["id"], main, col, loc=item["pos"], rot_z=item.get("rot", 0), scale=item.get("scale", 1))
    _tag(obj, item, "building")
    for pname, (pmesh, ploc) in parts.items():
        p = new_object(f"{item['id']}__{pname}", pmesh, col, loc=ploc, parent=obj)
        p["pv_id"] = item["id"]
        p["pv_part"] = pname
    return obj


def add_mofu(mofu, col):
    return models.build_mofu(mofu, col)


def _tag(obj, item, cat):
    obj["pv_id"] = item["id"]
    obj["pv_type"] = item["type"]
    obj["pv_cat"] = cat
    obj["pv_added_in"] = item.get("added_in", "")
    obj["pv_permanent"] = True


# ───────────────────────── lumière, caméra, rendu ─────────────────────────
def setup_lighting(scene, col, cfg):
    lc = cfg["lighting"]
    sun_data = bpy.data.lights.get("PV_SUN") or bpy.data.lights.new("PV_SUN", "SUN")
    sun_data.energy = lc["sun_strength"]
    sun_data.color = lc["sun_color"]
    sun_data.angle = R(lc["sun_angle_deg"])
    sun = new_object("PV_SUN", sun_data, col)
    sun.rotation_euler = [R(a) for a in lc["sun_rotation_deg"]]
    world = bpy.data.worlds.get("PV_WORLD") or bpy.data.worlds.new("PV_WORLD")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*lc["ambient_color"], 1.0)
    bg.inputs["Strength"].default_value = lc["ambient_strength"]
    scene.world = world


def make_camera_rig(name, col, ref):
    pivot = bpy.data.objects.new(f"{name}_PIVOT", None)
    col.objects.link(pivot)
    pivot.location = ref["target"]
    pivot.rotation_euler = (R(ref["tilt_deg"]), 0, R(ref["yaw_deg"]))
    cam_data = bpy.data.cameras.new(name)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ref["ortho_scale"]
    cam_data.clip_start = 0.1
    cam_data.clip_end = 500
    cam = bpy.data.objects.new(name, cam_data)
    col.objects.link(cam)
    cam.parent = pivot
    cam.location = (0, 0, ref["distance"])
    return pivot, cam


def setup_render(scene, cfg):
    rc = cfg["render"]
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.resolution_x, scene.render.resolution_y = rc["res_internal"]
    scene.render.resolution_percentage = 100
    scene.render.fps = rc["fps"]
    scene.cycles.samples = rc["samples"]
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = rc["adaptive_threshold"]
    scene.cycles.use_denoising = rc["denoise"]
    scene.cycles.filter_width = rc["pixel_filter"]
    b = rc["bounces"]
    scene.cycles.max_bounces = b["max"]
    scene.cycles.diffuse_bounces = b["diffuse"]
    scene.cycles.glossy_bounces = b["glossy"]
    scene.cycles.transmission_bounces = b["transmission"]
    scene.cycles.transparent_max_bounces = b["transparent"]
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.render.film_transparent = rc["film_transparent"]
    scene.view_settings.view_transform = rc["view_transform"]
    scene.view_settings.look = rc["look"]
    scene.view_settings.exposure = rc["exposure"]
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.use_persistent_data = True


def build_world(state, grid, cfg, camref):
    """Scène complète depuis zéro (fichier vide) — utilisé par create_world et la reconstruction."""
    scene = bpy.context.scene
    scene.name = "PIXELVIL"
    root = get_collection("PV_WORLD")
    c_ter = get_collection("PV_TERRAIN", root)
    c_wat = get_collection("PV_WATER", root)
    c_nat = get_collection("PV_NATURE", root)
    c_bld = get_collection("PV_BUILDINGS", root)
    c_mof = get_collection("PV_MOFUS")
    c_sys = get_collection("PV_SYSTEM")
    build_terrain(grid, c_ter)
    build_water(grid, c_wat)
    for it in state["permanent"]["nature"]:
        add_nature(it, c_nat)
    for it in state["permanent"]["buildings"]:
        add_building(it, c_bld)
    for m in state["mofus"]:
        add_mofu(m, c_mof)
    setup_lighting(scene, c_sys, cfg)
    pivot, cam = make_camera_rig("CAM_ISO_MAIN", c_sys, camref)
    scene.camera = cam
    setup_render(scene, cfg)
    scene["pv_world_version"] = state["version"]
    return scene

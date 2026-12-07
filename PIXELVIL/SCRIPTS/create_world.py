"""CRÉATION UNIQUE DU VILLAGE PIXELVIL (épisode 0 / genèse).

Usage :  /opt/pixelvil-venv/bin/python SCRIPTS/create_world.py
Refuse de s'exécuter si WORLD/village_state.json existe déjà : le village
n'est JAMAIS recréé. (Reconstruction à l'identique : SCRIPTS/rebuild_world.py)
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pvlib import paths, world, state as st, bl          # noqa: E402
from pvlib.palette import palette_fingerprint              # noqa: E402

GENESIS_DATE = "2026-12-03"

BUILDINGS = [
    {"id": "bld_0001", "type": "abandoned_house", "name": "La maison abandonnée",
     "pos": [8.5, 9.5, 0.0], "rot": 0, "status": "abandonnée", "added_in": "EP001",
     "notes": "Découverte par Champi dans l'EP001. Porte = sous-objet 'door' (charnière à gauche)."},
]
SITES = [
    {"id": "site_A", "label": "Terrain à côté de la maison", "center": [2.0, 12.0], "rot": 0,
     "size": [6.4, 6.4], "candidate": "bakery", "status": "libre"},
    {"id": "site_B", "label": "Grand terrain de la prairie", "center": [14.0, 6.5], "rot": 0,
     "size": [8.0, 7.2], "candidate": "grand_house", "status": "libre"},
    {"id": "site_C", "label": "Berge de la rivière", "center": None, "rot": None,
     "size": [5.4, 5.6], "candidate": "watermill", "status": "libre"},
]
FOUNDERS = [
    ("Champi", "champignon", 0, "aucun", "curieux et courageux, toujours le premier à explorer", (8.5, 6.0)),
    ("Feuillette", "feuille", 0, "fleur", "douce et rêveuse, adore les fleurs", (7.1, 5.4)),
    ("Galet", "caillou", 0, "aucun", "calme et solide, lent mais toujours fiable", (9.9, 5.4)),
    ("Braise", "flamme", 0, "echarpe", "survoltée, s'enthousiasme pour tout", (6.0, 6.5)),
    ("Plouf", "goutte", 0, "noeud", "farceur, ne quitte jamais la rivière très longtemps", (11.0, 6.4)),
]


def mill_site():
    """Moulin : sur la berge est de la rivière, roue (axe local +X) tournée vers l'eau."""
    p = (7.5, -4.5)
    a, b = (6.5, -2.5), (8.5, -6.5)
    d = (b[0] - a[0], b[1] - a[1])
    ln = math.hypot(*d)
    n = (-d[1] / ln, d[0] / ln)
    if n[0] < 0:
        n = (-n[0], -n[1])
    c = (p[0] + n[0] * 4.0, p[1] + n[1] * 4.0)
    rot = math.degrees(math.atan2(-n[1], -n[0]))
    return [round(c[0], 2), round(c[1], 2)], round(rot, 1)


def rect_cells(center, size, rot_deg, margin=0.0):
    cx, cy = center
    a = math.radians(rot_deg or 0)
    hw, hd = size[0] / 2 + margin, size[1] / 2 + margin
    out = []
    for j in range(world.N):
        for i in range(world.N):
            x, y = world.cell_center(i, j)
            dx, dy = x - cx, y - cy
            lx = dx * math.cos(-a) - dy * math.sin(-a)
            ly = dx * math.sin(-a) + dy * math.cos(-a)
            if abs(lx) <= hw and abs(ly) <= hd:
                out.append((i, j))
    return out


def place_nature(grid, blocked):
    rng = random.Random(2026)
    S, H = grid["surface"], grid["heights"]
    items = []
    trees = []

    def edge_ok(i, j, m=1):
        for dj in range(-m, m + 1):
            for di in range(-m, m + 1):
                a, b = i + di, j + dj
                if not (0 <= a < world.N and 0 <= b < world.N) or H[b][a] is None:
                    return False
        return True

    cells = [(i, j) for j in range(world.N) for i in range(world.N) if H[j][i] is not None]
    rng.shuffle(cells)
    village_c = (8.0, 6.5)

    def add(kind, i, j, var, jitter=0.0, rot=None, scale=1.0):
        x, y = world.cell_center(i, j)
        x += rng.uniform(-jitter, jitter)
        y += rng.uniform(-jitter, jitter)
        z = H[j][i]
        items.append({"type": kind, "variant": var, "pos": [round(x, 2), round(y, 2), z],
                      "rot": rot if rot is not None else rng.choice([0, 90, 180, 270]),
                      "scale": round(scale, 2)})

    for i, j in cells:
        s = S[j][i]
        if s in ("W", "S", "D") or (i, j) in blocked or not edge_ok(i, j, 1):
            continue
        x, y = world.cell_center(i, j)
        if world.poly_dist((x, y), grid["river_polyline"]) < 2.7:
            continue
        if math.hypot(x - village_c[0], y - village_c[1]) < 9.5:
            continue
        p = 0.12
        if x + y < -3:
            p = 0.5
        if y - x > 14:
            p = 0.4
        if rng.random() > p:
            continue
        if any(math.hypot(x - tx, y - ty) < 1.9 for tx, ty in trees):
            continue
        trees.append((x, y))
        kind = "pine" if (y - x > 10 or H[j][i] >= 1.0 or rng.random() < 0.42) else "oak"
        add(kind, i, j, rng.randrange(3), rot=rng.choice([0, 90, 180, 270]),
            scale=round(rng.uniform(0.85, 1.2) * 20) / 20)

    def scatter(kind, count, cond, nvar, jitter=0.25, spacing=1.2, scale=(0.9, 1.1)):
        placed = []
        for i, j in cells:
            if len(placed) >= count:
                break
            x, y = world.cell_center(i, j)
            if (i, j) in blocked or not cond(i, j, x, y):
                continue
            if any(math.hypot(x - tx, y - ty) < 1.3 for tx, ty in trees):
                continue
            if any(math.hypot(x - px, y - py) < spacing for px, py in placed):
                continue
            placed.append((x, y))
            add(kind, i, j, rng.randrange(nvar), jitter=jitter, scale=rng.uniform(*scale))
        rng.shuffle(cells)

    land = lambda i, j: S[j][i] not in ("W", "D") and edge_ok(i, j, 1)
    rd = lambda x, y: world.poly_dist((x, y), grid["river_polyline"])
    vd = lambda x, y: math.hypot(x - village_c[0], y - village_c[1])
    scatter("rock", 16, lambda i, j, x, y: land(i, j) and S[j][i] != "S" and vd(x, y) > 7, 4, spacing=3)
    scatter("bush", 30, lambda i, j, x, y: land(i, j) and S[j][i] != "S" and vd(x, y) > 6.5 and rd(x, y) > 2.6, 4, spacing=2)
    scatter("flowers", 24, lambda i, j, x, y: land(i, j) and S[j][i] != "S" and rd(x, y) > 2.6 and vd(x, y) > 3.2, 4, spacing=2.5)
    scatter("grass", 60, lambda i, j, x, y: land(i, j) and S[j][i] != "S" and rd(x, y) > 2.6 and vd(x, y) > 3.5, 3, spacing=1.6)
    scatter("reeds", 14, lambda i, j, x, y: S[j][i] == "S" and edge_ok(i, j, 1) and vd(x, y) > 4, 3, jitter=0.2, spacing=2.2)
    scatter("shrooms", 12, lambda i, j, x, y: land(i, j) and x + y < -4 and rd(x, y) > 2.6, 3, spacing=2.5)
    scatter("log", 3, lambda i, j, x, y: land(i, j) and x + y < -6 and rd(x, y) > 3, 1, spacing=6, jitter=0)
    scatter("stump", 4, lambda i, j, x, y: land(i, j) and rd(x, y) > 3 and 10 < vd(x, y) < 15, 1, spacing=5, jitter=0)
    order = ["pine", "oak", "rock", "bush", "flowers", "grass", "reeds", "shrooms", "log", "stump"]
    items.sort(key=lambda it: (order.index(it["type"]), it["pos"][1], it["pos"][0]))
    for k, it in enumerate(items, 1):
        it["id"] = f"nat_{k:04d}"
        it["added_in"] = "EP001"
        it["scale"] = round(it["scale"], 2)
    return [dict(id=it["id"], **{k: v for k, v in it.items() if k != "id"}) for it in items]


def main():
    if paths.VILLAGE_STATE.exists() or paths.VILLAGE_BLEND.exists():
        sys.exit("REFUS : le village existe déjà. Il ne doit jamais être recréé. "
                 "Utiliser add_building.py / add_character.py, ou rebuild_world.py pour reconstruire à l'identique.")
    cfg = st.load_json(paths.PROJECT_CONFIG)
    camref = st.load_json(paths.CAMERA_REF)
    grid = world.generate_terrain_grid(seed=7)

    c, rot = mill_site()
    SITES[2]["center"], SITES[2]["rot"] = c, rot
    blocked = set()
    footprints = [(b["pos"][:2], (4.4, 4.4), 0, 1.6) for b in BUILDINGS]
    footprints += [(s["center"], s["size"], s["rot"], 0.8) for s in SITES]
    for center, size, r, margin in footprints:
        cells = rect_cells(center, size, r, margin)
        for (i, j) in rect_cells(center, size, r, 0):
            hgt = grid["heights"][j][i]
            assert hgt is not None, f"Emprise hors de l'île : {center}"
        blocked.update(cells)
    for s in SITES[:2]:
        for (i, j) in rect_cells(s["center"], s["size"], s["rot"]):
            assert grid["surface"][j][i] not in ("W",), f"{s['id']} sur l'eau"

    nature = place_nature(grid, blocked)
    mofus = []
    for k, (name, sp, var, acc, perso, (x, y)) in enumerate(FOUNDERS, 1):
        z = world.height_at(grid, x, y)
        mofus.append({"id": f"mofu_{k:04d}", "name": name, "owner": None, "role": "fondateur",
                      "species": sp, "appearance": {"color_variant": var, "accessory": acc},
                      "personality": perso, "home": [x, y, z], "facing_deg": 45,
                      "added_in": "EP001", "joined_at": GENESIS_DATE,
                      "source": "personnage officiel (fondateur)"})
    state = {
        "schema_version": 1,
        "world_id": "pixelvil",
        "version": 1,
        "last_validated_episode": None,
        "updated_at": st.now_iso(),
        "terrain": {"file": "WORLD/terrain_grid.json", "seed": 7, "size": world.N,
                    "origin": [world.ORIGIN, world.ORIGIN], "locked": True},
        "river": {"id": "river_main", "polyline": world.RIVER_POLY, "pond": [list(world.POND[0]), world.POND[1]],
                  "water_level": world.WATER_LEVEL, "waterfall": "waterfall_main", "locked": True},
        "permanent": {"buildings": BUILDINGS, "nature": nature, "props": [],
                      "paths": [{"id": "path_0001", "name": "Chemin de la maison à la rivière",
                                 "polyline": world.PATHS[0], "added_in": "EP001"}]},
        "sites": SITES,
        "mofus": mofus,
        "pending_vote": None,
        "episodes": [],
    }
    st.save_json(paths.TERRAIN_GRID, grid)
    st.save_json(paths.VILLAGE_STATE, state)

    bl.empty_scene()
    world.build_world(state, grid, cfg, camref)
    bl.save_blend(paths.VILLAGE_BLEND)
    st.snapshot(state, "EP000_genesis")
    print(f"OK : {len(nature)} éléments de nature, {len(mofus)} Mofus, {len(BUILDINGS)} bâtiment(s).")
    print("Sites :", [(s['id'], s['center'], s['rot']) for s in SITES])


if __name__ == "__main__":
    main()

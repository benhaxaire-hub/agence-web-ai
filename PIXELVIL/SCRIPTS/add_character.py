"""ABONNÉS -> MOFUS. Import CSV, sans doublon, avec placement automatique.

Usage :
  python SCRIPTS/add_character.py --episode EP002 --csv CONFIG/abonnes_EP002.csv
  python SCRIPTS/add_character.py --episode EP002 --csv ... --dry-run     # simulation
  python SCRIPTS/add_character.py --episode EP002 --anonymous 6           # abonnés sans pseudo connu

Mode --anonymous N : crée N Mofus « Abonné n°k » (k continue la numérotation existante),
owner = null (pseudo inconnu), apparence dérivée de façon stable du numéro. Renommage
ultérieur possible = changement autorisé ('change') dans l'épisode concerné.

CSV (UTF-8, séparateur virgule) : pseudo,date_abonnement[,espece]
  - espece facultative : champignon | feuille | caillou | flamme | goutte
  - sinon espèce, couleur et accessoire sont dérivés du pseudo (stable : même pseudo -> même Mofu).
Données : pseudonymes publics uniquement. Aucun accès automatique aux abonnés TikTok n'est supposé :
le fichier est fourni à la main (ou plus tard par une API officielle autorisée -> même format).
"""
import argparse
import csv
import math
import sys
import unicodedata
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pvlib import paths, state as st, world, safety            # noqa: E402
from pvlib.models import SPECIES, ACCESSORIES, BUILDINGS       # noqa: E402

VILLAGE_CENTER = (8.0, 6.0)


def norm_pseudo(p):
    p = unicodedata.normalize("NFKC", p).strip().lstrip("@").casefold()
    return p


def occupied(state):
    pts = []
    for b in state["permanent"]["buildings"]:
        ko = BUILDINGS.get(b["type"], {}).get("keepout")      # emprise décentrée (ex. champ de l'EP003)
        if ko:
            c, s_ = math.cos(math.radians(b.get("rot", 0))), math.sin(math.radians(b.get("rot", 0)))
            dx, dy = ko["center"]
            pts.append((b["pos"][0] + c * dx - s_ * dy, b["pos"][1] + s_ * dx + c * dy, max(3.6, ko["radius"])))
        else:
            pts.append((b["pos"][0], b["pos"][1], 3.6))
    for s in state["sites"]:
        pts.append((s["center"][0], s["center"][1], max(s["size"]) / 2 + 0.8))
    for nt in state["permanent"]["nature"]:
        if nt["type"] in ("pine", "oak", "rock", "bush", "log", "stump"):
            pts.append((nt["pos"][0], nt["pos"][1], 1.1))
    for m in state["mofus"]:
        pts.append((m["home"][0], m["home"][1], 0.9))
    return pts


def free_spot(state, grid):
    occ = occupied(state)
    for k in range(4000):                                  # spirale de Fermat autour du village
        r = 0.75 * math.sqrt(k)
        a = k * 2.39996
        x = round(VILLAGE_CENTER[0] + r * math.cos(a), 2)
        y = round(VILLAGE_CENTER[1] + r * math.sin(a), 2)
        s = world.cell_surface(grid, x, y)
        if s is None or s in ("W", "S", "D"):
            continue
        if world.height_at(grid, x, y) != 0.0:
            continue
        if all(math.hypot(x - ox, y - oy) >= rr for ox, oy, rr in occ):
            return x, y
    raise SystemExit("Plus de place libre : prévoir un agrandissement du village (événement narratif).")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--csv")
    src.add_argument("--anonymous", type=int, help="nombre d'abonnés au pseudo inconnu")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    state = st.load_state()
    grid = st.load_json(paths.TERRAIN_GRID)
    known = {norm_pseudo(m["owner"]) for m in state["mofus"] if m.get("owner")}
    new = []
    if a.anonymous:
        k0 = sum(1 for m in state["mofus"] if m.get("anonymous_index"))
        for i in range(k0 + 1, k0 + a.anonymous + 1):
            h = zlib.crc32(f"pixelvil-abonne-{i}".encode())
            n = 1 + max(int(m["id"].split("_")[1]) for m in state["mofus"])
            x, y = free_spot(state, grid)
            m = {"id": f"mofu_{n:04d}", "name": f"Abonné n°{i}", "owner": None, "anonymous_index": i,
                 "role": "habitant", "species": SPECIES[h % len(SPECIES)],
                 "appearance": {"color_variant": (h >> 8) % 5, "accessory": ACCESSORIES[(h >> 16) % 4]},
                 "personality": None, "home": [x, y, 0.0], "facing_deg": 45, "added_in": a.episode,
                 "joined_at": None, "source": f"abonné n°{i} (pseudo non communiqué, {a.episode})"}
            state["mofus"].append(m)
            new.append(m)
            print(f"+ {m['id']} {m['name']} ({m['species']}) en ({x}, {y})")
    rows = []
    if a.csv:
        with open(a.csv, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    if rows:
        for row in rows:
            pseudo = (row.get("pseudo") or "").strip()
            if not pseudo:
                continue
            key = norm_pseudo(pseudo)
            if key in known:
                print(f"doublon ignoré : {pseudo}")
                continue
            known.add(key)
            h = zlib.crc32(key.encode())
            sp = (row.get("espece") or "").strip().lower() or SPECIES[h % len(SPECIES)]
            if sp not in SPECIES:
                sys.exit(f"Espèce inconnue pour {pseudo} : {sp}")
            n = 1 + max(int(m["id"].split("_")[1]) for m in state["mofus"])
            x, y = free_spot(state, grid)
            m = {"id": f"mofu_{n:04d}", "name": pseudo, "owner": pseudo, "role": "habitant",
                 "species": sp, "appearance": {"color_variant": (h >> 8) % 5, "accessory": ACCESSORIES[(h >> 16) % 4]},
                 "personality": None, "home": [x, y, 0.0], "facing_deg": 45, "added_in": a.episode,
                 "joined_at": (row.get("date_abonnement") or "").strip() or None,
                 "source": f"import CSV {Path(a.csv).name}"}
            state["mofus"].append(m)
            new.append(m)
            print(f"+ {m['id']} {pseudo} ({sp}) en ({x}, {y})")
    if a.dry_run or not new:
        print(f"{len(new)} nouveau(x) Mofu(s) — {'simulation, rien enregistré' if a.dry_run else 'rien à faire'}")
        return
    import bpy                                                   # noqa: F401
    from pvlib import bl
    from pvlib.builder import get_collection
    blend_b, state_b = safety.backup(f"before_{a.episode}_mofus")
    bl.open_blend(paths.VILLAGE_BLEND)
    col = get_collection("PV_MOFUS")
    for m in new:
        world.add_mofu(m, col)
    bl.save_blend(paths.VILLAGE_BLEND)
    state["version"] += 1
    state["updated_at"] = st.now_iso()
    st.save_json(paths.VILLAGE_STATE, state)
    ok, out = safety.validate(against=state_b)
    if not ok:
        safety.restore(blend_b, state_b)
        sys.exit("CONTINUITÉ ROMPUE -> retour arrière.\n" + out)
    print(f"OK : {len(new)} Mofu(s) ajouté(s).")


if __name__ == "__main__":
    main()

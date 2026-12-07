"""AJOUTER UN BÂTIMENT au village officiel (sans rien reconstruire).

Usage :
  python SCRIPTS/add_building.py --episode EP002 --type bakery --site site_A \
         --name "La boulangerie de Pixelvil" --reason "Commentaire gagnant EP001 : '1 la boulangerie !' (1 234 likes)"

Types disponibles : voir pvlib/models.py > BUILDINGS (abandoned_house, bakery, grand_house, watermill).
Étapes : contrôle -> sauvegarde -> ajout de l'objet seul -> mise à jour de l'état ->
contrôle de continuité (aucun autre élément modifié) -> sinon RETOUR ARRIÈRE automatique.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy                                                           # noqa: E402
from pvlib import paths, bl, state as st, world, models, safety      # noqa: E402
from pvlib.builder import get_collection                             # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    ap.add_argument("--type", required=True, choices=sorted(models.BUILDINGS))
    ap.add_argument("--site", help="identifiant de terrain réservé (site_A...)")
    ap.add_argument("--pos", nargs=2, type=float, help="x y si pas de site")
    ap.add_argument("--rot", type=float, default=0.0)
    ap.add_argument("--name", required=True)
    ap.add_argument("--reason", required=True)
    ap.add_argument("--status", default="construit",
                    help="ex. 'en chantier (étape 1)' pour un bâtiment pas encore terminé")
    a = ap.parse_args()

    ok, out = safety.validate()
    if not ok:
        sys.exit("Village officiel NON conforme avant modification — corriger d'abord :\n" + out)
    state = st.load_state()
    grid = st.load_json(paths.TERRAIN_GRID)
    if a.site:
        site = next(s for s in state["sites"] if s["id"] == a.site)
        if site["status"] != "libre":
            sys.exit(f"{a.site} n'est pas libre ({site['status']}).")
        x, y = site["center"]
        rot = site["rot"]
    else:
        x, y = a.pos
        rot = a.rot
        site = None
    z = world.height_at(grid, x, y) or 0.0
    n = 1 + max([int(b["id"].split("_")[1]) for b in state["permanent"]["buildings"]] + [0])
    item = {"id": f"bld_{n:04d}", "type": a.type, "name": a.name, "pos": [x, y, max(z, 0.0)], "rot": rot,
            "status": a.status, "added_in": a.episode, "reason": a.reason}
    blend_b, state_b = safety.backup(f"before_{a.episode}_{item['id']}")

    bl.open_blend(paths.VILLAGE_BLEND)
    world.add_building(item, get_collection("PV_BUILDINGS"))
    bl.save_blend(paths.VILLAGE_BLEND)
    state["permanent"]["buildings"].append(item)
    if site:
        site["status"] = f"construit ({item['id']})"
    state["version"] += 1
    state["updated_at"] = st.now_iso()
    st.save_json(paths.VILLAGE_STATE, state)

    ok, out = safety.validate(against=state_b)
    if not ok:
        safety.restore(blend_b, state_b)
        sys.exit("CONTINUITÉ ROMPUE -> retour arrière effectué.\n" + out)
    print(f"OK : {item['id']} ({a.type}) ajouté en ({x}, {y}). Sauvegarde : {blend_b.name}")


if __name__ == "__main__":
    main()

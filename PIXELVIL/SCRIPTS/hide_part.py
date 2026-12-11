"""MASQUER UNE PIÈCE d'un bâtiment du village officiel (sans la supprimer) + changer son statut.

Usage (EP006 : l'œuf a éclos, la coquille cassée bld_0009 prend sa place dans le nid) :
  python SCRIPTS/hide_part.py --episode EP006 --part bld_0008__egg \
         --status "éclos (EP006) : coquille cassée = bld_0009, bébé dragon = bld_0011" --reason "..."

La pièce reste dans village.blend (empreinte du maillage intacte), elle n'est simplement plus rendue.
Changement à déclarer dans episode.json > authorized_changes.change.
Étapes : contrôle -> sauvegarde -> masquage -> statut -> contrôle de continuité -> sinon RETOUR ARRIÈRE.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy                                                           # noqa: E402
from pvlib import paths, bl, state as st, safety                     # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    ap.add_argument("--part", required=True, help="nom de l'objet pièce, ex. bld_0008__egg")
    ap.add_argument("--status", required=True)
    ap.add_argument("--reason", required=True)
    a = ap.parse_args()

    ok, out = safety.validate()
    if not ok:
        sys.exit("Village officiel NON conforme avant modification — corriger d'abord :\n" + out)
    bid = a.part.split("__")[0]
    state = st.load_state()
    item = next((b for b in state["permanent"]["buildings"] if b["id"] == bid), None)
    if item is None:
        sys.exit(f"{bid} introuvable dans l'état.")
    blend_b, state_b = safety.backup(f"before_{a.episode}_hide_{a.part}")

    bl.open_blend(paths.VILLAGE_BLEND)
    o = bpy.data.objects.get(a.part)
    if o is None or o.get("pv_id") != bid:
        sys.exit(f"Pièce {a.part} introuvable dans village.blend (rien n'a été modifié).")
    o.hide_render = True
    o.hide_viewport = True
    bl.save_blend(paths.VILLAGE_BLEND)
    item.setdefault("hidden_parts", []).append(a.part.split("__")[1])
    item["status"] = a.status
    item.setdefault("history", []).append({"episode": a.episode, "change": f"pièce {a.part} masquée",
                                           "reason": a.reason})
    state["version"] += 1
    state["updated_at"] = st.now_iso()
    st.save_json(paths.VILLAGE_STATE, state)

    ok, out = safety.validate()
    if not ok:
        safety.restore(blend_b, state_b)
        sys.exit("CONTRÔLE ÉCHOUÉ -> retour arrière effectué.\n" + out)
    print(f"OK : {a.part} masquée, statut de {bid} = « {a.status} ». Sauvegarde : {blend_b.name}")


if __name__ == "__main__":
    main()

"""CONTRÔLE DE CONTINUITÉ DU MONDE PIXELVIL.

Usage :
  python SCRIPTS/validate_world.py                       # contrôle village.blend vs état + manifeste
  python SCRIPTS/validate_world.py --against HISTORY/states/state_after_EP001.json \
                                   --authorize-file EPISODES/EP002/episode.json
  python SCRIPTS/validate_world.py --write-manifest --episode EP001   # enregistre les empreintes (nouveaux éléments seulement)

Vérifie :
  1. chaque élément permanent de village_state.json existe dans village.blend, à la bonne place ;
  2. aucun objet permanent inconnu ;
  3. terrain, rivière, cascade : empreintes inchangées ;
  4. palette et matériaux existants inchangés ;
  5. maillages des modèles existants inchangés (proportions, géométrie) ;
  6. caméra isométrique principale identique à camera_reference.json ;
  7. (option) diff d'état : aucune suppression / déplacement / modification non autorisés.
Code retour 0 = OK, 1 = ÉCHEC (ne pas publier, restaurer la sauvegarde).
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy                                                     # noqa: E402
from pvlib import paths, bl, state as st                       # noqa: E402
from pvlib.palette import palette_fingerprint                  # noqa: E402

TOL = 1e-3


def collect():
    data = {"meshes": {}, "materials": {}}
    for o in bpy.data.objects:
        if o.type == "MESH" and (o.get("pv_permanent") or o.get("pv_part") or str(o.get("pv_id", "")).startswith("mofu_")):
            data["meshes"][o.data.name] = bl.mesh_fingerprint(o.data)
    for m in bpy.data.materials:
        if m.name.startswith("PV_"):
            data["materials"][m.name] = bl.material_fingerprint(m)
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", default=str(paths.VILLAGE_BLEND))
    ap.add_argument("--state", default=str(paths.VILLAGE_STATE))
    ap.add_argument("--against")
    ap.add_argument("--authorize-file")
    ap.add_argument("--write-manifest", action="store_true")
    ap.add_argument("--episode", default="")
    ap.add_argument("--report")
    a = ap.parse_args()

    state = st.load_json(Path(a.state))
    bl.open_blend(a.blend)
    errors, warnings = [], []
    objs = {o.name: o for o in bpy.data.objects}

    # 1. éléments permanents
    expected = st.all_items(state)
    for pid, it in expected.items():
        o = objs.get(pid)
        if o is None:
            errors.append(f"MANQUANT : {pid} ({it.get('type') or it.get('species')}) absent de village.blend")
            continue
        pos = it.get("pos") or it.get("home")
        if any(abs(p - q) > TOL for p, q in zip(o.location, pos)):
            errors.append(f"DÉPLACÉ : {pid} est en {tuple(round(v, 3) for v in o.location)} au lieu de {pos}")
        rz = it.get("rot", it.get("facing_deg", 0)) or 0
        if abs(((math.degrees(o.rotation_euler.z) - rz + 180) % 360) - 180) > 0.05:
            errors.append(f"TOURNÉ : {pid} rotation {math.degrees(o.rotation_euler.z):.2f}° au lieu de {rz}°")
        sc = it.get("scale", 1.0)
        if any(abs(s - sc) > TOL for s in o.scale):
            errors.append(f"ÉCHELLE : {pid} {tuple(o.scale)} au lieu de {sc}")
        if o.animation_data and o.animation_data.action:
            errors.append(f"ANIMATION dans le fichier officiel : {pid} (les animations vont dans EPISODES/)")
    # 2. objets permanents inconnus
    for name, o in objs.items():
        if o.get("pv_permanent") and o.get("pv_id") not in expected and o.get("pv_id") not in (
                "terrain_main", "river_main", "waterfall_main"):
            errors.append(f"INCONNU : objet permanent {name} absent de village_state.json")
        if name.startswith("EP") and "_SCENE" in name:
            errors.append(f"ÉLÉMENT D'ÉPISODE dans le fichier officiel : {name}")
    for c in bpy.data.collections:
        if c.name.startswith("EP") and "SCENE" in c.name:
            errors.append(f"COLLECTION D'ÉPISODE dans le fichier officiel : {c.name}")

    cur = collect()
    cur["terrain_grid_sha256"] = st.sha256_file(paths.TERRAIN_GRID)
    cur["palette"] = palette_fingerprint()
    cam = objs.get("CAM_ISO_MAIN")
    ref = st.load_json(paths.CAMERA_REF)
    if cam is None or cam.parent is None:
        errors.append("CAMÉRA : CAM_ISO_MAIN absente")
    else:
        piv = cam.parent
        okc = (all(abs(p - q) < TOL for p, q in zip(piv.location, ref["target"]))
               and abs(math.degrees(piv.rotation_euler.x) - ref["tilt_deg"]) < 0.01
               and abs(math.degrees(piv.rotation_euler.z) - ref["yaw_deg"]) < 0.01
               and abs(cam.data.ortho_scale - ref["ortho_scale"]) < TOL
               and abs(cam.location.z - ref["distance"]) < TOL and cam.data.type == ref["type"])
        if not okc:
            errors.append("CAMÉRA : CAM_ISO_MAIN ne correspond plus à camera_reference.json")

    # 3-5. empreintes vs manifeste
    manifest = st.load_json(paths.WORLD_MANIFEST) if paths.WORLD_MANIFEST.exists() else None
    if manifest:
        if manifest["terrain_grid_sha256"] != cur["terrain_grid_sha256"]:
            errors.append("TERRAIN : terrain_grid.json a été modifié")
        if manifest["palette"] != cur["palette"]:
            errors.append("PALETTE : palette.py a été modifiée (valeurs existantes)")
        for k in ("meshes", "materials"):
            for name, fp in manifest[k].items():
                if name not in cur[k]:
                    if k == "meshes":
                        errors.append(f"MODÈLE DISPARU : {name}")
                elif cur[k][name] != fp:
                    errors.append(f"{'MODÈLE' if k == 'meshes' else 'MATÉRIAU'} MODIFIÉ : {name}")
            new = sorted(set(cur[k]) - set(manifest[k]))
            if new and not a.write_manifest:
                warnings.append(f"Nouveaux {k} non encore enregistrés : {', '.join(new[:12])}"
                                + (" …" if len(new) > 12 else ""))
    elif not a.write_manifest:
        errors.append("MANIFESTE absent : lancer --write-manifest à la genèse")

    # 7. diff d'état
    diff = None
    if a.against:
        old = st.load_json(Path(a.against))
        diff = st.diff_states(old, state)
        auth = {"remove": [], "move": [], "change": []}
        if a.authorize_file:
            ep = st.load_json(Path(a.authorize_file))
            auth.update(ep.get("authorized_changes", {}))
        for k, lab in (("removed", "remove"), ("moved", "move"), ("changed", "change")):
            for pid in diff[k]:
                if pid not in auth[lab]:
                    errors.append(f"CHANGEMENT NON AUTORISÉ ({k}) : {pid}")

    if a.write_manifest and not errors:
        if manifest:   # fusion : on n'écrase jamais une empreinte existante
            for k in ("meshes", "materials"):
                for name, fp in cur[k].items():
                    manifest[k].setdefault(name, fp)
            manifest["history"].append({"episode": a.episode, "at": st.now_iso(),
                                        "meshes": len(manifest["meshes"]), "materials": len(manifest["materials"])})
        else:
            manifest = {"_doc": "Empreintes officielles du monde. Ne jamais modifier à la main.",
                        "world_id": "pixelvil", "terrain_grid_sha256": cur["terrain_grid_sha256"],
                        "palette": cur["palette"], "meshes": cur["meshes"], "materials": cur["materials"],
                        "history": [{"episode": a.episode, "at": st.now_iso(),
                                     "meshes": len(cur["meshes"]), "materials": len(cur["materials"])}]}
        manifest["village_blend_sha256"] = st.sha256_file(Path(a.blend))
        manifest["village_state_sha256"] = st.sha256_file(Path(a.state))
        manifest["last_episode"] = a.episode
        st.save_json(paths.WORLD_MANIFEST, manifest)

    res = {"ok": not errors, "errors": errors, "warnings": warnings, "diff": diff,
           "counts": {"items": len(expected), "meshes": len(cur["meshes"]), "materials": len(cur["materials"])}}
    if a.report:
        st.save_json(Path(a.report), res)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if not errors else 1)


if __name__ == "__main__":
    main()

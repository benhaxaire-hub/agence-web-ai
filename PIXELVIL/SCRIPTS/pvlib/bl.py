"""Utilitaires Blender : ouvrir/sauver, empreintes géométriques."""
import hashlib
import bpy


def open_blend(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))


def save_blend(path):
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, copy=False)


def empty_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mesh_fingerprint(mesh):
    """Empreinte stable d'un maillage : nb sommets/faces + coordonnées arrondies + matériaux."""
    h = hashlib.sha256()
    h.update(f"{len(mesh.vertices)}|{len(mesh.polygons)}|".encode())
    for v in mesh.vertices:
        h.update(("%.3f,%.3f,%.3f;" % tuple(v.co)).encode())
    for m in mesh.materials:
        h.update((m.name if m else "-").encode())
    return h.hexdigest()[:24]


def material_fingerprint(mat):
    if not mat.use_nodes:
        return "nonodes"
    h = hashlib.sha256()
    for n in sorted(mat.node_tree.nodes, key=lambda n: n.name):
        h.update(n.bl_idname.encode())
        for i in n.inputs:
            dv = getattr(i, "default_value", None)
            if dv is None:
                continue
            try:
                vals = tuple(round(float(x), 4) for x in dv)
            except TypeError:
                try:
                    vals = (round(float(dv), 4),)
                except (TypeError, ValueError):
                    continue
            h.update(f"{i.identifier}{vals}".encode())
    return h.hexdigest()[:24]


def permanent_objects():
    return {o.name: o for o in bpy.data.objects if o.get("pv_permanent")}

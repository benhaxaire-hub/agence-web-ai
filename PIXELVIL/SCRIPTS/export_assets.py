"""Exporte les modèles officiels en bibliothèques .blend (consultables dans Blender)
+ planches de référence (Mofus, palette). Les modèles restent DÉFINIS par pvlib/models.py.

Usage : python SCRIPTS/export_assets.py
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy                                                         # noqa: E402
from PIL import Image, ImageDraw                                   # noqa: E402
from pvlib import paths, bl, models, world, state as st            # noqa: E402
from pvlib.builder import new_object, get_collection               # noqa: E402
from pvlib.palette import PALETTE, SPECIES_VARIANTS                # noqa: E402


def lib(name, fill):
    bl.empty_scene()
    col = get_collection(name)
    fill(col)
    out = paths.ASSETS / name.split("_")[0] / f"{name.lower()}.blend"
    bl.save_blend(out)
    return out


def nature(col):
    x = 0
    for k in models.NATURE_KINDS:
        for v in range(3 if k in ("pine", "oak") else 4 if k in ("rock", "bush", "flowers") else 1):
            o = new_object(f"{k}_v{v}", models.nature_mesh(k, v), col, loc=(x, 0, 0))
            o.asset_mark()
            x += 3


def buildings(col):
    x = 0
    for t in models.BUILDINGS:
        it = {"id": t, "type": t, "pos": [x, 0, 0], "rot": 0}
        o = world.add_building(it, col)
        o.asset_mark()
        x += 9


def mofus(col):
    k = 0
    for sp in models.SPECIES:
        for v in range(5):
            m = {"id": f"{sp}_v{v}", "name": f"{sp} {v}", "species": sp, "home": [v * 1.0, k * 1.2, 0],
                 "facing_deg": 45, "appearance": {"color_variant": v, "accessory": "aucun"}}
            r = models.build_mofu(m, col)
            r.asset_mark()
        k += 1


def lineup():
    """Planche officielle : les 5 espèces (variante 0) face caméra."""
    bl.empty_scene()
    cfg = st.load_json(paths.PROJECT_CONFIG)
    col = get_collection("LINEUP")
    for i, sp in enumerate(models.SPECIES):
        m = {"id": f"m_{sp}", "name": sp, "species": sp, "home": [i * 0.9 - 1.8, -i * 0.0, 0],
             "facing_deg": 15, "appearance": {"color_variant": 0, "accessory": "aucun"}}
        models.build_mofu(m, col)
    sc = bpy.context.scene
    world.setup_lighting(sc, col, cfg)
    world.setup_render(sc, cfg)
    sc.render.resolution_x, sc.render.resolution_y = 640, 240
    piv, cam = world.make_camera_rig("CAM", col, {"target": [0, 0, 0.35], "tilt_deg": 72, "yaw_deg": 15,
                                                  "distance": 30, "ortho_scale": 5.0})
    sc.camera = cam
    p = paths.ASSETS / "MOFUS" / "mofus_lineup.png"
    sc.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (214, 238, 255, 255))
    bg.alpha_composite(im)
    bg.resize((im.width * 3, im.height * 3), Image.NEAREST).convert("RGB").save(p)


def palette_sheet():
    keys = list(PALETTE)
    cols = 8
    sw = 140
    rows = math.ceil(len(keys) / cols)
    im = Image.new("RGB", (cols * sw, rows * (sw + 30)), "white")
    d = ImageDraw.Draw(im)
    for i, k in enumerate(keys):
        x, y = (i % cols) * sw, (i // cols) * (sw + 30)
        d.rectangle([x + 6, y + 6, x + sw - 6, y + sw - 6], fill=PALETTE[k], outline="black")
        d.text((x + 8, y + sw - 2), f"{k}\n{PALETTE[k]}", fill="black")
    im.save(paths.ASSETS / "MATERIALS" / "palette_officielle.png")
    st.save_json(paths.ASSETS / "MATERIALS" / "palette_officielle.json",
                 {"_doc": "Copie lisible de pvlib/palette.py (source de vérité).", "palette": PALETTE,
                  "species_variants": SPECIES_VARIANTS})


if __name__ == "__main__":
    print(lib("NATURE_library", nature))
    print(lib("BUILDINGS_library", buildings))
    print(lib("MOFUS_library", mofus))
    lineup()
    palette_sheet()
    print("OK assets")

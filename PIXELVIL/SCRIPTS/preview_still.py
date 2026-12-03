"""Rendu d'aperçu (fixe) du village officiel, sans le modifier.

Usage : python SCRIPTS/preview_still.py <sortie.png> [cible_x cible_y ortho tilt yaw] [--file autre.blend --frame N]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy                                   # noqa: E402
from pvlib import paths, bl                  # noqa: E402

args = [a for a in sys.argv[1:]]
blend = paths.VILLAGE_BLEND
frame = 1
if "--file" in args:
    k = args.index("--file"); blend = Path(args[k + 1]); del args[k:k + 2]
if "--frame" in args:
    k = args.index("--frame"); frame = int(args[k + 1]); del args[k:k + 2]
out = args[0]
bl.open_blend(blend)
sc = bpy.context.scene
sc.frame_set(frame)
if len(args) >= 6:
    tx, ty, ortho, tilt, yaw = map(float, args[1:6])
    piv = sc.camera.parent
    piv.animation_data_clear() if piv.animation_data else None
    sc.camera.data.animation_data_clear() if sc.camera.data.animation_data else None
    piv.location = (tx, ty, 0)
    piv.rotation_euler = (math.radians(tilt), 0, math.radians(yaw))
    sc.camera.data.ortho_scale = ortho
sc.render.filepath = str(Path(out).resolve())
bpy.ops.render.render(write_still=True)
print("rendu ->", out)

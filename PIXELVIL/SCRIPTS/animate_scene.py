"""ANIMATION D'UN ÉPISODE (sur une copie du village officiel).

Usage : python SCRIPTS/animate_scene.py --episode EP001

1. contrôle de continuité du village officiel (validate_world) ;
2. ouvre WORLD/village.blend (lecture seule : jamais ré-enregistré ici) ;
3. crée la collection <EP>_SCENE (éléments temporaires) et la caméra d'épisode ;
4. exécute EPISODES/<EP>/choreography.py ;
5. exporte les pistes 2D (tracks.json) et les bruitages (sfx_events.json) ;
6. enregistre EPISODES/<EP>/<EP>_scene.blend.
"""
import argparse
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy                                                       # noqa: E402
from bpy_extras.object_utils import world_to_camera_view         # noqa: E402
from pvlib import paths, bl, state as st, world                  # noqa: E402
from pvlib.anim import Timeline, MofuAnim, CameraAnim, set_default_interp   # noqa: E402
from pvlib.builder import get_collection                          # noqa: E402


class Ctx:
    def __init__(self, ep, manifest, state, grid, scene, col, tl, cam):
        self.ep, self.manifest, self.state, self.grid = ep, manifest, state, grid
        self.scene, self.col, self.tl, self.cam = scene, col, tl, cam
        self.duration = manifest["duration_s"]
        self.events = []
        self.tracks = {}
        self._mofus = {}

    def ground(self, x, y):
        h = world.height_at(self.grid, x, y)
        return 0.0 if h is None else h

    def obj(self, name):
        return bpy.data.objects[name]

    def mofu(self, name):
        if name not in self._mofus:
            mid = next(mm["id"] for mm in self.state["mofus"] if mm["name"] == name)
            self._mofus[name] = MofuAnim(bpy.data.objects[mid], self.tl, self.ground, self.events,
                                         rng_seed=hash(name) % 1000)
        return self._mofus[name]

    def track(self, name, fn):
        self.tracks[name] = fn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    ap.add_argument("--skip-validate", action="store_true")
    a = ap.parse_args()
    ep = a.episode
    epdir = paths.episode_dir(ep)
    manifest = st.load_json(epdir / "episode.json")
    if not a.skip_validate:
        r = subprocess.run([sys.executable, str(HERE / "validate_world.py"), "--report",
                            str(epdir / "validate_before_animation.json")], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit("ÉCHEC du contrôle de continuité : voir " + str(epdir / "validate_before_animation.json"))
    state = st.load_state()
    grid = st.load_json(paths.TERRAIN_GRID)
    camref = st.load_json(paths.CAMERA_REF)

    bl.open_blend(paths.VILLAGE_BLEND)
    scene = bpy.context.scene
    fps = manifest["fps"]
    tl = Timeline(fps)
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = tl.f(manifest["duration_s"]) - 1
    set_default_interp("BEZIER")
    col = get_collection(f"{ep}_SCENE")
    pivot, cam = world.make_camera_rig(f"CAM_{ep}", col, camref)
    scene.camera = cam
    ctx = Ctx(ep, manifest, state, grid, scene, col, tl, CameraAnim(pivot, cam, tl))

    spec = importlib.util.spec_from_file_location("choreo", epdir / "choreography.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.run(ctx)
    ctx.cam.finalize()

    # pistes écran (0..1, origine en bas à gauche) pour bulles / étiquettes
    tracks = {k: [] for k in ctx.tracks}
    for f in range(scene.frame_start, scene.frame_end + 1):
        scene.frame_set(f)
        for k, fn in ctx.tracks.items():
            co = world_to_camera_view(scene, cam, fn())
            tracks[k].append([round(co.x, 4), round(co.y, 4), 1 if 0 <= co.x <= 1 and 0 <= co.y <= 1 else 0])
    st.save_json(epdir / "tracks.json", {"fps": fps, "frame_start": scene.frame_start, "tracks": tracks})
    ctx.events.sort(key=lambda e: e["t"])
    st.save_json(epdir / "sfx_events.json", {"episode": ep, "events": ctx.events})
    scene["pv_episode"] = ep
    out = epdir / f"{ep}_scene.blend"
    bl.save_blend(out)
    print(f"OK scène animée -> {out} ({scene.frame_end} images, {len(ctx.events)} bruitages)")


if __name__ == "__main__":
    main()

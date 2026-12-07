"""RENDU D'UN ÉPISODE (images PNG basse résolution, look pixel art).

Usage :
  python SCRIPTS/render_episode.py --episode EP001                 # toutes les images (reprend si interrompu)
  python SCRIPTS/render_episode.py --episode EP001 --times 1.5 20 33   # images-clés (secondes) -> tests/

  python SCRIPTS/render_episode.py --episode EP002 --hd            # rendu natif 1080x1920 (render_hd)

Sortie : RENDERS/<EP>/frames/0001.png ... (RGBA, fond transparent, 360x640)
         RENDERS/<EP>/frames_hd/0001.png ... avec --hd (réglages CONFIG render_hd)
Les images existantes sont conservées (reprise sans perte).
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy                                   # noqa: E402
from pvlib import paths, bl, state as st    # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    ap.add_argument("--times", nargs="*", type=float)
    ap.add_argument("--start", type=int)
    ap.add_argument("--end", type=int)
    ap.add_argument("--hd", action="store_true", help="rendu natif HD (CONFIG render_hd)")
    a = ap.parse_args()
    ep = a.episode
    bl.open_blend(paths.episode_dir(ep) / f"{ep}_scene.blend")
    sc = bpy.context.scene
    fps = sc.render.fps
    sub = "frames"
    if a.hd:
        hd = st.load_json(paths.PROJECT_CONFIG)["render_hd"]
        sc.render.resolution_x, sc.render.resolution_y = hd["resolution"]
        sc.render.resolution_percentage = 100
        sc.cycles.samples = hd["samples"]
        sub = hd["frames_dir"]
    out = paths.RENDERS / ep / (("tests_hd" if a.hd else "tests") if a.times else sub)
    out.mkdir(parents=True, exist_ok=True)
    frames = ([1 + int(round(t * fps)) for t in a.times] if a.times
              else list(range(a.start or sc.frame_start, (a.end or sc.frame_end) + 1)))
    t0 = time.time()
    done = 0
    for f in frames:
        name = f"t{(f - 1) / fps:06.2f}.png" if a.times else f"{f:04d}.png"
        p = out / name
        if p.exists() and not a.times:
            continue
        sc.frame_set(f)
        sc.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
        done += 1
        if done % 24 == 0:
            el = time.time() - t0
            print(f"[render] {f}/{frames[-1]}  {el / done:.2f}s/img", flush=True)
    print(f"OK {done} images rendues en {time.time() - t0:.0f}s -> {out}")


if __name__ == "__main__":
    main()

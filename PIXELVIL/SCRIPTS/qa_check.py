"""CONTRÔLE QUALITÉ AVANT PUBLICATION.

Usage : python SCRIPTS/qa_check.py --episode EP001
Verdict : PUBLIABLE seulement si TOUS les contrôles bloquants passent.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pvlib import paths, state as st, safety  # noqa: E402


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(p)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def loudness(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
    return i, tp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    a = ap.parse_args()
    ep = a.episode
    cfg = st.load_json(paths.PROJECT_CONFIG)["tiktok"]
    rep = st.load_json(paths.EXPORTS / ep / f"{ep}_edit_report.json")
    video = paths.ROOT / rep["output"]
    checks = []

    def chk(name, ok, detail, blocking=True):
        checks.append({"check": name, "ok": bool(ok), "detail": detail, "blocking": blocking})

    info = probe(video)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    au = [s for s in info["streams"] if s["codec_type"] == "audio"]
    dur = float(info["format"]["duration"])
    chk("Résolution 1080x1920", (v["width"], v["height"]) == (cfg["width"], cfg["height"]), f"{v['width']}x{v['height']}")
    chk("Format vertical 9:16", v["height"] * 9 == v["width"] * 16, f"{v['width']}:{v['height']}")
    chk(f"Durée {cfg['min_s']}–{cfg['max_s']} s", cfg["min_s"] <= dur <= cfg["max_s"], f"{dur:.2f} s")
    chk("Durée cible 75–80 s", cfg["target_s"][0] <= dur <= cfg["target_s"][1], f"{dur:.2f} s", blocking=False)
    chk("Codec H.264 yuv420p", v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p", f"{v['codec_name']} {v['pix_fmt']}")
    chk("Piste audio AAC 48 kHz", bool(au) and au[0]["codec_name"] == "aac" and au[0]["sample_rate"] == "48000",
        au[0]["codec_name"] + " " + au[0]["sample_rate"] if au else "absente")
    if au:
        ad = float(au[0].get("duration", dur))
        chk("Synchronisation (écart durée audio/vidéo < 0,1 s)", abs(ad - float(v.get("duration", dur))) < 0.1,
            f"audio {ad:.2f} s / vidéo {float(v.get('duration', dur)):.2f} s")
    i, tp = loudness(video)
    chk("Loudness -14 LUFS ±1", abs(i + 14) <= 1.0, f"{i:.1f} LUFS")
    chk("Crête vraie ≤ -1 dBTP", tp <= -1.0, f"{tp:.1f} dBTP")
    vc = st.load_json(paths.VOICE_CONFIG)["official_voice"]
    chk("Voix off officielle présente (VOICE_CONFIG.json)", rep.get("voice_id") == vc["voice_id"],
        f"{rep.get('voice')} / {rep.get('voice_provider')} / {rep.get('voice_id')}" if rep.get("voice") else "AUCUNE VOIX")
    srt = paths.EXPORTS / ep / f"PIXELVIL_{ep}_{rep['version']}.srt"
    chk("Sous-titres générés", srt.exists() and srt.stat().st_size > 100, srt.name)
    drift = rep.get("voice_drift_s") or []
    chk("Voix calée sur l'image (décalage max < 1,5 s)", not drift or max(drift) < 1.5,
        f"max {max(drift) if drift else 0:.2f} s", blocking=False)
    ok, out = safety.validate(report=paths.EXPORTS / ep / f"{ep}_validate.json")
    chk("Continuité du village (validate_world)", ok, "OK" if ok else out[-400:])
    prev = sorted((paths.HISTORY / "states").glob("state_after_*.json"))
    state = st.load_state()
    if prev:
        old = st.load_json(prev[-1])
        d = st.diff_states(old, state)
        chk("Bâtiments / Mofus précédents conservés", not d["removed"], f"supprimés : {d['removed']}")
    blocking_fail = [c for c in checks if not c["ok"] and c["blocking"]]
    verdict = "PUBLIABLE" if not blocking_fail else "NON PUBLIABLE"
    res = {"episode": ep, "video": rep["output"], "verdict": verdict, "checks": checks, "at": st.now_iso()}
    st.save_json(paths.EXPORTS / ep / f"{ep}_QA.json", res)
    for c in checks:
        print(f"[{'OK ' if c['ok'] else ('XX ' if c['blocking'] else '!! ')}] {c['check']} — {c['detail']}")
    print("VERDICT :", verdict)


if __name__ == "__main__":
    main()

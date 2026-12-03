"""NARRATION OFFICIELLE — ElevenLabs, voix « Nolan - Dynamic advertising » UNIQUEMENT.

Usage :
  python SCRIPTS/generate_voice.py --check                       # teste l'accès à la voix (quelques caractères)
  python SCRIPTS/generate_voice.py --episode EP001               # génère toutes les répliques (2 prises chacune)
  python SCRIPTS/generate_voice.py --episode EP001 --import AUDIO/VOICES/EP001/manual/narration.mp3
        # importe une narration générée à la main dans l'interface ElevenLabs (même voix)

Règles :
- l'identifiant de voix est lu dans VOICE_CONFIG.json et comparé à la valeur officielle ;
- AUCUN repli vers une autre voix : en cas d'erreur, le script s'arrête et explique quoi faire ;
- la clé API vient de la variable d'environnement ELEVENLABS_API_KEY (jamais écrite dans un fichier).

Sorties : AUDIO/VOICES/<EP>/Lxx_takeN.mp3 (+ .json d'alignement) et voice_selection.json
"""
import argparse
import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pvlib import paths, state as st  # noqa: E402

OFFICIAL_VOICE_ID = "xIS5V9lKfJu3LtLnlTVI"


class VoiceBlocked(SystemExit):
    pass


def cfg():
    c = st.load_json(paths.VOICE_CONFIG)
    if c["official_voice"]["voice_id"] != OFFICIAL_VOICE_ID:
        raise VoiceBlocked("REFUS : VOICE_CONFIG.json ne désigne plus la voix officielle Nolan. "
                           "Changement de voix interdit sans autorisation.")
    return c


def api(c, path, payload):
    key = os.environ.get(c["api_key_env"], "proxy-injected")
    req = urllib.request.Request(c["api_base"] + path, data=json.dumps(payload).encode(),
                                 headers={"xi-api-key": key, "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        msg = f"ElevenLabs HTTP {e.code} : {body[:400]}"
        if e.code == 402:
            msg += ("\n\nLa voix Nolan est une voix de la bibliothèque : l'API exige un forfait payant."
                    "\nAucune autre voix n'a été utilisée. Options : voir VOICE_CONFIG.json > access_status.")
        elif e.code in (401, 403):
            msg += f"\n\nVérifier la clé API (variable {c['api_key_env']}) et ses permissions (text_to_speech)."
        raise VoiceBlocked(msg)


def tts(c, text, prev_text=None, next_text=None):
    vid = c["official_voice"]["voice_id"]
    g = c["generation"]
    payload = {"text": text, "model_id": c["model"]["model_id"], "voice_settings": c["voice_settings"],
               "language_code": g.get("language_code", "fr")}
    if prev_text:
        payload["previous_text"] = prev_text
    if next_text:
        payload["next_text"] = next_text
    return api(c, f"/v1/text-to-speech/{vid}/with-timestamps?output_format={g['output_format']}", payload)


def words_from_alignment(al, offset=0.0):
    """Regroupe l'alignement caractère par caractère en mots horodatés."""
    words, cur, t0, t1 = [], "", None, None
    for ch, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                words.append({"w": cur, "t0": round(t0 + offset, 3), "t1": round(t1 + offset, 3)})
            cur, t0 = "", None
            continue
        if t0 is None:
            t0 = a
        cur += ch
        t1 = b
    if cur:
        words.append({"w": cur, "t0": round(t0 + offset, 3), "t1": round(t1 + offset, 3)})
    return merge_punct(words)


def merge_punct(words):
    out = []
    for w in words:
        if out and re.fullmatch(r"[!?:;…»]+|\.\.\.", w["w"]):
            out[-1]["w"] += " " + w["w"]          # espace fine insécable (typographie française)
            out[-1]["t1"] = w["t1"]
        else:
            out.append(dict(w))
    return out


def duration(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def slots(lines, total):
    out = []
    for k, ln in enumerate(lines):
        nxt = lines[k + 1]["cue"] if k + 1 < len(lines) else total - 2.0
        out.append(nxt - ln["cue"] - 0.25)
    return out


def generate(ep, takes):
    c = cfg()
    m = st.load_json(paths.episode_dir(ep) / "episode.json")
    lines = m["voice_lines"]
    outdir = paths.AUDIO / "VOICES" / ep
    outdir.mkdir(parents=True, exist_ok=True)
    sl = slots(lines, m["duration_s"])
    sel = {"episode": ep, "voice": c["official_voice"], "model": c["model"]["model_id"],
           "voice_settings": c["voice_settings"], "mode": "api", "lines": []}
    for k, ln in enumerate(lines):
        prev_t = lines[k - 1]["text"] if k else None
        next_t = lines[k + 1]["text"] if k + 1 < len(lines) else None
        cands = []
        for n in range(1, takes + 1):
            res = tts(c, ln["text"], prev_t, next_t)
            mp3 = outdir / f"{ln['id']}_take{n}.mp3"
            mp3.write_bytes(base64.b64decode(res["audio_base64"]))
            al = res.get("alignment") or res.get("normalized_alignment")
            st.save_json(outdir / f"{ln['id']}_take{n}.json", {"alignment": al})
            d = duration(mp3)
            cands.append({"file": mp3.name, "duration": round(d, 3), "words": words_from_alignment(al)})
            print(f"{ln['id']} prise {n} : {d:.2f}s (créneau {sl[k]:.2f}s)")
        fit = [x for x in cands if x["duration"] <= sl[k]]
        best = max(fit, key=lambda x: x["duration"]) if fit else min(cands, key=lambda x: x["duration"])
        sel["lines"].append({"id": ln["id"], "text": ln["text"], "cue": ln["cue"], "slot": round(sl[k], 2),
                             "chosen": best["file"], "duration": best["duration"], "words": best["words"],
                             "takes": [{"file": x["file"], "duration": x["duration"]} for x in cands]})
    st.save_json(outdir / "voice_selection.json", sel)
    print("OK voix ->", outdir / "voice_selection.json")


def import_manual(ep, src):
    """Narration complète générée à la main : découpage aux silences, une réplique par segment."""
    c = cfg()
    m = st.load_json(paths.episode_dir(ep) / "episode.json")
    lines = m["voice_lines"]
    outdir = paths.AUDIO / "VOICES" / ep
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", "silencedetect=n=-38dB:d=0.35", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    total = duration(src)
    gaps = sorted(zip(starts, ends), key=lambda g: g[1] - g[0], reverse=True)[: len(lines) - 1]
    gaps.sort()
    bounds, t = [], (ends[0] if starts and starts[0] < 0.05 else 0.0)
    for s, e in gaps:
        bounds.append((t, s))
        t = e
    bounds.append((t, total))
    if len(bounds) != len(lines):
        raise SystemExit(f"Découpage impossible : {len(bounds)} segments trouvés pour {len(lines)} répliques. "
                         "Laisser une pause nette (~0,5 s) entre chaque réplique dans l'enregistrement.")
    sel = {"episode": ep, "voice": c["official_voice"], "mode": "import_manuel", "source": str(src), "lines": []}
    for ln, (a, b) in zip(lines, bounds):
        out = outdir / f"{ln['id']}_manual.wav"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-ss", f"{max(0, a - 0.05):.3f}",
                        "-to", f"{b + 0.08:.3f}", str(out)], check=True)
        d = duration(out)
        toks = ln["text"].split()
        weights = [len(w) + 1 for w in toks]
        tot = sum(weights)
        acc, words = 0.0, []
        for w, wt in zip(toks, weights):
            words.append({"w": w, "t0": round(d * acc / tot, 3), "t1": round(d * (acc + wt) / tot, 3)})
            acc += wt
        sel["lines"].append({"id": ln["id"], "text": ln["text"], "cue": ln["cue"], "chosen": out.name,
                             "duration": round(d, 3), "words": merge_punct(words), "timing": "proportionnel (import manuel)"})
    st.save_json(outdir / "voice_selection.json", sel)
    print("OK import ->", outdir / "voice_selection.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--takes", type=int)
    ap.add_argument("--import", dest="imp")
    a = ap.parse_args()
    c = cfg()
    if a.check:
        res = tts(c, "Bienvenue à Pixelvil !")
        print("ACCÈS OK : la voix Nolan répond.", len(res.get("audio_base64", "")), "octets base64")
        return
    if a.imp:
        import_manual(a.episode, Path(a.imp))
    else:
        generate(a.episode, a.takes or c["generation"]["takes_per_line"])


if __name__ == "__main__":
    main()

"""NARRATION OFFICIELLE — voix officielle définie dans VOICE_CONFIG.json UNIQUEMENT.

Depuis le 2026-12-04 (autorisation du propriétaire) : voix « Nolan » de Higgsfield
(preset f6220329-670e-59b3-81c4-3583926c577e, modèle text2speech_v2 / variante elevenlabs).
La génération se fait avec les outils Higgsfield (voir PRODUCTION_GUIDE.md § 7), puis :
  python SCRIPTS/generate_voice.py --episode EP001 --import-higgsfield [--hf-dir higgsfield_v2]
        # lit AUDIO/VOICES/<EP>/higgsfield/jobs.json + Lxx_takeN.mp3, choisit les prises, cale les mots

Ancien mode ElevenLabs (voix « Nolan - Dynamic advertising », bloquée en 402 ; ne fonctionne que si
VOICE_CONFIG.json redevient provider=ElevenLabs avec une autorisation) :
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

OFFICIAL_VOICE_ID = "f6220329-670e-59b3-81c4-3583926c577e"   # Higgsfield « Nolan » (autorisé 2026-12-04)


class VoiceBlocked(SystemExit):
    pass


def cfg():
    c = st.load_json(paths.VOICE_CONFIG)
    if c["official_voice"]["voice_id"] != OFFICIAL_VOICE_ID:
        raise VoiceBlocked("REFUS : VOICE_CONFIG.json ne désigne plus la voix officielle (Nolan, Higgsfield). "
                           "Changement de voix interdit sans autorisation.")
    return c


def require_elevenlabs(c):
    if c.get("provider") != "ElevenLabs":
        raise VoiceBlocked("La voix officielle est servie par " + str(c.get("provider")) + " : générer les prises avec les "
                           "outils Higgsfield puis lancer --import-higgsfield (PRODUCTION_GUIDE.md § 7).")


def api(c, path, payload):
    require_elevenlabs(c)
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


def voiced_segments(p, thr="-38dB", min_sil=0.12):
    """Segments parlés (début, fin) d'un fichier, d'après silencedetect."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", f"silencedetect=n={thr}:d={min_sil}", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    total = duration(p)
    sil = list(zip(starts, ends + [total] * (len(starts) - len(ends))))
    segs, t = [], 0.0
    for a, b in sil:
        if a > t + 0.02:
            segs.append((t, a))
        t = max(t, b)
    if total > t + 0.02:
        segs.append((t, total))
    big = [g for g in segs if g[1] - g[0] >= 0.1]      # ignorer clics / respirations isolés
    return big or segs


def phrase_split(text):
    """Découpe aux ponctuations fortes (, . ! ? …) en gardant la ponctuation avec le mot précédent."""
    toks, phrases, cur = text.split(), [], []
    for w in toks:
        cur.append(w)
        if re.search(r"[,.!?…]$", w) or re.fullmatch(r"[!?:;…]+|\.\.\.", w):
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)
    return phrases


def _spread(words, segs, t0, t1):
    """Répartit des mots sur le temps PARLÉ entre t0 et t1 (les silences internes sont sautés)."""
    parts = [(max(a, t0), min(b, t1)) for a, b in segs if min(b, t1) > max(a, t0)] or [(t0, t1)]
    voiced = sum(b - a for a, b in parts)

    def at(x):                                         # x = temps parlé cumulé -> temps réel
        for a, b in parts:
            if x <= b - a + 1e-9:
                return a + x
            x -= b - a
        return parts[-1][1]
    weights = [len(w) + 1 for w in words]
    tot, acc, out = sum(weights), 0.0, []
    for w, wt in zip(words, weights):
        out.append({"w": w, "t0": round(at(voiced * acc / tot), 3), "t1": round(at(voiced * (acc + wt) / tot), 3)})
        acc += wt
    return out


def align_words(text, segs, snap=0.6):
    """Mots horodatés sans horodatage fourni : chaque fin de groupe ponctué est accrochée à la pause la plus
    proche de sa position attendue (si à moins de `snap` s) ; dans chaque groupe, mots répartis sur le temps
    parlé proportionnellement aux caractères (les pauses expressives sans ponctuation sont sautées)."""
    phrases = phrase_split(text)
    a0, a1 = segs[0][0], segs[-1][1]
    allw = [w for ph in phrases for w in ph]
    # position attendue (en temps réel) de chaque fin de groupe, d'après une répartition sur le temps parlé
    flat = _spread(allw, segs, a0, a1)
    bounds, n, last = [], 0, -1
    for ph in phrases[:-1]:
        n += len(ph)
        exp = flat[n - 1]["t1"]
        cand = [k for k in range(last + 1, len(segs) - 1)]
        k = min(cand, key=lambda k: abs((segs[k][1] + segs[k + 1][0]) / 2 - exp)) if cand else None
        if k is not None and abs((segs[k][1] + segs[k + 1][0]) / 2 - exp) <= snap:
            bounds.append((n, segs[k][1], segs[k + 1][0]))
            last = k
    words, start_i, t = [], 0, a0
    for n, end, nxt in bounds + [(len(allw), a1, a1)]:
        words += _spread(allw[start_i:n], segs, t, end)
        start_i, t = n, nxt
    return merge_punct(words)


def words_for_line(ln, segs):
    """Mots horodatés du texte AFFICHÉ. Si la ligne a un champ 'speak' (prononciation différente,
    ex. pseudo épelé), on aligne le texte PRONONCÉ puis on reporte : préfixe commun mot à mot,
    le reste du texte affiché couvre l'intervalle des mots prononcés restants."""
    if not ln.get("speak"):
        return align_words(ln["text"], segs)
    sw = align_words(ln["speak"], segs)
    tw = [w["w"] for w in align_words(ln["text"], segs)]      # même découpage (ponctuation collée)
    out, k = [], 0
    while k < len(tw) and k < len(sw) and tw[k] == sw[k]["w"]:
        out.append(dict(sw[k]))
        k += 1
    rest_t, rest_s = tw[k:], sw[k:]
    if rest_t:
        t0, t1 = (rest_s[0]["t0"], rest_s[-1]["t1"]) if rest_s else (out[-1]["t1"], out[-1]["t1"] + 0.3)
        tot = sum(len(w) for w in rest_t)
        acc = 0
        for w in rest_t:
            a, acc = acc, acc + len(w)
            out.append({**(rest_s[0] if rest_s else out[-1]), "w": w,
                        "t0": round(t0 + (t1 - t0) * a / tot, 3), "t1": round(t0 + (t1 - t0) * acc / tot, 3)})
    return out


def import_higgsfield(ep, sub="higgsfield"):
    c = cfg()
    v = c["official_voice"]
    m = st.load_json(paths.episode_dir(ep) / "episode.json")
    lines = m["voice_lines"]
    hdir = paths.AUDIO / "VOICES" / ep / sub
    jobs = st.load_json(hdir / "jobs.json")
    if jobs["voice"]["voice_id"] != v["voice_id"]:
        raise VoiceBlocked(f"REFUS : les prises de {hdir} n'ont pas été générées avec la voix officielle.")
    sl = slots(lines, m["duration_s"])
    sel = {"episode": ep, "voice": v, "model": c["model"], "generation": jobs["voice"], "mode": "higgsfield",
           "source_dir": sub, "lines": []}
    for k, ln in enumerate(lines):
        cands = []
        for key, j in sorted(jobs["jobs"].items()):
            if key.startswith(ln["id"] + "_"):
                f = hdir / j["file"]
                segs = voiced_segments(f)
                cands.append({"file": sub + "/" + j["file"], "job_id": j["job_id"], "duration": round(duration(f), 3),
                              "speech": [round(segs[0][0], 3), round(segs[-1][1], 3)],
                              "words": words_for_line(ln, segs)})
        if not cands:
            raise SystemExit(f"Aucune prise pour {ln['id']} dans {hdir}")
        fit = [x for x in cands if x["duration"] <= sl[k]]
        prefer = c["generation"].get("selection_prefer", "longest")   # "shortest" = débit le plus rapide
        pick = min if prefer == "shortest" else max
        best = pick(fit, key=lambda x: x["duration"]) if fit else min(cands, key=lambda x: x["duration"])
        sel["lines"].append({"id": ln["id"], "text": ln["text"], "cue": ln["cue"], "slot": round(sl[k], 2),
                             "chosen": best["file"], "job_id": best["job_id"], "duration": best["duration"],
                             "words": best["words"], "timing": "pauses détectées + proportionnel (Higgsfield)",
                             "takes": [{"file": x["file"], "duration": x["duration"]} for x in cands]})
        print(f"{ln['id']} : {best['file']} {best['duration']:.2f}s (créneau {sl[k]:.2f}s, {len(cands)} prises)")
    st.save_json(paths.AUDIO / "VOICES" / ep / "voice_selection.json", sel)
    print("OK import Higgsfield ->", paths.AUDIO / "VOICES" / ep / "voice_selection.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--takes", type=int)
    ap.add_argument("--import", dest="imp")
    ap.add_argument("--import-higgsfield", dest="imp_hf", action="store_true")
    ap.add_argument("--hf-dir", default="higgsfield", help="sous-dossier de AUDIO/VOICES/<EP> contenant jobs.json")
    a = ap.parse_args()
    c = cfg()
    if a.check:
        res = tts(c, "Bienvenue à Pixelvil !")
        print("ACCÈS OK : la voix Nolan répond.", len(res.get("audio_base64", "")), "octets base64")
        return
    if a.imp_hf:
        import_higgsfield(a.episode, a.hf_dir)
    elif a.imp:
        import_manual(a.episode, Path(a.imp))
    else:
        generate(a.episode, a.takes or c["generation"]["takes_per_line"])


if __name__ == "__main__":
    main()

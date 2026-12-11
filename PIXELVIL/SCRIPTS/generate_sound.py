"""IDENTITÉ SONORE PIXELVIL — synthèse procédurale (aucun échantillon externe).

Tout est calculé ici à partir d'oscillateurs et de bruit : les sons appartiennent
au projet, sans question de droits. Mêmes paramètres -> mêmes fichiers.

Usage :
  python SCRIPTS/generate_sound.py --library            # AUDIO/SFX/*.wav + jingle + ambiance
  python SCRIPTS/generate_sound.py --music EP001        # AUDIO/MUSIC/theme_EP001.wav (structure de l'épisode)

Thème : Fa majeur, 112 BPM, marimba + glockenspiel + basse pincée + nappe douce.
Signature « Pi-xel-vil ! » : Do5 – Fa5 – La5 – Do6 (montée joyeuse).
"""
import argparse
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pvlib import paths  # noqa: E402

SR = 48000
RNG = np.random.default_rng(42)


# ───────────────────────── utilitaires ─────────────────────────
def t_axis(d):
    return np.arange(int(d * SR)) / SR


def reseed(seed):
    """Graine propre à chaque générateur : résultat identique quel que soit l'ordre d'appel."""
    global RNG
    RNG = np.random.default_rng(seed)


def hz(note):
    """'A4' -> 440 Hz ; accepte # et b."""
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    n = names[note[0]]
    k = 1
    if note[1] == "#":
        n += 1
        k = 2
    elif note[1] == "b":
        n -= 1
        k = 2
    octv = int(note[k:])
    return 440.0 * 2 ** ((n + 12 * (octv + 1) - 69) / 12)


def lp(x, fc, order=2):
    return sosfilt(butter(order, min(fc, SR / 2 * 0.95), "low", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def fade(x, fin=0.003, fout=0.01):
    n1, n2 = int(fin * SR), int(fout * SR)
    x = x.copy()
    if n1:
        x[:n1] *= np.linspace(0, 1, n1)
    if n2:
        x[-n2:] *= np.linspace(1, 0, n2)
    return x


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak


def write_wav(p, x, stereo=False):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    x = np.clip(x, -1, 1)
    if stereo and x.ndim == 1:
        x = np.stack([x, x], 1)
    data = (x * 32767).astype("<i2")
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2 if data.ndim == 2 else 1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def to_flac(wav_path):
    """Archive sans perte (FLAC) et supprime le WAV intermédiaire."""
    import subprocess
    flac = Path(wav_path).with_suffix(".flac")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav_path), "-c:a", "flac", str(flac)], check=True)
    Path(wav_path).unlink()
    return flac


def place(buf, sig, t, gain=1.0, pan=0.0):
    """Ajoute sig (mono) dans buf (stéréo) à l'instant t."""
    i = int(t * SR)
    if i >= len(buf):
        return
    s = sig[: len(buf) - i] * gain
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(s), 0] += s * l * 1.414
    buf[i:i + len(s), 1] += s * r * 1.414


# ───────────────────────── instruments ─────────────────────────
def marimba(f, d=0.6):
    t = t_axis(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.28) + 0.3 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t / 0.04)
    return fade(s, 0.002, 0.05)


def glock(f, d=1.2):
    t = t_axis(d)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.7) + 0.35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / 0.25)
         + 0.15 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t / 0.08))
    return fade(s, 0.001, 0.1)


def pluck_bass(f, d=0.45):
    t = t_axis(d)
    s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in range(1, 7)) * np.exp(-t / 0.22)
    return fade(lp(s, 900), 0.004, 0.06)


def pizz(f, d=0.25):
    t = t_axis(d)
    s = sum(np.sin(2 * np.pi * f * k * t) * (0.6 ** k) for k in range(1, 6)) * np.exp(-t / 0.07)
    return fade(s, 0.002, 0.03)


def pad(freqs, d):
    t = t_axis(d)
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.004, 0.0, 0.005):
            ff = f * (1 + det)
            s += sum(np.sin(2 * np.pi * ff * k * t + k) / k for k in range(1, 7))
    s = lp(s, 1400)
    env = np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.4)
    return s * env / (len(freqs) * 3)


def shaker(d=0.08):
    t = t_axis(d)
    return hp(RNG.standard_normal(len(t)), 5000) * np.exp(-t / 0.025)


def kick(d=0.3):
    t = t_axis(d)
    f = 45 + 80 * np.exp(-t / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.14)


def clap(d=0.25):
    t = t_axis(d)
    n = bp(RNG.standard_normal(len(t)), 900, 3500)
    env = np.zeros_like(t)
    for o in (0.0, 0.011, 0.022):
        env += (t >= o) * np.exp(-np.maximum(t - o, 0) / (0.01 if o < 0.02 else 0.09))
    return n * env * 0.6


def riser(d=3.0, f0=200, f1=1600):
    t = t_axis(d)
    f = f0 * (f1 / f0) ** (t / d)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
    noise = hp(RNG.standard_normal(len(t)), 2000) * 0.25
    return (tone + noise) * (t / d) ** 2


def crash(d=2.0):
    t = t_axis(d)
    return hp(RNG.standard_normal(len(t)), 4000) * np.exp(-t / 0.6) * 0.5


# ───────────────────────── bruitages ─────────────────────────
def sfx_library():
    reseed(1)
    L = {}
    t = t_axis(0.22)
    f = 300 + 900 * (t / 0.22) ** 0.5
    L["pop"] = fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.06), 0.001, 0.02)
    t = t_axis(0.3)
    f = 140 + 260 * (t / 0.3) ** 0.6
    L["pop_low"] = fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09)
                        + 0.4 * lp(RNG.standard_normal(len(t)), 400) * np.exp(-t / 0.05), 0.001, 0.02)
    t = t_axis(0.45)
    crack = hp(RNG.standard_normal(len(t)), 1500) * (RNG.random(len(t)) > 0.985) * 2
    whooshf = bp(RNG.standard_normal(len(t)), 300, 2500) * np.sin(np.pi * t / 0.45) * 0.5
    L["pop_fire"] = fade(L["pop"][: len(t)] if len(L["pop"]) >= len(t) else np.pad(L["pop"], (0, len(t) - len(L["pop"])))
                         + whooshf + crack * np.exp(-t / 0.2), 0.001, 0.03)
    t = t_axis(0.7)
    spl = bp(RNG.standard_normal(len(t)), 400, 4000) * np.exp(-t / 0.12)
    for k in range(6):
        o = 0.08 + k * 0.07 + RNG.uniform(0, 0.03)
        tt = np.maximum(t - o, 0)
        fb = 700 + RNG.uniform(0, 900) + 1800 * tt
        spl += 0.35 * np.sin(2 * np.pi * np.cumsum(fb) / SR) * (t > o) * np.exp(-tt / 0.03)
    L["splash"] = fade(spl, 0.001, 0.05)
    t = t_axis(0.09)
    L["hop"] = fade(np.sin(2 * np.pi * (180 + 120 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.03)
                    + 0.3 * lp(RNG.standard_normal(len(t)), 1200) * np.exp(-t / 0.015), 0.001, 0.01)
    t = t_axis(0.28)
    f = 900 + 700 * np.sin(np.pi * t / 0.28)
    L["squeak"] = fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.28) ** 0.5 * 0.8, 0.005, 0.03)
    # cri d'appel d'un Mofu : « pi-piii ! »
    parts = []
    for d, f0, f1 in ((0.11, 1100, 1500), (0.04, 0, 0), (0.26, 1200, 1900)):
        tt = t_axis(d)
        if f0 == 0:
            parts.append(np.zeros_like(tt))
            continue
        ff = f0 + (f1 - f0) * tt / d + 60 * np.sin(2 * np.pi * 28 * tt)
        parts.append(np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.sin(np.pi * tt / d) ** 0.4)
    L["chirp"] = fade(np.concatenate(parts) * 0.8, 0.002, 0.02)
    t = t_axis(0.9)
    f = 95 + 25 * np.sin(2 * np.pi * 1.3 * t) + 30 * t
    saw = sum(np.sin(2 * np.pi * np.cumsum(f) * k / SR) / k for k in range(1, 12))
    jitter = 1 + 0.6 * (RNG.random(len(t)) > 0.97)
    L["creak"] = fade(bp(saw * jitter, 300, 2600) * np.sin(np.pi * t / 0.9) * 0.6, 0.01, 0.08)
    t = t_axis(0.8)
    cl = np.zeros_like(t)
    for k in range(5):
        o = RNG.uniform(0, 0.55)
        tt = np.maximum(t - o, 0)
        fr = RNG.uniform(500, 1600)
        cl += (t > o) * (np.sin(2 * np.pi * fr * tt) * 0.6 + bp(RNG.standard_normal(len(t)), 800, 5000) * 0.5) * np.exp(-tt / 0.04)
    L["clatter"] = fade(cl * 0.7, 0.001, 0.05)
    t = t_axis(0.5)
    L["poof"] = fade(lp(RNG.standard_normal(len(t)), 1800) * np.exp(-t / 0.12) * 0.9, 0.003, 0.05)
    L["ding"] = norm(glock(hz("A5"), 1.0) + 0.6 * glock(hz("E6"), 1.0), 0.8)
    b = riser(0.7, 300, 1400)
    sparkle = np.zeros(int(1.6 * SR))
    for k, n in enumerate(["C6", "E6", "G6", "C7", "E7", "G7"]):
        g = glock(hz(n), 1.0)
        i = int((0.55 + k * 0.05) * SR)
        sparkle[i:i + len(g)] += g[: len(sparkle) - i] * 0.5
    bb = np.zeros(int(1.6 * SR))
    bb[: len(b)] += b
    th = t_axis(1.0)
    thump = np.sin(2 * np.pi * (70 + 60 * np.exp(-th / 0.05)) * th) * np.exp(-th / 0.25)
    bb[int(0.6 * SR):int(0.6 * SR) + len(thump)] += thump * 0.7
    L["build"] = fade(norm(bb + sparkle, 0.9), 0.002, 0.1)
    for name, d, lo, hi in (("whoosh", 0.55, 400, 3000), ("whoosh_big", 1.1, 200, 2500)):
        t = t_axis(d)
        n = RNG.standard_normal(len(t))
        env = np.sin(np.pi * t / d) ** 2
        lo_sweep = bp(n, lo, hi) * env
        L[name] = fade(lo_sweep * 0.8, 0.005, 0.05)
    return {k: norm(v, 0.85) for k, v in L.items()}


def jingle():
    """Signature sonore « Pi-xel-vil ! » (1,6 s)."""
    buf = np.zeros((int(2.2 * SR), 2))
    notes = [("C5", 0.0), ("F5", 0.16), ("A5", 0.32), ("C6", 0.52)]
    for n, o in notes:
        place(buf, glock(hz(n), 1.4), o, 0.55, pan=-0.2)
        place(buf, marimba(hz(n), 0.6), o, 0.6, pan=0.2)
    for n in ("F3", "C4", "F4", "A4"):
        place(buf, pad([hz(n)], 1.6), 0.52, 0.5)
    place(buf, pluck_bass(hz("F2"), 0.8), 0.52, 0.9)
    return buf


def ambience(d):
    """Ambiance du village : rivière douce + oiseaux (stéréo)."""
    reseed(2)
    n = int(d * SR)
    w = RNG.standard_normal(n)
    river = lp(hp(w, 150), 1200) * (0.6 + 0.4 * lp(RNG.standard_normal(n), 0.5) * 8)
    buf = np.zeros((n, 2))
    buf[:, 0] += river * 0.25
    buf[:, 1] += lp(hp(RNG.standard_normal(n), 150), 1200) * 0.25
    t = 0.5
    while t < d - 1:
        f0 = RNG.uniform(2500, 4200)
        k = RNG.integers(2, 5)
        for j in range(k):
            dd = RNG.uniform(0.05, 0.11)
            tt = t_axis(dd)
            ff = f0 * (1 + 0.25 * np.sin(np.pi * tt / dd)) + RNG.uniform(-200, 200)
            ch = np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.sin(np.pi * tt / dd)
            place(buf, ch, t + j * (dd + 0.04), 0.12, pan=RNG.uniform(-0.8, 0.8))
        t += RNG.uniform(1.5, 4.0)
    return buf


def sfx_additions():
    """Bruitages AJOUTÉS après l'EP001 (les sons existants ne sont jamais régénérés différemment)."""
    reseed(202)
    L = {}
    # coin : deux notes vives (Si5 -> Mi6), timbre carré adouci
    parts = []
    for f0, d in ((hz("B5"), 0.07), (hz("E6"), 0.32)):
        t = t_axis(d)
        sq = np.sign(np.sin(2 * np.pi * f0 * t)) * 0.35 + np.sin(2 * np.pi * f0 * t) * 0.65
        parts.append(lp(sq, 7000) * np.exp(-t / (0.5 if d > 0.1 else 1.0)))
    L["coin"] = fade(np.concatenate(parts), 0.001, 0.04)
    # sad : « wah wah wah waaah » (trombone synthétique descendant, avec vibrato sur la dernière)
    seq = [("G3", 0.36), ("F#3", 0.36), ("F3", 0.36), ("E3", 1.1)]
    out = []
    for k, (n, d) in enumerate(seq):
        t = t_axis(d)
        vib = 1 + (0.012 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.3, 0, 1) if k == 3 else 0)
        ph = 2 * np.pi * np.cumsum(hz(n) * vib) / SR
        saw = sum(np.sin(k2 * ph) / k2 for k2 in range(1, 12))
        env = np.clip(t / 0.05, 0, 1) * np.clip((d - t) / 0.08, 0, 1)
        wah = lp(saw, 600 + 1400 * np.clip(t / 0.15, 0, 1).mean())
        out.append(wah * env)
    L["sad"] = fade(norm(np.concatenate(out), 0.8), 0.005, 0.1)
    return L


# ───────────────────────── musique d'épisode ─────────────────────────
BPM = 112
BEAT = 60 / BPM
BAR = 4 * BEAT
SCALE = ["F", "G", "A", "Bb", "C", "D", "E"]
PROG = [(0, "F"), (4, "C"), (5, "D"), (3, "Bb")]          # I – V – vi – IV
CURIOUS = [(5, "D"), (2, "A"), (3, "Bb"), (4, "C")]       # vi – iii – IV – V
CHORD_NOTES = {"F": ["F", "A", "C"], "C": ["C", "E", "G"], "D": ["D", "F", "A"], "Bb": ["Bb", "D", "F"],
               "A": ["A", "C", "E"]}
MOTIF = [(0, 0, 1), (1, 2, 1), (2, 4, 2), (4, 2, 1), (5, 4, 1), (6, 5, 2)]   # (croche, degré, durée)


def deg_note(root_deg, deg, octv=5):
    k = root_deg + deg
    return f"{SCALE[k % 7]}{octv + k // 7}"


def music(sections, total):
    """sections : liste (t_début, nom). Noms : intro, wonder, groove, curious, build, choice, finale."""
    buf = np.zeros((int((total + 3) * SR), 2))
    nbars = int(total / BAR) + 2
    sec_at = lambda tt: [n for s, n in sections if s <= tt + 1e-6][-1]
    for b in range(nbars):
        t0 = b * BAR
        if t0 >= total:
            break
        name = sec_at(t0 + 0.01)
        prog = CURIOUS if name == "curious" else PROG
        root_deg, chord = prog[b % 4]
        cn = CHORD_NOTES[chord]
        if name in ("wonder", "groove", "build", "choice", "finale", "curious"):
            place(buf, pad([hz(f"{n}3") for n in cn] + [hz(f"{cn[0]}4")], BAR + 0.3), t0,
                  0.35 if name != "curious" else 0.25)
        if name in ("groove", "build", "choice", "finale"):
            for k in (0, 2.5, 3) if name == "groove" else (0, 1.5, 2, 3):
                place(buf, pluck_bass(hz(f"{cn[0]}2")), t0 + k * BEAT, 0.8)
            for k in range(8):
                place(buf, shaker(), t0 + k * BEAT / 2, 0.12 if k % 2 else 0.07, pan=0.4)
            for k in (0, 2):
                place(buf, kick(), t0 + k * BEAT, 0.55)
            if name in ("build", "choice", "finale"):
                for k in (1, 3):
                    place(buf, clap(), t0 + k * BEAT, 0.3, pan=-0.2)
            for slot, deg, dur in MOTIF:
                d2 = deg + (2 if (b % 2 and slot > 3) else 0)
                place(buf, marimba(hz(deg_note(root_deg, d2, 5))), t0 + slot * BEAT / 2, 0.42, pan=-0.25)
            if name in ("choice", "finale"):
                for k in range(4):
                    place(buf, glock(hz(deg_note(root_deg, [4, 2, 0, 2][k], 6)), 0.8), t0 + k * BEAT, 0.16, pan=0.35)
        elif name == "wonder":
            for k in range(8):
                n = cn[k % 3]
                place(buf, glock(hz(f"{n}{5 + (k // 3) % 2}")), t0 + k * BEAT / 2, 0.22, pan=np.sin(k) * 0.5)
            place(buf, pluck_bass(hz(f"{cn[0]}2"), 1.2), t0, 0.5)
        elif name == "curious":
            for k in (0, 1.5, 2, 3.5):
                place(buf, pizz(hz(f"{cn[0]}3")), t0 + k * BEAT, 0.5)
            for k, deg in enumerate([0, 2, 4, 3]):
                place(buf, pizz(hz(deg_note(root_deg, deg, 5))), t0 + (k + 0.5) * BEAT, 0.35, pan=0.3)
            place(buf, pluck_bass(hz(f"{cn[0]}2")), t0, 0.6)
            for k in (1, 3):
                place(buf, shaker(), t0 + k * BEAT, 0.08)
    return buf


EPISODE_MUSIC = {
    "EP001": dict(total=76.0,
                  sections=[(0.0, "intro"), (2.0, "wonder"), (12.0, "groove"), (25.3, "curious"),
                            (40.0, "build"), (53.0, "choice"), (65.0, "finale")],
                  extras=[("riser", 0.0, 3.0), ("crash", 2.95), ("riser", 51.0, 2.0), ("crash", 53.0),
                          ("jingle", 71.0), ("crash", 71.52), ("riser", 63.0, 2.0)],
                  end_fade=(73.0, 76.0)),
    # EP002 : même thème (Fa majeur, 112 BPM, signature « Pi-xel-vil ») ; passage « curious » = le problème d'argent
    "EP002": dict(total=77.0,
                  sections=[(0.0, "intro"), (3.6, "wonder"), (11.6, "build"), (22.3, "groove"),
                            (36.8, "curious"), (51.0, "build"), (64.0, "finale")],
                  extras=[("riser", 9.6, 2.0), ("crash", 11.6), ("riser", 49.0, 2.0), ("crash", 51.0),
                          ("riser", 62.0, 2.0), ("crash", 64.0), ("jingle", 71.0), ("crash", 71.52)],
                  end_fade=(74.0, 77.0)),
    "EP003": dict(total=64.0,
                  sections=[(0.0, "build"), (3.6, "groove"), (8.4, "build"), (13.4, "finale"), (21.5, "curious"),
                            (25.0, "groove"), (32.0, "wonder"), (43.9, "curious"), (51.9, "build"),
                            (56.7, "finale")],
                  extras=[("crash", 0.0), ("riser", 8.6, 2.0), ("crash", 10.6), ("riser", 12.6, 2.0),
                          ("crash", 14.6), ("riser", 23.0, 2.0), ("crash", 25.0), ("riser", 37.1, 1.8),
                          ("crash", 38.9), ("riser", 54.7, 2.0), ("crash", 56.7), ("jingle", 60.9),
                          ("crash", 61.42)],
                  end_fade=(62.0, 64.0)),
    "EP004": dict(total=63.5,
                  sections=[(0.0, "build"), (4.3, "groove"), (9.8, "finale"), (13.5, "build"), (15.6, "finale"),
                            (22.6, "curious"), (33.3, "wonder"), (39.8, "build"), (44.2, "curious"),
                            (48.8, "wonder"), (56.2, "finale")],
                  extras=[("crash", 0.0), ("crash", 9.8), ("riser", 13.6, 2.0), ("crash", 15.6),
                          ("crash", 27.3), ("riser", 38.8, 1.8), ("crash", 40.6), ("riser", 54.2, 2.0),
                          ("crash", 56.2), ("jingle", 60.6), ("crash", 61.12)],
                  end_fade=(62.0, 63.5)),
    "EP005": dict(total=63.5,
                  sections=[(0.0, "build"), (4.2, "groove"), (7.6, "finale"), (11.0, "curious"), (17.6, "build"),
                            (21.5, "groove"), (28.6, "finale"), (31.4, "groove"), (38.2, "curious"),
                            (42.0, "wonder"), (46.5, "curious"), (50.3, "wonder"), (54.6, "finale")],
                  extras=[("crash", 0.0), ("crash", 7.6), ("riser", 16.0, 1.6), ("crash", 17.6),
                          ("riser", 27.0, 1.6), ("crash", 28.6), ("crash", 36.45), ("riser", 40.6, 1.4),
                          ("crash", 42.0), ("riser", 52.8, 1.8), ("crash", 54.6), ("jingle", 61.4),
                          ("crash", 61.92)],
                  end_fade=(62.0, 63.5)),
    "EP006": dict(total=62.5,
                  sections=[(0.0, "build"), (2.6, "finale"), (7.6, "curious"), (10.4, "groove"), (13.6, "curious"),
                            (17.0, "build"), (20.4, "groove"), (22.6, "build"), (29.6, "finale"), (34.6, "groove"),
                            (38.6, "curious"), (41.6, "finale"), (46.0, "wonder"), (54.0, "finale")],
                  extras=[("riser", 0.6, 2.0), ("crash", 2.6), ("crash", 10.45), ("crash", 17.0),
                          ("riser", 27.8, 1.8), ("crash", 29.6), ("riser", 36.2, 1.6), ("crash", 37.8),
                          ("crash", 41.6), ("riser", 52.2, 1.8), ("crash", 54.0), ("jingle", 60.4),
                          ("crash", 60.92)],
                  end_fade=(61.0, 62.5)),
}


def episode_music(ep):
    reseed(3)
    spec = EPISODE_MUSIC[ep]
    total = spec["total"]
    buf = music(spec["sections"], total)
    for x in spec["extras"]:
        if x[0] == "riser":
            place(buf, riser(x[2]), x[1], 0.35)
        elif x[0] == "crash":
            place(buf, crash(), x[1], 0.35)
        elif x[0] == "jingle":
            j = jingle()
            i = int(x[1] * SR)
            buf[i:i + len(j)] += j[: len(buf) - i] * 1.1
    # intro : arpège scintillant
    for k, n in enumerate(["F5", "A5", "C6", "F6", "A6", "C7"]):
        place(buf, glock(hz(n)), 0.05 + k * 0.09, 0.25, pan=-0.5 + k * 0.2)
    buf = buf[: int(total * SR)]
    a, b = spec["end_fade"]
    ia, ib = int(a * SR), int(b * SR)
    buf[ia:ib] *= np.linspace(1, 0.0, ib - ia)[:, None] ** 1.5
    return norm(buf, 0.89)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", action="store_true")
    ap.add_argument("--music")
    ap.add_argument("--additions", action="store_true", help="n'écrit que les bruitages ajoutés (coin, sad...)")
    a = ap.parse_args()
    if a.library:
        for name, sig in sfx_library().items():
            write_wav(paths.AUDIO / "SFX" / f"{name}.wav", sig)
        write_wav(paths.AUDIO / "MUSIC" / "pixelvil_jingle.wav", norm(jingle(), 0.89))
        write_wav(paths.AUDIO / "SFX" / "ambience_village.wav", norm(ambience(90.0), 0.7))
        to_flac(paths.AUDIO / "SFX" / "ambience_village.wav")
        print("OK bibliothèque sonore ->", paths.AUDIO)
    if a.library or a.additions:
        for name, sig in sfx_additions().items():
            write_wav(paths.AUDIO / "SFX" / f"{name}.wav", sig)
        print("OK bruitages ajoutés :", ", ".join(sfx_additions()))
    if a.music:
        write_wav(paths.AUDIO / "MUSIC" / f"theme_{a.music}.wav", episode_music(a.music))
        print("OK musique ->", to_flac(paths.AUDIO / "MUSIC" / f"theme_{a.music}.wav"))


if __name__ == "__main__":
    main()

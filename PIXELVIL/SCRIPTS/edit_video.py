"""MONTAGE FINAL D'UN ÉPISODE (compositeur Python + FFmpeg).

Usage : python SCRIPTS/edit_video.py --episode EP001

- Si AUDIO/VOICES/<EP>/voice_selection.json existe (voix officielle générée) -> version FINALE.
- Sinon -> APERÇU SANS VOIX, marqué comme tel à l'image (jamais publiable par erreur).

Chaîne image : ciel pixel (360x640) + rendu Blender RGBA -> agrandissement x3 au plus
proche voisin (1080x1920, pixels nets) -> titres, sous-titres dynamiques, étiquettes de vote,
bulles -> FFmpeg (H.264, yuv420p, 24 i/s).
Chaîne son : voix (premier plan) + musique avec ducking + bruitages + ambiance -> loudnorm -14 LUFS.
"""
import argparse
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pvlib import paths, state as st  # noqa: E402

SR = 48000
W, H = 1080, 1920
LW, LH = 360, 640
INK = (34, 24, 52)
YELLOW = (255, 213, 74)
WHITE = (255, 255, 255)

SFX_GAIN = {"hop": 0.16, "pop": 0.55, "pop_low": 0.6, "pop_fire": 0.6, "splash": 0.6, "squeak": 0.45,
            "chirp": 0.6, "creak": 0.7, "clatter": 0.55, "poof": 0.5, "ding": 0.45, "build": 0.7,
            "whoosh": 0.35, "whoosh_big": 0.45, "coin": 0.5, "sad": 0.55}
# Polices de secours (système, licences libres) pour les caractères absents de la police pixel :
# DejaVu Sans (licence Bitstream Vera/DejaVu, libre) et Noto Color Emoji (SIL OFL 1.1).
FALLBACK_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


# ───────────────────────── audio ─────────────────────────
def read_audio(p, mono=False):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1" if mono else "2",
                        "-ar", str(SR), "-"], capture_output=True, check=True)
    a = np.frombuffer(r.stdout, dtype=np.float32)
    return a if mono else a.reshape(-1, 2)


def write_wav(p, x):
    data = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def db(x):
    return 10 ** (x / 20)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x)) + 1e-12))


def build_voice(sel, total):
    """Place chaque réplique à son repère (jamais avant la fin de la précédente + écart)."""
    buf = np.zeros(int(total * SR), dtype=np.float32)
    words, prev_end, drift = [], 0.0, []
    vdir = paths.AUDIO / "VOICES" / sel["episode"]
    for ln in sel["lines"]:
        a = read_audio(vdir / ln["chosen"], mono=True)
        start = max(ln["cue"], prev_end + 0.15)
        drift.append(round(start - ln["cue"], 3))
        i = int(start * SR)
        if i + len(a) > len(buf):
            buf = np.pad(buf, (0, i + len(a) - len(buf) + SR))
        buf[i:i + len(a)] += a
        for w in ln["words"]:
            words.append({"w": w["w"], "t0": start + w["t0"], "t1": start + w["t1"], "line": ln["id"]})
        prev_end = start + len(a) / SR
    return buf, words, prev_end, drift


def estimate_words(manifest):
    """Sans voix : horodatage estimé (≈14 caractères/s) pour l'aperçu des sous-titres."""
    words = []
    lines = manifest["voice_lines"]
    for k, ln in enumerate(lines):
        toks = ln["text"].split()
        nxt = lines[k + 1]["cue"] if k + 1 < len(lines) else manifest["duration_s"]
        dur = min(len(ln["text"]) / 14.0 + 0.3 * ln["text"].count("..."), nxt - ln["cue"] - 0.3)
        tot = sum(len(t) + 1 for t in toks)
        acc = 0.0
        for t in toks:
            wt = len(t) + 1
            words.append({"w": t, "t0": ln["cue"] + dur * acc / tot, "t1": ln["cue"] + dur * (acc + wt) / tot,
                          "line": ln["id"]})
            acc += wt
    out = []
    for w in words:
        if out and re.fullmatch(r"[!?:;…]+|\.\.\.", w["w"]) and out[-1]["line"] == w["line"]:
            out[-1]["w"] += " " + w["w"]
            out[-1]["t1"] = w["t1"]
        else:
            out.append(w)
    return out


def mix_audio(ep, manifest, cfg, total, voice):
    ac = cfg["audio"]
    gains = {**SFX_GAIN, **manifest.get("sfx_gain", {})}     # réglage par épisode (EP004 : pièces plus douces)
    n = int(total * SR)
    mix = np.zeros((n, 2), dtype=np.float32)
    music = read_audio(paths.AUDIO / "MUSIC" / f"theme_{ep}.flac")[:n]
    music = music / (rms(music) + 1e-9) * db(-21)
    if voice is not None:
        v = voice[:n] if len(voice) >= n else np.pad(voice, (0, n - len(voice)))
        env = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, mode="same"))
        active = (env > db(-45)).astype(np.float32)
        k = int(0.25 * SR)
        active = np.convolve(active, np.ones(k) / k, mode="same")          # attaque/relâche douces
        duck = 1 - (1 - db(ac["music_duck_db"])) * np.clip(active * 1.5, 0, 1)
        music = music * duck[: len(music), None]
        vn = v / (rms(v[np.abs(v) > 0.01]) + 1e-9) * db(-17)
        mix[:, 0] += vn
        mix[:, 1] += vn
    mix[: len(music)] += music
    amb = read_audio(paths.AUDIO / "SFX" / "ambience_village.flac")[:n]
    mix[: len(amb)] += amb / (rms(amb) + 1e-9) * db(-36)
    events = st.load_json(paths.episode_dir(ep) / "sfx_events.json")["events"]
    lib, last = {}, {}
    for e in events:
        name = e["sfx"]
        if name == "hop" and e["t"] - last.get("hop", -1) < 0.09:
            continue
        last[name] = e["t"]
        if name not in lib:
            lib[name] = read_audio(paths.AUDIO / "SFX" / f"{name}.wav")
        s = lib[name] * gains.get(name, 0.5) * e.get("gain", 1.0) * db(ac["sfx_gain_db"] + 9)
        i = int(e["t"] * SR)
        if i < n:
            s = s[: n - i]
            mix[i:i + len(s)] += s
    tail = int(1.2 * SR)
    mix[-tail:] *= np.linspace(1, 0, tail)[:, None]
    raw = paths.EXPORTS / ep / f"{ep}_mix_raw.wav"
    raw.parent.mkdir(parents=True, exist_ok=True)
    write_wav(raw, mix / max(1.0, float(np.max(np.abs(mix))) / 0.95))
    out = paths.EXPORTS / ep / f"{ep}_mix.wav"
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af",
                           f"loudnorm=I={ac['target_lufs']}:TP={ac['true_peak_db']}:LRA=11:print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    af = (f"loudnorm=I={ac['target_lufs']}:TP={ac['true_peak_db']}:LRA=11:measured_I={j['input_i']}:"
          f"measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:"
          f"offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw), "-af", af,
                    "-ar", str(SR), str(out)], check=True)
    return out


# ───────────────────────── image ─────────────────────────
class Fonts:
    def __init__(self, cfg):
        self.path = paths.ROOT / cfg["fonts"]["title"]
        self.weight = cfg["fonts"]["title_weight"]
        self.cache = {}

    def get(self, size):
        if size not in self.cache:
            f = ImageFont.truetype(str(self.path), size)
            try:
                f.set_variation_by_name(self.weight)
            except Exception:
                pass
            self.cache[size] = f
        return self.cache[size]


def make_sky(lw=LW, lh=LH):
    top, bot = np.array([86, 176, 255]), np.array([206, 238, 255])
    g = np.linspace(0, 1, lh)[:, None, None]
    arr = (top * (1 - g) + bot * g).astype(np.uint8)
    arr = np.repeat(arr, lw, axis=1)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def make_cloud(seed, scale=1.0, k=1):
    """Nuage dessiné directement à l'échelle k (k=1 : basse résolution, k=3 : HD), mêmes formes."""
    rng = np.random.default_rng(seed)
    w, h = int(90 * scale), int(36 * scale)
    im = Image.new("RGBA", ((w) * k, (h + 6) * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [(rng.uniform(0.1, 0.75) * w, rng.uniform(0.25, 0.6) * h, rng.uniform(0.18, 0.32) * w) for _ in range(5)]
    for x, y, r in blobs:
        d.ellipse([k * (x - r), k * (y - r * 0.7 + 5), k * (x + r), k * (y + r * 0.7 + 5)], fill=(170, 205, 240, 255))
    for x, y, r in blobs:
        d.ellipse([k * (x - r), k * (y - r * 0.7), k * (x + r), k * (y + r * 0.7)], fill=(255, 255, 255, 255))
    d.rectangle([k * w * 0.1, k * h * 0.55, k * w * 0.9, k * (h * 0.62 + 5)], fill=(255, 255, 255, 255))
    return im


class Sky:
    """Ciel animé. k=1 : 360x640 (agrandi ensuite) ; k=3 : dessiné directement en 1080x1920 (mode HD)."""

    def __init__(self, k=1):
        self.k = k
        self.base = make_sky(LW * k, LH * k)
        rng = np.random.default_rng(3)
        self.clouds = []
        for c in range(9):
            s = rng.uniform(0.6, 1.4)
            self.clouds.append(dict(img=make_cloud(c, s, k), x=rng.uniform(-60, LW), y=rng.uniform(20, LH - 40),
                                    v=rng.uniform(2.0, 6.0) * s))

    def frame(self, t):
        im = self.base.copy()
        for c in self.clouds:
            x = (c["x"] + c["v"] * t) % (LW + 140) - 120
            im.alpha_composite(c["img"], (int(x * self.k), int(c["y"] * self.k)))
        return im


def text_block(fonts, text, size, fill=WHITE, stroke=10, line_colors=None, spacing=1.08, shadow=8):
    f = fonts.get(size)
    lines = text.split("\n")
    sizes = [f.getbbox(l, stroke_width=stroke) for l in lines]
    lw = max(b[2] - b[0] for b in sizes) + 20
    lh = int(size * spacing)
    im = Image.new("RGBA", (lw, lh * len(lines) + stroke * 2 + shadow + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, l in enumerate(lines):
        b = f.getbbox(l, stroke_width=stroke)
        x = (lw - (b[2] - b[0])) // 2 - b[0]
        y = k * lh + stroke
        d.text((x, y + shadow), l, font=f, fill=(20, 12, 36, 170), stroke_width=stroke, stroke_fill=(20, 12, 36, 170))
        col = (line_colors[k] if line_colors else fill)
        d.text((x, y), l, font=f, fill=col, stroke_width=stroke, stroke_fill=INK)
    return im


def pop_factor(dt, dur=0.28):
    if dt < 0:
        return 0.0
    if dt >= dur:
        return 1.0
    x = dt / dur
    return 1 + 0.18 * math.sin(math.pi * x) * (1 - x) - (1 - x) ** 3 * 0.6


def paste_center(canvas, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0:
        return
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 1:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def chunk_words(words, max_words=4, max_chars=20):
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or sum(len(x["w"]) + 1 for x in cur) + len(w["w"]) > max_chars
                    or w["line"] != cur[-1]["line"]):
            chunks.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.!?…,]$", w["w"]) and len(cur) >= 2:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    out = []
    for k, c in enumerate(chunks):
        t0 = c[0]["t0"] - 0.05
        t1 = c[-1]["t1"] + 0.25
        if k + 1 < len(chunks):
            t1 = min(t1, chunks[k + 1][0]["t0"] - 0.02)
        out.append({"words": c, "t0": t0, "t1": t1})
    return out


def draw_subtitle(canvas, fonts, chunk, t, y=1300):
    f = fonts.get(76)
    toks = [w["w"].upper() for w in chunk["words"]]
    space = 22
    widths = [f.getbbox(x, stroke_width=9)[2] - f.getbbox(x, stroke_width=9)[0] for x in toks]
    total = sum(widths) + space * (len(toks) - 1)
    lines = [(toks, widths)]
    if total > 880 and len(toks) > 1:
        h = len(toks) // 2 + len(toks) % 2
        lines = [(toks[:h], widths[:h]), (toks[h:], widths[h:])]
    idx = 0
    for li, (lt, lw_) in enumerate(lines):
        tw = sum(lw_) + space * (len(lt) - 1)
        x = (W - tw) / 2
        yy = y + li * 92
        for tok, wd in zip(lt, lw_):
            w = chunk["words"][idx]
            active = w["t0"] - 0.03 <= t <= w["t1"] + 0.05
            spoken = t > w["t1"]
            col = YELLOW if active else (WHITE if spoken or not active else WHITE)
            sc = 1.0 + (0.12 * max(0, 1 - (t - w["t0"]) / 0.18) if active and t >= w["t0"] else 0)
            img = Image.new("RGBA", (wd + 40, 120), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            b = f.getbbox(tok, stroke_width=9)
            d.text((20 - b[0], 12 + 6), tok, font=f, fill=(20, 12, 36, 160), stroke_width=9, stroke_fill=(20, 12, 36, 160))
            d.text((20 - b[0], 12), tok, font=f, fill=col, stroke_width=9, stroke_fill=INK)
            paste_center(canvas, img, x + wd / 2, yy, sc)
            x += wd + space
            idx += 1


def rounded(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def label_img(fonts, num, text, color):
    f = fonts.get(46)
    fn = fonts.get(50)
    b = f.getbbox(text)
    tw = b[2] - b[0]
    w, h = tw + 130, 84
    im = Image.new("RGBA", (w + 8, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    rounded(d, (4, 8, w + 4, h + 8), 18, (20, 12, 36, 140))
    rounded(d, (0, 0, w, h), 18, (255, 252, 244, 255), outline=INK, width=6)
    d.ellipse((10, 10, 74, 74), fill=rgb, outline=INK, width=5)
    nb = fn.getbbox(num)
    d.text((42 - (nb[2] - nb[0]) / 2 - nb[0], 42 - (nb[3] - nb[1]) / 2 - nb[1]), num, font=fn, fill=INK)
    d.text((92 - b[0], 42 - (b[3] - b[1]) / 2 - b[1]), text, font=f, fill=INK)
    d.polygon([(w / 2 - 16, h - 3), (w / 2 + 16, h - 3), (w / 2, h + 22)], fill=INK)
    d.polygon([(w / 2 - 9, h - 6), (w / 2 + 9, h - 6), (w / 2, h + 11)], fill=(255, 252, 244, 255))
    return im


def bubble_img(fonts, text):
    f = fonts.get(60 if len(text) > 2 else 76)
    b = f.getbbox(text)
    tw, th = b[2] - b[0], b[3] - b[1]
    w, h = max(tw + 60, 110), th + 56
    im = Image.new("RGBA", (w + 10, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rounded(d, (0, 0, w, h), 26, WHITE, outline=INK, width=6)
    d.polygon([(w / 2 - 18, h - 4), (w / 2 + 14, h - 4), (w / 2 - 10, h + 30)], fill=INK)
    d.polygon([(w / 2 - 10, h - 8), (w / 2 + 6, h - 8), (w / 2 - 7, h + 16)], fill=WHITE)
    d.text(((w - tw) / 2 - b[0], (h - th) / 2 - b[1]), text, font=f, fill=INK)
    return im


def logo_img(fonts, t_rel):
    """« BIENVENUE À PIXELVIL ! » — PIXELVIL en lettres colorées qui ondulent."""
    small = text_block(fonts, "BIENVENUE À", 62, stroke=9)
    f = fonts.get(150)
    word = "PIXELVIL!"
    cols = [(255, 107, 139), (255, 209, 102), (124, 196, 78), (123, 223, 242), (178, 141, 255),
            (255, 138, 61), (92, 194, 255), (255, 213, 74), (255, 255, 255)]
    adv = [f.getbbox(ch, stroke_width=14)[2] - f.getbbox(ch, stroke_width=14)[0] + 4 for ch in word]
    tw = sum(adv)
    im = Image.new("RGBA", (tw + 60, 330), (0, 0, 0, 0))
    im.alpha_composite(small, ((im.width - small.width) // 2, 0))
    x = 30
    d = ImageDraw.Draw(im)
    for k, ch in enumerate(word):
        yoff = 120 + int(10 * math.sin(t_rel * 6 + k * 0.7))
        b = f.getbbox(ch, stroke_width=14)
        d.text((x - b[0], yoff + 12), ch, font=f, fill=(20, 12, 36, 170), stroke_width=14, stroke_fill=(20, 12, 36, 170))
        d.text((x - b[0], yoff), ch, font=f, fill=cols[k], stroke_width=14, stroke_fill=INK)
        x += adv[k]
    return im


def badge_img(fonts, text):
    f = fonts.get(38)
    b = f.getbbox(text)
    w, h = b[2] - b[0] + 44, 64
    im = Image.new("RGBA", (w + 6, h + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rounded(d, (4, 6, w + 4, h + 6), 16, (20, 12, 36, 120))
    rounded(d, (0, 0, w, h), 16, (255, 213, 74, 255), outline=INK, width=5)
    d.text((22 - b[0], (h - (b[3] - b[1])) / 2 - b[1]), text, font=f, fill=INK)
    return im


def _has_glyph(font, ch):
    """La police pixel couvre le latin (jusqu'au Latin étendu-A) ; le reste passe en police de secours."""
    return ord(ch) < 0x250 or ch in "«»…’“”°€"


def rich_text(fonts, text, size, fill=INK):
    """Texte mêlant police pixel, police de secours (ex. ⵣ) et emoji couleur. Retourne une image RGBA."""
    f = fonts.get(size)
    pieces = []
    for ch in text:
        if ch == " " or _has_glyph(f, ch):
            kind = "pix"
        elif ord(ch) >= 0x1F000 or 0x2600 <= ord(ch) < 0x2800:
            kind = "emoji"
        else:
            kind = "fb"
        if pieces and pieces[-1][0] == kind:
            pieces[-1][1] += ch
        else:
            pieces.append([kind, ch])
    imgs = []
    for kind, txt in pieces:
        if kind == "emoji":
            try:
                ef = ImageFont.truetype(EMOJI_FONT, 109)
                for ch in txt:
                    if ch in ("\ufe0f",):
                        continue
                    b = ef.getbbox(ch)
                    im = Image.new("RGBA", (b[2] + 8, 140), (0, 0, 0, 0))
                    ImageDraw.Draw(im).text((4, 4), ch, font=ef, embedded_color=True)
                    im = im.crop(im.getbbox())
                    k = size * 0.95 / im.height
                    imgs.append(im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS))
            except Exception:
                pass
            continue
        ff = f if kind == "pix" else ImageFont.truetype(FALLBACK_FONT, int(size * 0.92))
        b = ff.getbbox(txt)
        im = Image.new("RGBA", (max(1, b[2] - min(b[0], 0) + 4), int(size * 1.4)), (0, 0, 0, 0))
        asc = ff.getmetrics()[0]
        ImageDraw.Draw(im).text((-min(b[0], 0), int(size * 1.05) - asc), txt, font=ff, fill=fill)
        imgs.append(im)
    w = sum(i.width for i in imgs) + 6 * (len(imgs) - 1)
    out = Image.new("RGBA", (max(1, w), int(size * 1.4)), (0, 0, 0, 0))
    x = 0
    for i in imgs:
        out.alpha_composite(i, (x, (out.height - i.height) // 2))
        x += i.width + 6
    return out


def heart_img(px=9, color=(255, 92, 120)):
    rows = ["01100110", "11111111", "11111111", "11111111", "01111110", "00111100", "00011000"]
    im = Image.new("RGBA", (8 * px + 8, 7 * px + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "1":
                d.rectangle((4 + x * px - 3, 4 + y * px - 3, 4 + x * px + px + 2, 4 + y * px + px + 2), fill=INK)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "1":
                d.rectangle((4 + x * px, 4 + y * px, 4 + x * px + px - 1, 4 + y * px + px - 1), fill=color)
    d.rectangle((4 + 1 * px, 4 + 1 * px, 4 + 2 * px - 1, 4 + 2 * px - 1), fill=(255, 220, 228))
    return im


def wrap_text(font, text, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and font.getbbox(t)[2] > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def comment_card_img(fonts, cc):
    """Carte « commentaire gagnant » (pseudo public + texte exact, sans nombre de likes inventé)."""
    Wc = 900
    fh, ft = fonts.get(40), fonts.get(58)
    lines = wrap_text(ft, f"« {cc['text']} »", Wc - 90)
    has_author = bool(cc.get("author"))           # EP003 : commentaire sans pseudo visible -> pas de ligne auteur
    author = rich_text(fonts, cc["author"], 54) if has_author else Image.new("RGBA", (1, 1))
    h = (150 + author.height if has_author else 120) + len(lines) * 70 + 40
    im = Image.new("RGBA", (Wc + 12, h + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rounded(d, (6, 12, Wc + 6, h + 12), 30, (20, 12, 36, 140))
    rounded(d, (0, 0, Wc, h), 30, (255, 252, 244, 255), outline=INK, width=7)
    rounded(d, (0, 0, Wc, 96), 30, (255, 213, 74, 255), outline=INK, width=7)
    d.rectangle((7, 60, Wc - 7, 92), fill=(255, 213, 74, 255))
    d.line((0, 96, Wc, 96), fill=INK, width=7)
    hi = heart_img(7)
    im.alpha_composite(hi, (34, 48 - hi.height // 2))
    b = fh.getbbox(cc["header"])
    d.text((34 + hi.width + 18 - b[0], 48 - (b[3] - b[1]) / 2 - b[1]), cc["header"], font=fh, fill=INK)
    if cc.get("likes") is not None:               # nombre de likes RÉEL (relevé sur capture), jamais estimé
        lk = f"{cc['likes']}"
        bl_ = fh.getbbox(lk)
        hs = heart_img(6)
        xr = Wc - 34 - (bl_[2] - bl_[0])
        d.text((xr - bl_[0], 48 - (bl_[3] - bl_[1]) / 2 - bl_[1]), lk, font=fh, fill=INK)
        im.alpha_composite(hs, (int(xr - 12 - hs.width), 48 - hs.height // 2))
    if has_author:
        d.ellipse((40, 122, 40 + 70, 122 + 70), fill=(178, 141, 255), outline=INK, width=5)
        im.alpha_composite(author, (130, 157 - author.height // 2))
        y = 122 + max(70, author.height) + 14
    else:
        y = 122
    for ln in lines:
        b = ft.getbbox(ln)
        d.text((44 - b[0], y), ln, font=ft, fill=INK)
        y += 70
    return im


def gauge_img(fonts, g, fill, t, status):
    """Jauge « caisse du village » (pas de chiffres : niveau visuel seulement)."""
    Wg, Hg = 780, 226
    im = Image.new("RGBA", (Wg + 12, Hg + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rounded(d, (6, 12, Wg + 6, Hg + 12), 26, (20, 12, 36, 140))
    rounded(d, (0, 0, Wg, Hg), 26, (255, 252, 244, 255), outline=INK, width=7)
    d.ellipse((26, 26, 26 + 74, 26 + 74), fill=(255, 213, 74), outline=INK, width=6)
    d.ellipse((44, 44, 44 + 38, 44 + 38), outline=(214, 150, 40), width=6)
    f = fonts.get(46)
    b = f.getbbox(g["label"])
    d.text((124 - b[0], 63 - (b[3] - b[1]) / 2 - b[1]), g["label"], font=f, fill=INK)
    x0, x1, y0, y1 = 30, Wg - 30, 116, 156
    rounded(d, (x0, y0, x1, y1), 12, (226, 220, 210), outline=INK, width=5)
    fw = int((x1 - x0 - 10) * max(0.0, min(1.0, fill)))
    if fw > 6:
        col = (255, 93, 93) if fill < 0.15 else (255, 190, 60)
        rounded(d, (x0 + 5, y0 + 5, x0 + 5 + fw, y1 - 5), 8, col)
    if status:
        txt, color, blink = status
        if not blink or int(t * 3) % 2 == 0:
            fs = fonts.get(40)
            bs = fs.getbbox(txt)
            rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
            d.text(((Wg - (bs[2] - bs[0])) / 2 - bs[0], 192 - (bs[3] - bs[1]) / 2 - bs[1]), txt, font=fs, fill=rgb)
    return im


def interp_keys(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            x = (t - ta) / max(1e-6, tb - ta)
            x = x * x * (3 - 2 * x)
            return va + (vb - va) * x
    return keys[-1][1]


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    ap.add_argument("--limit", type=float, help="ne monter que les N premières secondes (test)")
    ap.add_argument("--hd", action="store_true", help="images natives 1080x1920 (RENDERS/<EP>/frames_hd)")
    ap.add_argument("--frames-dir", help="dossier d'images (sous RENDERS/<EP>/) ; avec --hd, les images basse "
                                         "résolution qu'il contient sont agrandies (NEAREST) — version mixte")
    a = ap.parse_args()
    ep = a.episode
    cfg = st.load_json(paths.PROJECT_CONFIG)
    man = st.load_json(paths.episode_dir(ep) / "episode.json")
    fps = man["fps"]
    hd = cfg["render_hd"] if a.hd else None
    frames_dir = paths.RENDERS / ep / (a.frames_dir or (hd["frames_dir"] if hd else "frames"))
    tracks = st.load_json(paths.episode_dir(ep) / "tracks.json")["tracks"]
    sel_p = paths.AUDIO / "VOICES" / ep / "voice_selection.json"
    final = sel_p.exists()
    total = man["duration_s"]
    voice = None
    drift = []
    if final:
        sel = st.load_json(sel_p)
        vinfo = sel["voice"]
        voice, words, vend, drift = build_voice(sel, total + 15)
        total = min(max(total, vend + 3.0), man["max_duration_s"])
    else:
        words = estimate_words(man)
    if a.limit:
        total = min(total, a.limit)
    nframes = int(round(total * fps))
    chunks = chunk_words(words)
    hidden = man.get("subtitles_hidden", [])
    chunks_vis = [c for c in chunks if not any(h0 <= c["t0"] < h1 for h0, h1 in hidden)]
    tag = "FINAL" if final else "APERCU_SANS_VOIX"
    if hd:
        tag += "_MIXTE" if a.frames_dir else "_HD"   # ne remplace jamais un autre export
    if a.limit:
        tag += "_TEST"        # un montage partiel ne porte jamais le nom FINAL seul
    outdir = paths.EXPORTS / ep
    outdir.mkdir(parents=True, exist_ok=True)
    with open(outdir / f"PIXELVIL_{ep}_{tag}.srt", "w", encoding="utf-8") as fsrt:
        for k, c in enumerate(chunks, 1):
            fsrt.write(f"{k}\n{srt_time(c['t0'])} --> {srt_time(c['t1'])}\n{' '.join(w['w'] for w in c['words'])}\n\n")

    audio = mix_audio(ep, man, cfg, total, voice)

    fonts = Fonts(cfg)
    sky = Sky(W // LW if hd else 1)
    titles = []
    for tt in man["titles"]:
        if tt["style"] == "logo":
            titles.append((tt, None))
            continue
        colors = [WHITE, YELLOW] if tt["style"] == "hook" else [YELLOW, WHITE]
        titles.append((tt, text_block(fonts, tt["text"], 104 if tt["style"] == "hook" else 112, stroke=12,
                                      line_colors=colors[: tt["text"].count("\n") + 1])))
    labels = []
    for lb in man["labels"]:
        li = label_img(fonts, lb["num"], lb["text"], lb["color"])
        if lb.get("scale", 1.0) != 1.0:
            li = li.resize((int(li.width * lb["scale"]), int(li.height * lb["scale"])), Image.LANCZOS)
        labels.append((lb, li))
    bubbles = [(bb, bubble_img(fonts, bb["text"])) for bb in man["bubbles"]]
    badge = badge_img(fonts, f"PIXELVIL · ÉPISODE {int(ep[2:])}")
    cta_spec = man.get("cta", {"t0": 71.5, "text": "RÉPONDS 1, 2 OU 3\nEN COMMENTAIRE !"})
    cta = text_block(fonts, cta_spec["text"], 54, stroke=8, line_colors=[WHITE, YELLOW])
    ccs = man.get("comment_cards") or ([man["comment_card"]] if man.get("comment_card") else [])
    cc_imgs = [(cc, comment_card_img(fonts, cc)) for cc in ccs]
    gauge = man.get("gauge")
    preview_tag = None if final else badge_img(fonts, "APERÇU SANS VOIX — NE PAS PUBLIER")

    out = outdir / f"PIXELVIL_{ep}_{tag}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                           "-i", str(audio), "-map", "0:v", "-map", "1:a",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-profile:v", "high", "-level", "4.1", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                           "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    nrend = len(tracks[next(iter(tracks))])
    last_img = None
    for i in range(nframes):
        t = i / fps
        fidx = min(i + 1, nrend)
        fp = frames_dir / f"{fidx:04d}.png"
        if fp.exists():
            last_img = Image.open(fp).convert("RGBA")
            if hd and last_img.size != (W, H):                 # image basse résolution dans une version mixte
                last_img = last_img.resize((W, H), Image.NEAREST)
        elif last_img is None:
            raise SystemExit(f"Image manquante : {fp}")
        low = sky.frame(t)
        low.alpha_composite(last_img)
        low = ImageEnhance.Color(low.convert("RGB")).enhance(1.08).convert("RGBA")
        canvas = low if low.size == (W, H) else low.resize((W, H), Image.NEAREST)
        tr = {k: v[fidx - 1] for k, v in tracks.items()}

        # étiquettes de vote (suivent les bâtiments en 3D)
        for lb, img in labels:
            if t >= lb["t0"] and t <= lb.get("t1", 1e9):
                x, y, vis = tr[lb["track"]]
                if not vis:
                    continue
                px = min(max(x * W, img.width / 2 + 40), W - img.width / 2 - 170)
                py = min(max((1 - y) * H - img.height / 2, 330), 1180)
                fade = min(1, (lb["t1"] - t) / 0.2) if "t1" in lb else 1
                paste_center(canvas, img, px, py + 3 * math.sin(t * 3 + px), pop_factor(t - lb["t0"]), fade)
        for bb, img in bubbles:
            if bb["t0"] <= t <= bb["t1"]:
                x, y, vis = tr[bb["track"]]
                paste_center(canvas, img, x * W + 40, (1 - y) * H - img.height / 2 - 30 + 6 * math.sin(t * 5),
                             pop_factor(t - bb["t0"], 0.22), min(1, (bb["t1"] - t) / 0.12))
        if 3.2 <= t <= 11.5:
            paste_center(canvas, badge, 60 + badge.width / 2, 250, pop_factor(t - 3.2),
                         min(1, (11.5 - t) / 0.25))
        for tt, img in titles:
            if tt["t0"] <= t <= tt["t1"]:
                alpha = min(1, (tt["t1"] - t) / 0.2) if tt["t1"] < total - 0.1 else 1
                if tt["style"] == "logo":
                    lg = logo_img(fonts, t - tt["t0"])
                    paste_center(canvas, lg, W / 2, 1255, pop_factor(t - tt["t0"], 0.35), alpha)
                else:
                    cy = 420 if tt["style"] != "hook" else 470
                    paste_center(canvas, img, W / 2, cy, pop_factor(t - tt["t0"]), alpha)
        for cc, cc_img in cc_imgs:
            if cc["t0"] <= t <= cc["t1"]:
                paste_center(canvas, cc_img, W / 2, cc.get("y", 760) + 4 * math.sin(t * 2.2),
                             pop_factor(t - cc["t0"], 0.35), min(1, (cc["t1"] - t) / 0.25))
        if gauge and gauge["t0"] <= t <= gauge["t1"]:
            # fenêtres d'affichage = [t0, t1] moins les plages "hidden" (ex. gros plan à ne pas masquer)
            wins, start = [], gauge["t0"]
            for h0, h1 in sorted(gauge.get("hidden", [])):
                wins.append((start, h0))
                start = h1
            wins.append((start, gauge["t1"]))
            win = next(((a0, a1) for a0, a1 in wins if a0 <= t <= a1), None)
            if win:
                st_ = next(((s_[2], s_[3], s_[4]) for s_ in gauge.get("status", []) if s_[0] <= t <= s_[1]), None)
                gi = gauge_img(fonts, gauge, interp_keys(gauge["keys"], t), t, st_)
                paste_center(canvas, gi, W / 2, gauge.get("y", 680), pop_factor(t - win[0], 0.3),
                             min(1, (win[1] - t) / 0.25))
        if t >= cta_spec["t0"]:
            paste_center(canvas, cta, W / 2, 1495, pop_factor(t - cta_spec["t0"]))
        for c in chunks_vis:
            if c["t0"] <= t <= c["t1"]:
                draw_subtitle(canvas, fonts, c, t)
                break
        if preview_tag is not None:
            canvas.alpha_composite(preview_tag, (W - preview_tag.width - 30, 30))
        ff.stdin.write(canvas.convert("RGB").tobytes())
        if i % 240 == 0:
            print(f"[montage] {t:5.1f}s / {total:.1f}s", flush=True)
    ff.stdin.close()
    ff.wait()
    st.save_json(outdir / f"{ep}_edit_report.json",
                 {"episode": ep, "version": tag, "output": str(out.relative_to(paths.ROOT)), "duration_s": total,
                  "frames": nframes, "fps": fps, "voice": vinfo["name"] if final else None,
                  "voice_id": vinfo.get("voice_id") if final else None, "voice_provider": vinfo.get("provider") if final else None,
                  "voice_drift_s": drift, "subtitle_chunks": len(chunks)})
    print("OK ->", out)


if __name__ == "__main__":
    main()

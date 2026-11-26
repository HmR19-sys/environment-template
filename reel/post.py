"""Composite 2D overlays (labels, subtitles, journey bar, flashes) + grain and vignette, then encode.

    python3 reel/post.py --src frames --dst renders/post [--frames a-b] [--jobs 4]
    python3 reel/post.py --encode --dst renders/post --out renders/sugar_reel.mp4
"""

import argparse
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from reel import timeline as T  # noqa: E402
from reel import overlays as O  # noqa: E402

FONT_BN = os.path.join(HERE, "fonts", "NotoSansBengali-Black-bengali.ttf")
FONT_LA = os.path.join(HERE, "fonts", "NotoSansBengali-Black-latin.ttf")
FONT_SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
try:
    from fontTools.ttLib import TTFont as _TT
    _LA_CMAP = set(_TT(FONT_LA).getBestCmap())
except Exception:  # pragma: no cover
    _LA_CMAP = set(range(32, 127))
AUDIO = os.environ.get("VO", "/root/.claude/uploads/70963e05-c624-5d61-afc5-83a54ca44cc2/ddd80806-lv_0_20261126221952.mp3")
_FONTS = {}


def font(kind, size):
    k = (kind, size)
    if k not in _FONTS:
        path = {"bn": FONT_BN, "la": FONT_LA, "sym": FONT_SYM}[kind]
        _FONTS[k] = ImageFont.truetype(path, int(size * (0.9 if kind == "sym" else 1.0)),
                                       layout_engine=ImageFont.Layout.RAQM)
    return _FONTS[k]


def runs(text):
    out = []
    for ch in text:
        if 0x0980 <= ord(ch) <= 0x09FF or ch in "\u200c\u200d":
            key = "bn"
        elif ord(ch) in _LA_CMAP:
            key = "la"
        else:
            key = "sym"
        if ch == " " and out:
            key = out[-1][0] if out[-1][0] != "sym" else "la"
        if out and out[-1][0] == key:
            out[-1][1] += ch
        else:
            out.append([key, ch])
    return out


def hexrgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def text_width(text, size):
    return sum(font(k, size).getlength(t) for k, t in runs(text))


def draw_text(img, text, cx, cy, size, color, stroke, shadow=True, scale=1.0, colors=None):
    """Draw text centred at (cx, cy) on RGBA img with stroke + drop shadow, optional per-word colours."""
    s = size * scale
    if s < 4:
        return
    s = int(round(s))
    st = max(1, int(round(stroke * scale)))
    words = text.split(" ")
    if colors is None:
        colors = [color] * len(words)
    w = text_width(text, s)
    pad = st * 4 + 12
    layer = Image.new("RGBA", (int(w) + pad * 2, int(s * 1.9) + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    x = pad
    y = pad
    space = font("bn", s).getlength(" ")
    for wi, wd in enumerate(words):
        for k, t in runs(wd):
            f = font(k, s)
            d.text((x, y), t, font=f, fill=hexrgb(colors[wi]), stroke_width=st, stroke_fill=hexrgb("#1A1A24"))
            if shadow:
                ds.text((x, y), t, font=f, fill=(0, 0, 0, 102), stroke_width=st, stroke_fill=(0, 0, 0, 102))
            x += f.getlength(t)
        x += space
    bbox = layer.getbbox()
    off = int(round(4 * scale))
    px = int(cx - layer.width / 2)
    py = int(cy - (pad + s * 0.62))
    if shadow:
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(1, 2 * scale))), (px + off, py + off))
    img.alpha_composite(layer, (px, py))


def pop_scale(f, start, dur=8):
    t = (f - start) / dur
    if t < 0:
        return 0.0
    if t >= 1:
        return 1.0
    if t < 0.6:
        return 0.8 + (1.08 - 0.8) * (1 - (1 - t / 0.6) ** 3)
    return 1.08 + (1.0 - 1.08) * ((t - 0.6) / 0.4)


# --------------------------------------------------------------------------- subtitles


def subtitle_chunks():
    """2-3 word chunks; break at punctuation first, merge tiny clauses, balance long ones."""
    chunks = []
    for sid, sc in T.SCENES.items():
        clauses, cur = [], []
        for w, f in sc["words"]:
            cur.append((w, f))
            if w.rstrip('"')[-1:] in ",।?!:":
                clauses.append(cur)
                cur = []
        if cur:
            clauses.append(cur)
        merged = []
        for cl in clauses:
            if merged and len(merged[-1]) + len(cl) <= 3:
                merged[-1] = merged[-1] + cl
            else:
                merged.append(cl)
        for cl in merged:
            n = len(cl)
            if n <= 3:
                chunks.append((sid, cl))
                continue
            k = -(-n // 3)
            sizes = [n // k + (1 if i < n % k else 0) for i in range(k)]
            parts, at = [], 0
            for sz in sizes:
                parts.append(cl[at:at + sz])
                at += sz
            for p_ in parts:
                chunks.append((sid, p_))
    out = []
    for i, (sid, ws) in enumerate(chunks):
        start = ws[0][1] - 1
        if i + 1 < len(chunks) and chunks[i + 1][0] == sid:
            end = chunks[i + 1][1][0][1] - 2
        else:
            end = min(T.SCENES[sid]["speech_end"] + 8, T.SCENES[sid]["end"])
        out.append(dict(sid=sid, words=ws, start=start, end=end))
    return out


SUBS = subtitle_chunks()


def strip_punct(w):
    return w.rstrip(",।?!:")


# --------------------------------------------------------------------------- journey bar strip

STAGES = ["দিন ১", "দিন ৩", "সপ্তাহ ১", "সপ্তাহ ৪", "মাস ৩"]


def journey(img, f, start, nodes, color, scale):
    t = min(1.0, (f - start) / 10)
    if t <= 0:
        return
    W = img.width
    d = ImageDraw.Draw(img)
    x0, x1 = int(150 * scale), int(930 * scale)
    y = int(120 * scale)
    h = int(30 * scale)
    a = int(235 * min(1, t * 2))
    d.rounded_rectangle((x0 - 6 * scale, y - h / 2 - 6 * scale, x1 + 6 * scale, y + h / 2 + 6 * scale),
                        radius=h, fill=(26, 26, 36, a))
    d.rounded_rectangle((x0, y - h / 2, x1, y + h / 2), radius=h // 2, fill=(60, 70, 110, a),
                        outline=(201, 162, 74, a), width=max(1, int(3 * scale)))
    xs = [x0 + (x1 - x0) * (0.06 + 0.88 * i / 4) for i in range(5)]
    fill_to = xs[nodes - 1] if nodes > 0 else x0
    prev = xs[nodes - 2] if nodes > 1 else x0
    fx = prev + (fill_to - prev) * (1 - (1 - t) ** 3)
    c = hexrgb(color, a)
    d.rounded_rectangle((x0 + 3 * scale, y - h / 2 + 4 * scale, fx, y + h / 2 - 4 * scale), radius=h // 2, fill=c)
    fs = int(26 * scale)
    for i, x in enumerate(xs):
        lit = i < nodes
        r = int(17 * scale)
        if i == nodes - 1:
            k = max(0.0, math.sin(math.pi * min(1, (f - start - 8) / 12))) if f - start >= 8 else 0
            r = int(r * (1 + 0.35 * k))
        d.ellipse((x - r - 3 * scale, y - r - 3 * scale, x + r + 3 * scale, y + r + 3 * scale),
                  fill=(201, 162, 74, a))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c if lit else (90, 90, 112, a))
        if fs >= 6:
            tw = text_width(STAGES[i], fs)
            col = "#FFFFFF" if lit else "#9AA0B8"
            for k_, t_ in runs(STAGES[i]):
                pass
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((x - tw / 2, y + 22 * scale), STAGES[i], font=font("bn", fs),
                                     fill=hexrgb(col, a), stroke_width=max(1, int(3 * scale)),
                                     stroke_fill=(26, 26, 36, a))
            img.alpha_composite(lay)


# --------------------------------------------------------------------------- frame compositing

_VIG = {}


def vignette(w, h):
    k = (w, h)
    if k not in _VIG:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx - w / 2) / (w / 2)
        ny = (yy - h / 2) / (h / 2)
        r = np.sqrt(nx * nx + ny * ny) / math.sqrt(2)
        _VIG[k] = (1 - 0.25 * np.clip(r, 0, 1) ** 2.2)[..., None]
    return _VIG[k]


def compose(args):
    f, src, dst = args
    p = os.path.join(src, "frame_%04d.png" % f)
    if not os.path.exists(p):
        return f, False
    base = Image.open(p).convert("RGBA")
    if base.width >= 700 and base.width != 1080:
        base = base.resize((1080, 1920), Image.LANCZOS)
    scale = base.width / 1080.0
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    # journey bar
    for a, b, n, col in O.JOURNEY:
        if a <= f <= b:
            journey(ov, f, a, n, col, scale)
    # labels
    for lab in O.LABELS:
        end = lab["end"] if lab["end"] is not None else (T.SCENES[lab["scene"]]["end"] if lab["scene"] else lab["f"] + 60)
        if lab["f"] <= f <= end:
            k = pop_scale(f, lab["f"])
            if end - f < 4:
                k *= max(0.0, (end - f + 1) / 5)
            stroke = 8 if lab["size"] >= 90 else 7
            draw_text(ov, lab["text"], lab["x"] * scale, lab["y"] * scale, lab["size"], lab["color"], stroke,
                      scale=scale * k)
    # subtitles
    for ch in SUBS:
        if ch["start"] <= f <= ch["end"]:
            ws = [strip_punct(w) for w, _ in ch["words"]]
            cols = []
            for i, (w, wf) in enumerate(ch["words"]):
                nxt = ch["words"][i + 1][1] if i + 1 < len(ch["words"]) else 10 ** 9
                cols.append(O.GOLD if wf <= f < nxt else O.WHITE)
            y = O.SUB_Y.get(ch["sid"], 1180)
            k = pop_scale(f, ch["start"], 5)
            k = 0.92 + 0.08 * k if k > 0 else 0
            draw_text(ov, " ".join(ws), 540 * scale, y * scale, 72, O.WHITE, 7, scale=scale * k, colors=cols)
    img = Image.alpha_composite(base, ov).convert("RGB")
    arr = np.asarray(img).astype(np.float32) / 255.0
    # flashes
    for fr, dur, st in O.FLASHES:
        if fr <= f < fr + dur:
            arr = arr * (1 - st) + st
    arr = arr * vignette(arr.shape[1], arr.shape[0])
    rng = np.random.default_rng(f)
    arr = arr + rng.normal(0, 0.02, arr.shape[:2])[..., None].astype(np.float32) * 0.6
    out = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
    os.makedirs(dst, exist_ok=True)
    Image.fromarray(out).save(os.path.join(dst, "frame_%04d.png" % f), compress_level=1)
    return f, True


def encode(dst, out, fps=30):
    n = T.TOTAL_FRAMES
    cmd = ["ffmpeg", "-y", "-framerate", str(fps), "-i", os.path.join(dst, "frame_%04d.png"), "-i", AUDIO,
           "-filter_complex", "[1:a]atrim=0:%.3f,afade=t=out:st=%.3f:d=0.25,apad[a]" % (T.END_TIME, T.END_TIME - 0.25),
           "-map", "0:v", "-map", "[a]", "-frames:v", str(n), "-c:v", "libx264", "-preset", "slow", "-crf", "17",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    print(" ".join(cmd))
    subprocess.check_call(cmd)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.join(os.path.dirname(HERE), "frames"))
    ap.add_argument("--dst", default=os.path.join(os.path.dirname(HERE), "renders", "post"))
    ap.add_argument("--frames", default=None)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--encode", action="store_true")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(HERE), "renders", "sugar_reel.mp4"))
    a = ap.parse_args()
    if a.encode:
        encode(a.dst, a.out)
        return
    lo, hi = 1, T.TOTAL_FRAMES
    if a.frames:
        lo, hi = (int(x) for x in a.frames.split("-"))
    jobs = [(f, a.src, a.dst) for f in range(lo, hi + 1)]
    with Pool(a.jobs) as p:
        done = sum(ok for _, ok in p.imap_unordered(compose, jobs, chunksize=4))
    print("composited", done, "frames")


if __name__ == "__main__":
    main()

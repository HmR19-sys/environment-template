"""Shape Bengali (and Latin) strings with HarfBuzz and dump glyph outlines as JSON.

Blender's own text objects cannot shape Bengali (pre-base vowel signs and
conjuncts come out wrong), so 3D text is built from these outlines instead.

Run with the system Python that has uharfbuzz + fontTools installed:
    python3 shape_text.py in.json out.json
in.json is a list of strings; out.json maps each string to
{"contours": [[[x, y, hx1, hy1, hx2, hy2], ...], ...], "width": w, "height": h}
where each point is a cubic bezier knot with its left/right handles, in em units
(1.0 = font size), baseline at y=0.
"""

import json
import os
import sys

import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(os.path.dirname(HERE), "fonts")
FONTS = {
    "bn": os.path.join(FONT_DIR, "NotoSansBengali-Black-bengali.ttf"),
    "la": os.path.join(FONT_DIR, "NotoSansBengali-Black-latin.ttf"),
}


class _Font:
    def __init__(self, path):
        data = open(path, "rb").read()
        self.face = hb.Face(data)
        self.font = hb.Font(self.face)
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upem = self.tt["head"].unitsPerEm
        self.cmap = self.tt.getBestCmap()


class CubicPen(BasePen):
    """Collect contours as lists of cubic segments."""

    def __init__(self, glyphset, ox, oy, s):
        super().__init__(glyphset)
        self.ox, self.oy, self.s = ox, oy, s
        self.contours = []
        self.cur = None

    def _p(self, pt):
        return ((pt[0] + self.ox) * self.s, (pt[1] + self.oy) * self.s)

    def _moveTo(self, pt):
        self.cur = [[self._p(pt), None, None]]  # point, left handle, right handle

    def _lineTo(self, pt):
        p0 = self.cur[-1][0]
        p1 = self._p(pt)
        self.cur[-1][2] = p0
        self.cur.append([p1, p1, None])

    def _curveToOne(self, p1, p2, p3):
        self.cur[-1][2] = self._p(p1)
        self.cur.append([self._p(p3), self._p(p2), None])

    def _closePath(self):
        c = self.cur
        if len(c) > 1 and abs(c[-1][0][0] - c[0][0][0]) < 1e-9 and abs(c[-1][0][1] - c[0][0][1]) < 1e-9:
            c[0][1] = c[-1][1]
            c.pop()
        if c[0][1] is None:
            c[0][1] = c[0][0]
        if c[-1][2] is None:
            c[-1][2] = c[-1][0]
        for k in c:
            if k[1] is None:
                k[1] = k[0]
            if k[2] is None:
                k[2] = k[0]
        self.contours.append([[k[0][0], k[0][1], k[1][0], k[1][1], k[2][0], k[2][1]] for k in c])
        self.cur = None

    _endPath = _closePath


def _runs(text, fonts):
    runs = []
    for ch in text:
        key = "bn" if (0x0980 <= ord(ch) <= 0x09FF or ch in "‌‍।॥") else "la"
        if ch == " ":
            key = runs[-1][0] if runs else "bn"
        if runs and runs[-1][0] == key:
            runs[-1][1] += ch
        else:
            runs.append([key, ch])
    return runs


def shape(text, fonts):
    x = 0.0
    contours = []
    glyphs = []
    for key, chunk in _runs(text, fonts):
        f = fonts[key]
        buf = hb.Buffer()
        buf.add_str(chunk)
        buf.guess_segment_properties()
        hb.shape(f.font, buf, {"kern": True, "liga": True})
        s = 1.0 / f.upem
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            name = f.order[info.codepoint]
            pen = CubicPen(f.gs, 0, 0, s)
            pen.ox = x / s + pos.x_offset
            pen.oy = pos.y_offset
            f.gs[name].draw(pen)
            contours.extend(pen.contours)
            if pen.contours:
                glyphs.append(pen.contours)
            x += pos.x_advance * s
    return {"contours": contours, "glyphs": glyphs, "width": x}


def main():
    strings = json.load(open(sys.argv[1], encoding="utf-8"))
    fonts = {k: _Font(p) for k, p in FONTS.items()}
    out = {s: shape(s, fonts) for s in strings}
    json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()

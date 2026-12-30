#!/usr/bin/env python3
"""Draw every article and announcement thumbnail in code, in the journal's house style.

One recognisable object per article, large and centred on a plain paper, with
Leap yellow marking the finding. Built or digital things are drawn in chunky
pixels; things that need a curve or a taper are drawn clean. The rules, and
the prompt that applies them to a new article, are in
prompts/thumbnails/. Each function's docstring says what its picture
shows. For a new article, scripts/new-thumbnail.sh starts Claude Code on it.

Two more ways of drawing came with the three-option prompt of 2026-12-30:
Scene, for a fuller picture that needs chunky pixels and clean shapes on one
canvas, and Found, for a picture that starts from a real, open-licence map,
satellite view or old chart (scripts/thumblib.py fetches and recolours it; the
fetched files are cached in _cache/thumbnails/, so a redraw needs the network
only the first time).

Each article gets two files, each composed for its own shape:

  thumbnail-square.png   1600 x 1600, square: the one the site shows,
                         everywhere and at every width
  thumbnail.png          1600 x 900, wide: only for link-preview cards in
                         chat and social apps

There used to be a third, thumbnail-tall.png (1200 x 1600). It was dropped
because one square is simpler to draw, to check and to lay out than three
shapes. The older drawing functions still have a tall branch; it is left in
place, unused, and WRITTEN below is what keeps it from being saved.

Run with the project's virtualenv:

  .venv/bin/python scripts/make-thumbnails.py                 # all
  .venv/bin/python scripts/make-thumbnails.py --only parks    # one
  .venv/bin/python scripts/make-thumbnails.py --out /tmp/x    # previews
"""
import argparse
import math
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import thumblib  # noqa: E402  (found pictures: fetch, recolour, draw)

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
TAU = 2 * math.pi
SS = 2                                    # drawn at 2x, reduced with LANCZOS

# paper: ground, main shapes, middle shade, pale shade
PAPERS = {
    "beige": ("#F1E9D6", "#161615", "#C3B797", "#DDD2B8"),
    "sage": ("#CFDDD0", "#161615", "#94AC99", "#B7CAB9"),
    "blush": ("#F3D6CC", "#161615", "#CF9D90", "#E4BCB0"),
    "black": ("#161615", "#FFF3DC", "#8B8677", "#34332F"),    # night only
}
YELLOW = "#FFCE00"
SHAPES = {"wide": ("thumbnail.png", (1600, 900)),
          "square": ("thumbnail-square.png", (1600, 1600)),
          "tall": ("thumbnail-tall.png", (1200, 1600))}
WRITTEN = ("wide", "square")              # the tall shape is no longer saved


class Clean:
    """Smooth shapes. Colours: g ground, m main, s middle, q pale, y yellow,
    or (a, b, t) for a blend of two."""

    def __init__(self, shape, paper):
        self.w, self.h = SHAPES[shape][1]
        self.wide, self.square, self.tall = (shape == s for s in SHAPES)
        self.cx, self.cy = self.w / 2, self.h / 2
        rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
        self.pal = dict(zip("gmsqy", map(rgb, (*PAPERS[paper], YELLOW))))
        self.im = Image.new("RGB", (self.w * SS, self.h * SS), self.pal["g"])
        self.d = ImageDraw.Draw(self.im)

    def col(self, k):
        if isinstance(k, str):
            return self.pal[k]
        return tuple(round(a + (b - a) * k[2]) for a, b in zip(self.pal[k[0]], self.pal[k[1]]))

    def dot(self, x, y, r, k="m"):
        self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=self.col(k))

    def poly(self, pts, k="m"):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=self.col(k))

    def line(self, pts, w, k="m"):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=self.col(k), width=round(w * SS))
        for x, y in pts:
            self.dot(x, y, w / 2, k)

    def image(self):
        return self.im.resize((self.w, self.h), Image.LANCZOS)


class Pixel(Clean):
    """A grid of 25-unit pixels: 64 x 36 wide, 64 x 64 square, 48 x 64 tall.
    shift moves the whole picture half a pixel, to centre an odd width."""
    U = 25

    def __init__(self, shape, paper):
        super().__init__(shape, paper)
        self.cols, self.rows = self.w // self.U, self.h // self.U
        self.im = Image.new("RGB", (self.cols + 1, self.rows + 1), self.pal["g"])
        self.shift = (0, 0)

    def box(self, x, y, w=1, h=1, k="m"):
        self.im.paste(self.col(k), (x, y, x + w, y + h))

    def path(self, pts, k="m", t=1, step=1):
        done = 0
        for (a, b), (c, d) in zip(pts, pts[1:]):
            n = max(abs(c - a), abs(d - b), 1)
            for i in range(n + 1):
                if (done + i) % step == 0:
                    self.box(round(a + (c - a) * i / n + 1e-6), round(b + (d - b) * i / n + 1e-6), t, t, k)
            done += n

    def image(self):
        big = self.im.resize(((self.cols + 1) * self.U, (self.rows + 1) * self.U), Image.NEAREST)
        x, y = (12 * s for s in self.shift)
        return big.crop((x, y, x + self.w, y + self.h))


class Fine(Pixel):
    """The same pixel board with 20-unit pixels: 80 x 80 square, 80 x 45 wide.
    For a full scene that needs the extra cells; the pixels still read as
    pixels on a card."""
    U = 20


class Scene(Clean):
    """One canvas for both ways of drawing, for a fuller picture: clean shapes
    in units (1600 wide), and chunky pixels in cells of 25 units (64 x 64
    square, 64 x 36 wide), in any order."""
    U = 25

    def box(self, x, y, w=1, h=1, k="m"):
        u = self.U * SS
        self.d.rectangle([x * u, y * u, (x + w) * u - 1, (y + h) * u - 1], fill=self.col(k))

    def path(self, pts, k="m", t=1, step=1):
        done = 0
        for (a, b), (c, d) in zip(pts, pts[1:]):
            n = max(abs(c - a), abs(d - b), 1)
            for i in range(n + 1):
                if (done + i) % step == 0:
                    self.box(round(a + (c - a) * i / n + 1e-6), round(b + (d - b) * i / n + 1e-6), t, t, k)
            done += n

    def sprite(self, x, y, rows):
        """rows of characters: m main, s middle, q pale, y yellow, g ground; others skip."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in "msqyg":
                    self.box(x + i, y + j, 1, 1, ch)

    def oval(self, cx, cy, rx, ry, k="m"):
        self.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=self.col(k))


class Found(thumblib.Board):
    """A picture that starts from a real one: thumblib's Board, with the same
    colour letters as Pixel and Clean. A drawing function fetches the picture
    into self.work (the article's folder under _cache/thumbnails/), recolours
    it into the paper, lays it with ground(), and draws on top. Rules and
    recipe: the top of scripts/thumblib.py."""
    work = None                           # set by make()


# ---- geometry ---------------------------------------------------------------
def smooth(pts, k=18):
    """Catmull-Rom curve through pts."""
    p = np.asarray(pts, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, k, endpoint=False)[:, None]
    out = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
           for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack([*out, p[-1:]])


def voronoi(pts, lo, hi):
    """Voronoi cell of each point, by clipping a box with the bisectors."""
    cells = []
    for i, p in enumerate(pts):
        poly = [(lo, lo), (hi, lo), (hi, hi), (lo, hi)]
        for j, q in enumerate(pts):
            if i == j or abs(q[0] - p[0]) + abs(q[1] - p[1]) > 900:
                continue
            a, b = q[0] - p[0], q[1] - p[1]
            c = (q[0] ** 2 + q[1] ** 2 - p[0] ** 2 - p[1] ** 2) / 2
            out = []
            for prv, cur in zip([poly[-1], *poly], poly):
                dc, dp = a * cur[0] + b * cur[1] - c, a * prv[0] + b * prv[1] - c
                if (dc <= 0) != (dp <= 0):
                    t = dp / (dp - dc)
                    out.append((prv[0] + t * (cur[0] - prv[0]), prv[1] + t * (cur[1] - prv[1])))
                if dc <= 0:
                    out.append(cur)
            poly = out
            if len(poly) < 3:
                break
        cells.append(poly)
    return cells


def inside(poly, x, y):
    hit = False
    for (xi, yi), (xj, yj) in zip(poly, [poly[-1], *poly]):
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            hit = not hit
    return hit


# ---- the pictures -----------------------------------------------------------
def platform(a):
    """A web page: text, code, and the live chart it makes, under a cursor."""
    if a.square:
        a.box(6, 5, 52, 54); a.box(7, 10, 50, 48, "g")
        top, head, text, code, chart, bars = 7, (11, 14, 24, 3), (11, 20, (42, 37, 40)), (11, 49), (11, 27, 42, 19), (13, 44, 6, (5, 8, 11, 15), 8)
        tip = (47, 34)
    elif a.tall:
        a.box(3, 3, 42, 58); a.box(4, 8, 40, 52, "g")
        top, head, text, code, chart, bars = 5, (8, 12, 20, 3), (8, 18, (32, 28, 30, 21)), (8, 51), (8, 28, 32, 20), (10, 46, 4, (5, 8, 11, 15), 6)
        tip = (35, 36)
    else:
        a.box(8, 2, 48, 32); a.box(9, 6, 46, 27, "g")
        top, head, text, code, chart, bars = 3, (12, 9, 14, 2), (12, 13, (14, 12, 14, 9)), (12, 23), (29, 9, 23, 21), (30, 28, 3, (5, 8, 11, 15), 4)
        tip = (46, 18)
    for i in range(3):
        a.box(head[0] - 2 + i * 3, top, 2, 2, "y" if i == 0 else "g")
    a.box(*head)
    for i, w in enumerate(text[2]):
        a.box(text[0], text[1] + i * 2, w, 1, "s")
    for i, (ind, w) in enumerate(((0, 6), (2, 8), (2, 5), (0, 4))):
        a.box(code[0], code[1] + i * 2); a.box(code[0] + 2 + ind, code[1] + i * 2, w * (1 if a.wide else 2), 1)
    a.box(*chart, "y")
    for i, h in enumerate(bars[3]):
        a.box(bars[0] + i * bars[4], bars[1] - h, bars[2], h)
    arrow = ("X", "XX", "XXX", "XXXX", "XXXXX", "XXXXXX", "XXXXXXX", "XXXX", "X..XX", "...XX")
    on = [(tip[0] + i, tip[1] + j) for j, r in enumerate(arrow) for i, c in enumerate(r) if c == "X"]
    for x, y in on:
        a.box(x - 1, y - 1, 3, 3, "g")
    for x, y in on:
        a.box(x, y)


def renewable(a):
    """Sun over a solar array, between two turbines. The solid sun is the
    129 GW of solar every source counts; 34 dots and 8 smaller ones are the
    gigawatts only some do. The dotted turbine is wind that is missing from
    project records: they hold 31.3 GW of the official 59.2."""
    sx, sy, z, foot = ((800, 338, .84, 688) if a.wide else (800, 560, 1.12, 1165) if a.square else (600, 520, 1.12, 1190))
    a.dot(sx, sy, 262 * z, "y")
    for n, far, r, off in ((34, 315, 17, .5), (8, 376, 11, 1)):
        for i in range(n):
            t = TAU * (i + off) / n
            a.dot(sx + far * z * math.cos(t), sy + far * z * math.sin(t), r * z, "y")
    wide, deep = (560, 150) if a.wide else (640, 230) if a.square else (420, 200)
    at = lambda u, v: (a.cx + (u - .5) * (wide + wide * .34 * v), foot + v * deep)
    a.poly([at(0, 0), at(1, 0), at(1, 1), at(0, 1)])
    for i in range(1, 8):
        a.line([at(i / 8, 0), at(i / 8, 1)], 5, "g")
    for v in (.3, .63):
        a.line([at(0, v), at(1, v)], 5, "g")
    for x in (a.cx - wide * .36, a.cx + wide * .36):
        a.poly([(x - 9, foot + deep), (x + 9, foot + deep), (x + 9, a.h), (x - 9, a.h)])

    def mill(x, y, length, turn, solid):
        if solid:
            a.poly([(x - 9, y), (x + 9, y), (x + 17, a.h + 60), (x - 17, a.h + 60)])
        else:
            for j in range(1, int((a.h + 30 - y) / 30)):
                a.dot(x, y + j * 30, 8 + j * .25)
        for b in range(3):
            t = turn + b * TAU / 3
            u, n = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            if solid:
                a.poly([(x + u[0] * d + n[0] * w, y + u[1] * d + n[1] * w) for d, w in
                        ((14, -6), (length * .2, -19), (length, -3), (length, 3), (length * .2, 7), (14, 6))])
            else:
                for j in range(1, int((length - 6) / 27) + 1):
                    a.dot(x + u[0] * (6 + j * 27), y + u[1] * (6 + j * 27), 11 - 7 * (6 + j * 27) / length)
        a.dot(x, y, 20)
    if a.square:
        mill(250, 860, 300, -1.75, True); mill(1370, 940, 260, -1.45, False)
    elif a.tall:
        mill(196, 1080, 195, -1.65, True); mill(1010, 1130, 180, -1.45, False)
    else:
        mill(300, 318, 285, -1.25, True); mill(1335, 392, 240, -1.75, False)


def hansalpur(a):
    """Night lights around the plant: yellow at its centre, turning white and
    fading with distance. The fade is illustrative."""
    ph = np.random.default_rng(5).uniform(0, TAU, 6)
    z = 1 if a.wide else 1.3 if a.square else 1.15
    a.dot(a.cx, a.cy, 72 * z, "y")
    for k in range(1, 26):
        far = 70 + k * 47
        d = max(0, far - 110) / 45
        base, n = 18.5 * math.exp(-d / 6.5) + 1.2, max(6, round(TAU * far / 47))
        for i in range(n):
            t = TAU * (i + (k % 2) * .5) / n
            w = 1 + .10 * math.sin(2 * t + ph[0] + d * .12) + .07 * math.sin(3 * t + ph[1] - d * .2)
            f, g = min(1, max(0, (d - 2.5) / 4)), min(.85, max(0, (d - 5) / 12))
            a.dot(a.cx + z * far * math.cos(t), a.cy + z * far * math.sin(t), z * base * w,
                  ("y", "m", f) if g == 0 else ("m", "g", g))


def frontier(a):
    """A chip of 100 cells: Indian residents own 12 in every 100 frontier
    patents granted in India."""
    a.shift = (1, 0 if a.wide else 1)
    cell, x0, y0 = (2, 18, 3) if a.wide else (3, 13, 13) if a.square else (2, 10, 18)
    size = cell * 10 + 9
    left, top, side = x0 - 2, y0 - 2, size + 4
    ends_l, ends_r = (5, 2, 7, 3, 6, 1, 4, 2), (3, 6, 1, 5, 2, 7, 4, 2)
    for j in range(8):
        at = 3 + round(j * (side - 7) / 7)
        lo, hi = left - 1, left + side
        for ends, inner, sign, flips in ((ends_l, lo, -1, (0, 1)), (ends_r, hi, 1, (0, 1))):
            for flip in flips[:1 if a.wide else 2]:
                tip = ends[j] if sign < 0 else a.cols - ends[j]
                bend = 0 if a.tall and not flip else (-3, -2, -1, 0, 0, 1, 2, 2)[j]
                k = abs(bend)
                if a.tall and flip:                       # longer wires above and below
                    tip = ends[j] + 3 if sign < 0 else a.rows - ends[j] - 3
                    pts_lo, pts_hi = top - 1, top + side
                    inner = (pts_lo if sign < 0 else pts_hi) - top + left
                    tip += left - top
                near = inner + sign * (3 if a.wide else 2)
                pts = [(tip, bend), (near + sign * k, bend), (near, 0), (inner, 0)]
                if not a.wide and (near + sign * k - tip) * sign >= 0:
                    pts = [(tip, 0), (inner, 0)]
                pts = [(p, top + at + q) for p, q in pts]
                pts = [(q - top + left, p - left + top) for p, q in pts] if flip else pts
                a.path(pts, "s"); a.box(*pts[0])
    a.box(left, top, side, side); a.box(left + 1, top + 1, side - 2, side - 2, "g")
    own = {9: 4, 8: 3, 7: 3, 6: 2}
    for i in range(10):
        for j in range(10):
            a.box(x0 + i * (cell + 1), y0 + j * (cell + 1), cell, cell, "y" if i < own.get(j, 0) else "s")


def liquidity(a):
    """240 companies. The biggest tenth, the 24 large circles, have 85% of
    the area, as they have 85% of the trading. Sizes within each group are
    illustrative; the largest is yellow."""
    rng = np.random.default_rng(1120)
    big = np.array([1 / (i + 1.) ** .95 for i in range(24)])
    small = np.sort(rng.lognormal(0, .35, 216))[::-1]
    share = np.concatenate([.85 * big / big.sum(), .15 * small / small.sum()])
    area, sx, sy = (560000, 1.2, .72) if a.wide else (960000, 1, 1) if a.square else (740000, .74, 1.08)
    placed = []
    for i, r in enumerate(np.sqrt(share * area / math.pi)):
        gap, best = 12 if i < 24 else 9, None
        for _ in range(5000):
            t, d = rng.uniform(0, TAU), (620 if a.wide else 760) * math.sqrt(rng.random())
            x, y = d * math.cos(t) * sx, d * math.sin(t) * sy
            if abs(y) + r > a.cy - 25 or abs(x) + r > a.cx - 25:
                continue
            score = math.hypot(x / sx, y / sy)
            if best and score >= best[0]:
                continue
            if all((x - p) ** 2 + (y - q) ** 2 > (r + s + gap) ** 2 for p, q, s in placed):
                best = (score, x, y)
        placed.append((best[1], best[2], r))
        a.dot(a.cx + best[1], a.cy + best[2], r, "y" if i == 0 else "m" if i < 24 else "s")


def parks(a):
    """A park in a packed city, its yellow paths open to every street."""
    c, s = math.cos(math.radians(-7)), math.sin(math.radians(-7))
    at = lambda u, v: (a.cx + u * c - v * s, a.cy + u * s + v * c)
    hw, hh = (500, 262) if a.wide else (500, 472) if a.square else (375, 560)
    f, e = hh / 262, hw / 500
    for i in range(-9, 10):
        for j in range(-11, 12):
            u, v = i * 143, j * 105
            if abs(u) < hw + 50 and abs(v) < hh + 30:
                continue
            a.poly([at(u + p * 59.5, v + q * 40.5) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                   "s" if abs(u) < hw + 190 and abs(v) < hh + 140 else "q")
    paths = [[(-hw - 60, -90 * f), (-350 * e, -60 * f), (-90 * e, -20 * f), (150 * e, 62 * f), (290 * e, 58 * f), (hw + 60, 34 * f)],
             [(-190 * e, -hh - 50), (-205 * e, -120 * f), (-150 * e, 30 * f), (-96 * e, hh + 50)],
             [(100 * e, -hh - 50), (60 * e, -90 * f), (44 * e, 40 * f), (118 * e, hh + 50)],
             [(290 * e, 58 * f), (400 * e, 140 * f), (398 * e, hh + 50)]]
    paths = [smooth(p) for p in paths]
    line = np.vstack(paths)
    lx, ly, lw, lh = 335 * e, -112 * f, 118 * e, 72 * f
    rng, trees = np.random.default_rng(8), []
    for r0 in (34, 27, 20, 14):
        for _ in range(int(2600 * f)):
            u, v, r = rng.uniform(-hw, hw), rng.uniform(-hh, hh), r0 * rng.uniform(.9, 1.08)
            if (abs(u) > hw - r or abs(v) > hh - r or np.min(np.hypot(line[:, 0] - u, line[:, 1] - v)) < r + 17
                    or ((u - lx) / (lw + r + 8)) ** 2 + ((v - ly) / (lh + r + 8)) ** 2 < 1):
                continue
            if all(math.hypot(u - p, v - q) > r + t + 6 for p, q, t in trees):
                trees.append((u, v, r))
    for u, v, r in trees:
        a.dot(*at(u, v), r, ("m", "s", .3))
    a.poly([at(lx + lw * math.cos(t), ly + lh * math.sin(t)) for t in np.linspace(0, TAU, 60)], "q")
    for p in paths:
        a.line([at(*q) for q in p], 17, "y")


def land(a):
    """Land revenue pressed from the centre: yellow roads run out from a
    walled capital, and only the plots they reach, in dots, pay in full."""
    rng, pts = np.random.default_rng(3), [(800., 800.)]
    lo, hi = (200, 1400) if a.wide else (-100, 1700)
    for _ in range(40000):
        x, y = rng.uniform((-100, lo), (1700, hi))
        if all((x - p) ** 2 + (y - q) ** 2 > 150 ** 2 for p, q in pts):
            pts.append((x, y))
    roads = [math.radians(d) for d in (-14, 76, 166, 256, 31, 211)]
    base, dx, dy = roads[0], a.cx - 800, a.cy - 800

    def off(x, y):
        return min([abs((y - 800) * math.cos(t) - (x - 800) * math.sin(t)) for t in roads
                    if (x - 800) * math.cos(t) + (y - 800) * math.sin(t) > 0] + [1e9])

    def wall(x, y):
        return max(abs((x - 800) * math.cos(base) + (y - 800) * math.sin(base)),
                   abs((y - 800) * math.cos(base) - (x - 800) * math.sin(base)))
    for cell in voronoi(pts, -200., 1800.):
        q = np.asarray(cell, float)
        m = q.mean(0)
        plot, paid = [tuple(p) for p in m + (q - m) * .9], off(*m) < 72
        lie = rng.uniform(0, math.pi / 2)
        if wall(*m) > 60:
            a.poly([(x + dx, y + dy) for x, y in plot], "q")
        for i in range(-8, 9):
            for j in range(-8, 9):
                x = m[0] + 25 * (i * math.cos(lie) - j * math.sin(lie))
                y = m[1] + 25 * (i * math.sin(lie) + j * math.cos(lie))
                if paid and inside(plot, x, y) and off(x, y) > 28 and wall(x, y) > 150:
                    a.dot(x + dx, y + dy, 9.6)
    turn = lambda h: [(a.cx + u * math.cos(base) - v * math.sin(base), a.cy + u * math.sin(base) + v * math.cos(base))
                      for u, v in ((-h, -h), (h, -h), (h, h), (-h, h))]
    out = lambda t, d: (a.cx + d * math.cos(t), a.cy + d * math.sin(t))
    for t in roads:
        a.line([out(t, 100), out(t, 1300)], 46, "g")
    a.poly(turn(150), "g")
    for t in roads:
        a.line([out(t, 118 / max(abs(math.cos(t - base)), abs(math.sin(t - base)))), out(t, 1300)], 15, "y")
    a.line(turn(118) + turn(118)[:2], 17, "y")
    a.poly(turn(74), "y")


def arbitrators(a):
    """A courthouse with two of its six columns solid yellow: the ten names
    each court used most took about a third of its appointments."""
    a.shift = (1, 0)
    if a.wide:
        roof, y, half, beam, wide, pitch, blocks = [1 + r * 2 + max(0, r - 5) for r in range(8)], 2, 18, 2, 3, 6, 4
    elif a.square:
        roof, y, half, beam, wide, pitch, blocks = [1 + r * 2 for r in range(12)], 5, 24, 3, 5, 8, 5
    else:
        roof, y, half, beam, wide, pitch, blocks = [1 + r * 2 for r in range(10)], 4, 20, 3, 3, 7, 8
    mid, foot, door = a.cols // 2, 2 if a.tall else 3, 5 if a.square else 3
    for r, h in enumerate(roof):
        a.box(mid - h, y + r, 2 * h + 1, 1)
    a.box(mid - door // 2, y + len(roof) // 2, door, door, "g")
    y += len(roof) + 1
    a.box(mid - half, y, 2 * half + 1, beam)
    y += beam + 1
    tall, left = blocks * (wide + 1) - 1, mid - (5 * pitch + wide) // 2
    for i in range(6):
        if i in (2, 3):
            a.box(left + i * pitch, y, wide, tall, "y")
        else:
            for k in range(blocks):
                a.box(left + i * pitch, y + k * (wide + 1), wide, wide)
    y += tall + 1
    a.box(mid - half, y, 2 * half + 1, beam)
    a.box(mid - half - foot, y + beam + 1, 2 * (half + foot) + 1, beam)


def districts(a):
    """India drawn from the dataset itself, read off the two district maps in
    the article: a dot is as large as its district's building volume, and
    yellow where its night lights are bright. Areas with no figure are kept,
    as the smallest dots."""
    post = POSTS / "2026/10/a-district-level-dataset-of-building"
    lights, volume = (np.asarray(Image.open(post / f).convert("RGB"), np.float32) for f in
                      ("01-fig15b-district-coverage-ntl.png", "02-fig15c-district-coverage-bv-density.png"))

    def scale(im):                            # the map's own colour bar, as 0..1
        bar = im[1485, 122:1186]
        return lambda c: int(np.argmin(((bar - c) ** 2).sum(axis=1))) / (len(bar) - 1.0)
    light, built = scale(lights), scale(volume)
    soil = np.abs(volume - 255.0).sum(axis=2) > 6
    brightest = lambda im, u, v: max(im[v - 1:v + 2, u - 1:u + 2].reshape(-1, 3), key=lambda c: c.sum())
    sc, pitch, z = .64, 11.6, 1 if a.wide else 1.7 if a.square else 1.36
    for row in range(-45, 46):
        for i in range(-60, 61):
            x, y = (i + (row % 2) / 2) * pitch, row * pitch * math.sqrt(3) / 2
            u, v = int(x / sc + 640), int(y / sc + 723)
            if not (24 < u <= 1262 and 24 < v <= 1408):
                continue
            if (u > 1000 and v > 1040) or (u < 250 and v > 1120):   # islands smaller than a step
                if soil[v - 8:v + 9, u - 8:u + 9].any():
                    a.dot(a.cx + x * z, a.cy + y * z, 2.6 * z)
                continue
            p = brightest(lights, u, v)
            if np.abs(p - lights[60, 60]).sum() < 7:                # sea, or another country
                continue
            if p.max() - p.min() < 16 and p.max() < 140:            # no figure in the dataset
                a.dot(a.cx + x * z, a.cy + y * z, 1.7 * z, "s")
                continue
            q = brightest(volume, u, v)
            r = 1.7 + 4.3 * (built(q) if q.max() - q.min() >= 16 or q.max() > 140 else .3) ** 1.4
            hot = light(p) > .62
            a.dot(a.cx + x * z, a.cy + y * z, (r + .6 * hot) * z, "y" if hot else "m")


def procurement(a):
    """A cable from a contract turns at every change request, in yellow, and
    stops short of the computer."""
    if a.square:
        a.box(4, 5, 16, 22)
        for i, w in enumerate((8, 6, 8, 5, 7)):
            a.box(8, 9 + i * 3, w, 1, "g")
        way = [(20, 10), (54, 10), (54, 21), (29, 21), (29, 32), (9, 32), (9, 51), (26, 51), (26, 42), (34, 42)]
        sx, sy, sw, sh = 41, 34, 20, 17
    elif a.tall:
        a.box(4, 5, 14, 20)
        for i, w in enumerate((6, 4, 6, 3, 5)):
            a.box(8, 9 + i * 3, w, 1, "g")
        way = [(18, 10), (41, 10), (41, 21), (26, 21), (26, 32), (6, 32), (6, 53), (14, 53), (14, 43), (19, 43)]
        sx, sy, sw, sh = 26, 38, 18, 15
    else:
        a.box(3, 11, 8, 12)
        for i, w in enumerate((4, 3, 4, 2)):
            a.box(5, 13 + i * 2, w, 1, "g")
        for x in range(12, 46, 2):
            a.box(x, 17, 1, 1, "q")
        way = [(11, 17), (15, 17), (15, 5), (22, 5), (22, 29), (29, 29), (29, 10), (36, 10), (36, 25), (42, 25), (42, 17)]
        sx, sy, sw, sh = 47, 10, 14, 12
    a.path(way)
    for x, y in way[1:]:
        a.box(x - 1, y - 1, 3, 3, "y")
    a.box(sx, sy, sw, sh); a.box(sx + 1, sy + 1, sw - 2, sh - 2, "g")
    a.box(sx + sw // 2 - 1, sy + sh, 2, 2); a.box(sx + sw // 2 - 4, sy + sh + 2, 8, 1)


def drugs(a):
    """Two packs of twelve pills, each a budget. Yellow pills are spending
    beyond the plan: about 2 in 12 for Tamil Nadu, 7 in 12 for Karnataka
    (average gaps of 17.3% and 56.1%)."""
    score = [[(1, 2), (2, 2), (3, 2)], [(2, 1), (2, 2), (2, 3)], [(1, 1), (2, 2), (3, 3)], [(3, 1), (2, 2), (1, 3)]]
    order = (0, 2, 1, 3, 1, 0, 3, 2, 3, 1, 0, 2, 0, 3, 1, 2, 2, 0, 3)
    for s, extra in enumerate((2, 7)):
        x0, y0 = (5 + s * 29, 2) if a.wide else (6, 9 + s * 27) if a.square else (2, 7 + s * 31)
        a.box(x0, y0, 25, 19, "s")
        for n in range(12 + extra):
            i, j = n % 4, n // 4
            x, y = x0 + 1 + i * 6, y0 + 1 + j * 6 + (2 if j > 2 else 0)
            if n >= 12 and not a.wide:                    # beside the pack
                per = 4 if a.square else 3
                x, y = x0 + 27 + (n - 12) % per * 6, y0 + 1 + (n - 12) // per * 6
            k = "m" if n < 12 else "y"
            a.box(x + 1, y, 3, 5, k); a.box(x, y + 1, 5, 3, k)
            for p, q in score[order[(n + s * 5) % 19]]:
                a.box(x + p, y + q, 1, 1, "g" if n < 12 else "m")


# folder under posts/, paper, way of drawing, picture (newest first)
def conference(a):
    """A border checkpoint, its striped barrier half raised: money that wants
    to cross, and the frictions it meets."""
    if a.wide:
        booth, window, post, run, thick, stripe, rise, base = (9, 11, 13, 20), (12, 15, 7, 6), (27, 21, 4, 10), 28, 4, 4, (1, 2), (7, 32, 50, 2)
    elif a.square:
        booth, window, post, run, thick, stripe, rise, base = (7, 24, 16, 31), (10, 29, 10, 9), (28, 37, 5, 18), 30, 8, 5, (3, 4), (4, 56, 56, 3)
    else:
        booth, window, post, run, thick, stripe, rise, base = (5, 24, 13, 32), (8, 29, 7, 8), (21, 37, 4, 19), 24, 9, 4, (1, 1), (3, 57, 42, 3)
    a.box(*booth); a.box(*window, "g")
    a.box(booth[0] - 2, booth[1] - 3, booth[2] + 4, 2)
    for i in range(run):
        a.box(post[0] + i, post[1] - thick - 1 - i * rise[0] // rise[1], 1, thick, "m" if i // stripe % 2 else "y")
    a.box(*post)
    a.box(*base)


def lease(a):
    """A title deed and a key. The deed is the ownership, which stays with
    whoever holds it. The yellow key is the right to come in and use the
    land for a time, which is all most public uses need and all a lease
    hands over."""
    if a.wide:
        deed, key, bar, pitch, widths = (5, 4, 19, 28), (26, 10, 13, 3, 17), 1, 3, (11, 9, 11, 7)
    elif a.square:
        deed, key, bar, pitch, widths = (16, 4, 32, 34), (9, 42, 16, 4, 26), 2, 4, (22, 18, 22, 14)
    else:
        deed, key, bar, pitch, widths = (8, 4, 32, 36), (4, 45, 14, 4, 22), 2, 4, (22, 18, 22, 14)
    x, y, w, h = deed
    a.box(x, y, w, h); a.box(x + 1, y + 1, w - 2, h - 2, "g")
    a.box(x + w - 4, y, 4, 4, "g"); a.box(x + w - 5, y, 1, 5); a.box(x + w - 5, y + 4, 5, 1)
    a.box(x + 4, y + 4, widths[0] // 2 + 1, 2)
    for i, n in enumerate(widths):
        a.box(x + 4, y + 4 + (i + 1) * pitch + (not a.wide), n, bar, "s")
    a.box(x + 4, y + h - 9, 5, 5); a.box(x + 4, y + h - 3, 2, 1); a.box(x + 7, y + h - 3, 2, 1)     # the seal
    for i in range(2 if a.wide else 4):                   # where the owner signs
        a.box(x + w - 6 - i * 3, y + h - 5, 2, 1)
    x, y, d, t, run = key
    ring = 3 if d < 16 else 4
    disc(a, x, y, d, "y"); disc(a, x + ring, y + ring, d - 2 * ring, "g")
    top = y + (d - t) // 2
    a.box(x + d - 1, top, run, t, "y")
    for i in range(3):                                    # three teeth, and the pixel the band ends in
        a.box(x + d - 1 + run - t - i * (t + 1), top + t, t, t + 1 - (i == 1), "y")
    a.box(x + d + run, top, t, t, "y")


def shortfall(a):
    """Two pylons at sunset. The line between them is solid, then only dots:
    in September 2026 the shortages came in the evening, once solar output
    had gone, and reached 7.72 GW at about 7 pm. Where the dots begin is
    illustrative."""
    if a.wide:
        base, towers, sun, ground = 812, ((455, 690), (1190, 430)), (850, 215), (150, 1450)
    elif a.square:
        base, towers, sun, ground = 1390, ((440, 1150), (1290, 680)), (905, 260), (110, 1490)
    else:
        base, towers, sun, ground = 1420, ((320, 1100), (975, 620)), (690, 215), (70, 1130)
    a.dot(sun[0], base, sun[1], "y")
    for ring, (far, r) in enumerate(((1.2, .052), (1.38, .036), (1.54, .022))):     # the light going
        n = round(math.pi * far / (r * 3.6))
        for i in range(n + 1):
            t = math.pi * (i + (ring % 2) * .5) / (n + ring % 2)
            a.dot(sun[0] - sun[1] * far * math.cos(t), base - sun[1] * far * math.sin(t), sun[1] * r, "y")
    a.poly([(0, base), (a.w, base), (a.w, a.h), (0, a.h)], "g")
    a.poly([(ground[0], base), (ground[1], base), (ground[1], base + 18 + 6 * (not a.wide)), (ground[0], base + 18 + 6 * (not a.wide))])
    arms, tips = ((.58, .225), (.75, .185), (.92, .145)), []
    for x, H in towers:
        w, foot, neck = max(10, H * .02), H * .17, H * .045
        half = lambda f: foot + (neck - foot) * min(1, f / .5)
        for s in (-1, 1):
            a.line([(x + s * foot, base), (x + s * neck, base - H * .5), (x + s * neck, base - H * .95)], w)
        for f0, f1 in ((0, .2), (.2, .36), (.36, .5)):
            for s in (-1, 1):
                a.line([(x - s * half(f0), base - f0 * H), (x + s * half(f1), base - f1 * H)], w * .7)
        a.poly([(x - neck - w / 2, base - H * .95), (x, base - H * 1.02), (x + neck + w / 2, base - H * .95)])
        for f, L in arms:
            y = base - f * H
            a.poly([(x - L * H, y), (x - neck, y - H * .05), (x + neck, y - H * .05), (x + L * H, y),
                    (x + neck, y + H * .014), (x - neck, y + H * .014)])
            for s in (-1, 1):
                a.line([(x + s * L * H, y), (x + s * L * H, y + H * .04)], w * .6)
                a.dot(x + s * L * H, y + H * .045, w * .7)
                tips.append((x + s * L * H, y + H * .045))
    thick = 9 if a.wide else 11
    for i in range(3):                                    # near tower's right tips to the far tower's left tips
        (x0, y0), (x1, y1) = tips[2 * i + 1], tips[6 + 2 * i]
        sag = (x1 - x0) * .13
        at = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 4 * sag * t * (1 - t))
        a.line([at(t) for t in np.linspace(0, .5, 40)], thick)
        n = max(3, round((x1 - x0) / (9 * thick)))
        for j in range(n):
            a.dot(*at(.5 + .5 * (j + 1) / (n + 1)), thick * .62)


def coal(a):
    """A coal power station with eight chimneys. Seven smoke; the eighth is
    only loose yellow pixels. On 12 October 2026 an eighth of India's coal
    capacity was out of service (12.33% of 225 GW), most of it unplanned:
    coal is not the always-on supply that solar with batteries is measured
    against."""
    if a.wide:
        hall, xs, cw, top, puff, base = (4, 24, 56, 8), [6 + i * 7 for i in range(8)], 3, 10, 1, (2, 32, 60, 2)
    elif a.square:
        hall, xs, cw, top, puff, base = (4, 43, 56, 13), [6 + i * 7 for i in range(8)], 3, 19, 2, (2, 56, 60, 2)
    else:
        hall, xs, cw, top, puff, base = (4, 45, 40, 13), [6 + i * 5 for i in range(8)], 2, 20, 1, (2, 58, 44, 2)
    hx, hy, hw, hh = hall
    a.box(*hall); a.box(*base)
    for i, x in enumerate(xs):
        a.box(x, hy + 3, cw, 2 if a.wide else 4, "g")     # a window under each
        if i == 5:                                        # the unit that is out
            for n, y in enumerate(range(top, hy - 1, 2)):
                for c in range(n % 2, cw, 2):
                    a.box(x + c, y, 1, 1, "y")
            continue
        a.box(x, top, cw, hy - top)
        for n in range(3):
            a.box(x + (cw - puff) // 2 + (n % 2) * (puff if puff > 1 else 1), top - (n + 1) * (puff + 2), puff, puff, "s")


def frictions(a):
    """A container ship carrying five boxes, one for each kind of flow the
    article scores: trade, capital, technology, data and finance. The three
    yellow ones are those where India's friction is rated high."""
    if a.wide:
        hull, fore, bridge, glass, funnel, sea = (6, 57, 23, 8, 5), (53, 21, 5, 2), (8, 10, 7, 13), (9, 12, 5, 1), (10, 6, 3, 4), (4, 32, 56, 1)
        size, spots = (10, 5), ((18, 18, "y"), (29, 18, "m"), (40, 18, "y"), (18, 12, "m"), (29, 12, "y"))
    elif a.square:
        hull, fore, bridge, glass, funnel, sea = (4, 59, 44, 12, 8), (54, 41, 6, 3), (6, 17, 9, 27), (7, 20, 7, 2), (8, 10, 4, 7), (3, 57, 58, 2)
        size, spots = (11, 9), ((18, 35, "y"), (30, 35, "m"), (42, 35, "y"), (18, 25, "m"), (30, 25, "y"))
    else:
        hull, fore, bridge, glass, funnel, sea = (3, 44, 45, 12, 8), (40, 42, 5, 3), (5, 19, 7, 26), (6, 22, 5, 2), (6, 13, 4, 6), (3, 58, 42, 2)
        size, spots = (12, 7), ((14, 38, "y"), (27, 38, "m"), (14, 30, "m"), (27, 30, "y"), (14, 22, "y"))
    x0, x1, top, rows, flat = hull
    for j in range(rows):                                 # the bow slopes, the stern is cut under
        left = x0 + max(0, j - flat)
        a.box(left, top + j, x1 - j - left + 1, 1)
    for x in range(x0 + 3, x1 - 5, 3):                    # portholes
        a.box(x, top + 2, 1, 1, "g")
    a.box(*fore); a.box(*bridge); a.box(*glass, "g"); a.box(*funnel)
    u = funnel[2] // 2
    for n in range(2):                                    # smoke
        a.box(funnel[0] + funnel[2] + n * (u + 1), funnel[1] - (n + 1) * (u + 1) + 1, u, u, "s")
    for x, y, k in spots:
        a.box(x, y, *size, k)
    sx, sy, sw, sh = sea                                  # the sea, in dashes
    for x in range(sx, sx + sw - 2, 5):
        a.box(x, sy, 3, sh, "s"); a.box(x + 4, sy, 1, 1, "s")


def kerala(a):
    """Two stacks of coins. On the left, every ten rupees deposited in
    Kerala's banks: seven by residents, solid, and three by non-residents,
    drawn only in dots. On the right, in yellow, what the banks lend in the
    state: about seven (a credit-deposit ratio of 72.9%), which is as much
    as residents deposit (104.3% of it)."""
    if a.wide:
        base, xs, rx, ry, h, gap = 800, (520, 1080), 195, 38, 50, 10
    elif a.square:
        base, xs, rx, ry, h, gap = 1420, (430, 1170), 285, 56, 96, 14
    else:
        base, xs, rx, ry, h, gap = 1440, (325, 875), 222, 46, 100, 14
    turn = np.linspace(0, TAU, 80)

    def coin(x, top, k):
        a.poly([(x - rx, top), (x + rx, top), (x + rx, top + h), (x - rx, top + h)], k)
        for y in (top, top + h):
            a.poly([(x + rx * math.cos(t), y + ry * math.sin(t)) for t in turn], k)
    for x, kinds in zip(xs, ("mmmmmmmsss", "yyyyyyy")):
        for i, k in enumerate(kinds):
            top = base - h - i * (h + gap)
            if k == "s":                                  # a non-resident's coin: its rim, in dots
                n, r = round(rx / (gap * 1.15)), gap * .62
                for j in range(2 * n):
                    t = TAU * j / (2 * n)
                    a.dot(x + rx * math.cos(t), top + ry * math.sin(t), r)
                for s in (-1, 1):
                    a.dot(x + s * rx, top + h * .55, r)
                continue
            if i:
                a.poly([(x - rx, top + ry), (x + rx, top + ry), (x + rx, top + h + gap), (x - rx, top + h + gap)], "g")
                a.poly([(x + rx * math.cos(t), top + h + gap + ry * math.sin(t)) for t in turn], "g")
            coin(x, top, k)
            face = top
        a.line([(x + rx * math.cos(t), face + ry * math.sin(t)) for t in np.linspace(0, math.pi, 60)], gap * .7, "g")


def fairytales(a):
    """A tower among lower buildings. The dotted line is the ordinary limit
    on floor space; the three yellow floors above it were bought from the
    city, the kind of land-based finance the review asks Indian cities to
    count as revenue in its own right. Nine floors and three are
    illustrative."""
    if a.wide:
        base, x, wide, top, tall, wins, glass, low = (8, 32, 48, 2), 25, 14, 4, 1, (2, 6, 10), 2, ((12, 20, 10, (2, 6)), (42, 24, 10, (2, 6)))
    elif a.square:
        base, x, wide, top, tall, wins, glass, low = (5, 57, 54, 3), 22, 20, 8, 3, (2, 8, 14), 4, ((8, 33, 12, (2, 7)), (44, 41, 12, (2, 7)))
    else:
        base, x, wide, top, tall, wins, glass, low = (3, 57, 42, 3), 14, 20, 8, 3, (2, 8, 14), 4, ((3, 34, 9, (3,)), (36, 43, 9, (3,)))
    floor = base[1]
    a.box(*base)
    for bx, by, bw, offs in low:
        a.box(bx, by, bw, floor - by, "s")
        for wy in range(by + 2, floor - 4, tall + 2 + a.wide):
            for dx in offs:
                a.box(bx + dx, wy, min(3, glass), tall + a.wide, "g")
    for i in range(3):                                    # three floors above the limit, each on its own
        y = top + i * (tall + 3)
        a.box(x, y, wide, tall + 2, "y")
        for dx in wins:
            a.box(x + dx, y + 1, glass, tall, "m")
    limit = top + 3 * (tall + 3)
    a.box(x, limit, wide, floor - limit)
    for i in range(6):
        for dx in wins:
            a.box(x + dx, limit + 1 + i * (tall + 1), glass, tall, "g")
    for px in range(base[0], base[0] + base[2], 2):       # the ordinary limit
        if not x - 2 < px < x + wide + 1:
            a.box(px, limit - 1, 1, 1)


def storage(a):
    """Night. A solar panel, and beside it a battery still holding the day's
    sun, its top cells already going out into the dark: the thermal-mimic
    auction asked solar with storage to supply power through the evening and
    night as a coal plant would, and it was bid at less than new coal. The
    fifteen cells are illustrative."""
    if a.wide:
        panel, bat, c, ground, moon = (7, 12, 5, 3, 8), (40, 9), 3, (4, 32, 56, 1), (30, 6, 3)
        stars = ((5, 4), (14, 8), (22, 3), (36, 12), (47, 3), (59, 6), (60, 20), (18, 5), (9, 9))
        sparks = ((12, -2, 1), (14, -4, 1), (11, -5, 1), (14, -7, 1))
    elif a.square:
        panel, bat, c, ground, moon = (4, 35, 5, 5, 7), (33, 23), 5, (3, 57, 58, 2), (20, 12, 5)
        stars = ((7, 9), (11, 24), (33, 6), (58, 11), (59, 30), (6, 29), (30, 19), (41, 4), (14, 4), (27, 28))
        sparks = ((17, -3, 2), (19, -7, 2), (16, -10, 1), (20, -12, 1))
    else:
        panel, bat, c, ground, moon = (3, 38, 4, 4, 8), (24, 25), 5, (3, 59, 42, 2), (11, 12, 5)
        stars = ((5, 4), (20, 6), (43, 8), (4, 24), (18, 20), (30, 3), (9, 31), (26, 14), (33, 9))
        sparks = ((17, -3, 2), (19, -7, 2), (16, -10, 1), (20, -12, 1))
    a.box(*ground, "s")
    for n, (sx, sy) in enumerate(stars):
        a.box(sx, sy, 1 + (n % 4 == 0 and not a.wide), 1 + (n % 4 == 0 and not a.wide), "s")
    cx, cy, R = moon
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            if dx * dx + dy * dy <= R * R + R * .6 and (dx - R * .7) ** 2 + (dy + R * .35) ** 2 > R * R:
                a.box(cx + dx, cy + dy)
    px, py, cell, deep, legs = panel                      # three rows of four cells
    for k in range(3):
        for j in range(4):
            a.box(px + j * (cell + 1), py + k * (deep + 1), cell, deep)
    for x in (px + cell - 1, px + 3 * cell + 2):
        a.box(x, py + 3 * deep + 2, 2, ground[1] - py - 3 * deep - 2)
    bx, by = bat
    bw, bh = 3 * c + 6, 5 * (c + 1) + 3
    a.box(bx, by, bw, bh); a.box(bx + 1, by + 1, bw - 2, bh - 2, "g")
    a.box(bx + bw // 2 - c, by - 2 - (not a.wide), 2 * c, 2 + (not a.wide))
    for j in range(5):                                    # fifteen cells of charge, two of them leaving
        for i in range(3):
            if j or i == 0:
                a.box(bx + 2 + i * (c + 1), by + 2 + j * (c + 1), c, c, "y")
    for dx, dy, u in sparks:
        a.box(bx + dx, by + dy, u, u, "y")
    for x in range(px + 3 * cell + 5, bx - 1, 2):         # the wire between them
        a.box(x, ground[1] - 2, 1, 1, "s")


def regulators(a):
    """A tally sheet for making a regulation: four steps down, the six
    financial regulators across. All six have a written procedure; four of
    the six papers said what problem they meant to solve. The yellow squares
    are what was not done: none of the six weighed alternatives, and none
    counted costs against benefits."""
    if a.wide:
        board, clip, x, y0, sq, gap, pitch, tag, tags = (13, 4, 38, 30), (27, 2, 10, 4), 18, 9, 3, 2, 6, 1, (14, 10, 16, 12)
    elif a.square:
        board, clip, x, y0, sq, gap, pitch, tag, tags = (8, 8, 48, 52), (24, 4, 16, 7), 12, 15, 5, 2, 11, 2, (20, 14, 24, 17)
    else:
        board, clip, x, y0, sq, gap, pitch, tag, tags = (3, 7, 42, 54), (17, 3, 14, 7), 7, 16, 4, 2, 11, 2, (17, 12, 20, 15)
    bx, by, bw, bh = board
    e = 1 if a.wide else 2
    a.box(*board); a.box(bx + e, by + e, bw - 2 * e, bh - 2 * e, "g")
    a.box(*clip); a.box(clip[0] + clip[2] // 2 - 1, clip[1] + 1, 2, e, "g")
    for row, done in enumerate((6, 4, 0, 0)):
        y = y0 + row * pitch
        a.box(x, y, tags[row], tag, "s")
        for i in range(6):
            a.box(x + i * (sq + gap), y + tag + 1, sq, sq, "m" if i < done else "y")


def rupee(a):
    """Two banknotes. The dark one lies almost flat, as the rupee did when it
    was pegged to the dollar (volatility of 1.43%). The yellow one is all
    loose dots and ripples about five times as much, as the rupee did when
    the RBI stayed out of the market from June 2009 to October 2011 (7.4%).
    The two ripples are in that proportion."""
    if a.wide:
        W, H, ys, amp, nx, ny = 900, 270, (245, 620), 62, 30, 9
    elif a.square:
        W, H, ys, amp, nx, ny = 1260, 430, (430, 1110), 100, 28, 9
    else:
        W, H, ys, amp, nx, ny = 1010, 460, (430, 1130), 104, 22, 10
    x0 = a.cx - W / 2
    for cy, swing, loose in ((ys[0], amp * 1.43 / 7.4, False), (ys[1], amp, True)):
        wave = lambda x: swing * math.sin(TAU * 1.5 * (x - x0) / W)
        if loose:
            for i in range(nx):
                for j in range(ny):
                    x, v = x0 + (i + .5) * W / nx, (j + .5) * H / ny - H / 2
                    if math.hypot(x - a.cx, v) > H * .3:
                        a.dot(x, cy + v + wave(x), W / nx * .33, "y")
            a.dot(a.cx, cy + wave(a.cx), H * .2, "y")
            continue
        xs = np.linspace(x0, x0 + W, 140)
        a.poly([(x, cy - H / 2 + wave(x)) for x in xs] + [(x, cy + H / 2 + wave(x)) for x in xs[::-1]])
        m = H * .15
        xi = np.linspace(x0 + m, x0 + W - m, 60)
        frame = [(x, cy - H / 2 + m + wave(x)) for x in xi] + [(x, cy + H / 2 - m + wave(x)) for x in xi[::-1]]
        a.line(frame + frame[:1], H * .045, "g")
        a.dot(a.cx, cy + wave(a.cx), H * .2, "g")
        for s in (-1, 1):
            x = a.cx + s * W * .3
            a.dot(x, cy + wave(x), H * .07, "g")


def frontrunning(a):
    """A trading screen with its queue of orders, each a band ending in a
    pixel. The long dark one is a large order; the yellow one has got in
    ahead of it, and breaks up into loose pixels, because the law never says
    where front running begins and ends."""
    if a.wide:
        screen, edge, x, pitch, deep, rows, stand, foot = (11, 3, 42, 25), 1, 15, 5, 3, (8, 27, 18, 12), (30, 28, 4, 3), (23, 31, 18, 2)
    elif a.square:
        screen, edge, x, pitch, deep, rows, stand, foot = (5, 9, 54, 41), 2, 11, 9, 5, (9, 34, 23, 15), (29, 50, 6, 4), (20, 54, 24, 3)
    else:
        screen, edge, x, pitch, deep, rows, stand, foot = (4, 7, 40, 43), 2, 9, 9, 5, (7, 24, 17, 11), (21, 50, 6, 5), (13, 55, 22, 3)
    sx, sy, sw, sh = screen
    a.box(*screen); a.box(sx + edge, sy + edge, sw - 2 * edge, sh - 2 * edge, "g")
    a.box(*stand); a.box(*foot)
    y0 = sy + (sh - 3 * pitch - deep + 1) // 2
    for i, w in enumerate(rows):
        k = "ymss"[i]
        a.box(x, y0 + i * pitch, w, deep, k)
        if i:
            a.box(x + w + 1, y0 + i * pitch, deep, deep, k)
    u = 1 if a.wide else 2                                # the yellow order's far end, coming apart
    for i, j in ((1, 0), (1, 2), (3, 1), (5, 0), (5, 2), (8, 1), (11, 0), (14, 2), (18, 1)):
        if x + rows[0] + (i + 1) * u < sx + sw - edge - 1:
            a.box(x + rows[0] + i * u, y0 + j * u, u, u, "y")


def disc(a, x, y, d, k="m"):
    """A pixel circle d across, its top left corner at x, y."""
    for j in range(d):
        for i in range(d):
            if (i + .5 - d / 2) ** 2 + (j + .5 - d / 2) ** 2 <= (d / 2) ** 2:
                a.box(x + i, y + j, 1, 1, k)


def reassessment(a):
    """A shelf of ten case files, one for every ten reassessments the tax
    tribunal decided in 2025. Eight are yellow and crumbling into loose
    pixels: they were quashed (80.64% of 217). The two dark ones are the
    rest, sent back or left standing. The crumbling is illustrative."""
    a.shift = (1, 0)
    if a.wide:
        x0, w, gap, tall, tops, per, over, label = 8, 4, 1, 26, (3,), 10, 2, (1, 2, 1)
    elif a.square:
        x0, w, gap, tall, tops, per, over, label = 6, 9, 2, 23, (5, 34), 5, 1, (2, 5, 2)
    else:
        x0, w, gap, tall, tops, per, over, label = 5, 7, 1, 24, (4, 34), 5, 1, (2, 3, 2)
    rng = np.random.default_rng(2021)
    hole, solid = 2 if a.wide else 3, round(tall * (.62 if a.wide else .7))
    for i in range(10):
        x, top = x0 + (i % per) * (w + gap), tops[i // per]
        k, ink = ("m", "g") if i >= 8 else ("y", "m")     # the last two were not quashed
        a.box(x, top + tall - solid, w, solid, k)
        for b in range(2):                                # two lines of label, and the finger hole
            a.box(x + label[0], top + tall - solid + 2 + b * (label[2] + 1), label[1], label[2], ink)
        a.box(x + (w - hole) // 2, top + tall - hole - 2, hole, hole, ink)
        if i >= 8:
            a.box(x, top, w, tall - solid)
            continue
        rows = range(top + tall - solid - 2, top - 1, -2)
        for n, y in enumerate(rows):                      # loose pixels, thinning upwards
            for c in range(n % 2, w, 2):
                if rng.random() < .9 - .75 * n / (len(rows) - 1):
                    a.box(x + c, y, 1, 1, "y")
    run = per * (w + gap) - gap
    for top in tops:
        a.box(x0 - over, top + tall, run + 2 * over, 2)


def fpi(a):
    """A water tank and a dripping tap. The water is the Rs 75 trillion of
    Indian shares that foreign investors own; the yellow drops are the Rs 1
    trillion that left in the quarter that set off the alarm. The drops add
    up to one seventy-fifth of the water, and the notch at the top of the
    water is where they came from."""
    if a.wide:
        x0, top, long, deep, legs, lid, drops, up = 5, 3, 45, 20, 3, 1, 3, 15
    elif a.square:
        x0, top, long, deep, legs, lid, drops, up = 7, 8, 40, 30, 9, 2, 4, 20
    else:
        x0, top, long, deep, legs, lid, drops, up = 4, 6, 30, 40, 8, 2, 4, 22
    wide, high = long + 4, deep + 6
    a.box(x0, top, wide, high); a.box(x0 + 1, top + 1, wide - 2, high - 2, "g")
    a.box(x0 + wide // 2 - 5, top - lid, 10, lid)
    for x in (x0 + 2, x0 + wide - 6):
        a.box(x, top + high, 4, legs)
    a.box(x0 + 2, top + 4, long, deep, "s")
    a.box(x0 + 2 + long - 2 * drops, top + 4, 2 * drops, 2, "g")     # the water that has gone
    y = top + high - up
    a.box(x0 + wide, y, 5, 2); a.box(x0 + wide + 3, y + 2, 2, 2)
    a.box(x0 + wide + 2, y - 2, 1, 2); a.box(x0 + wide + 1, y - 3, 3, 1)
    for n in range(drops):
        a.box(x0 + wide + 3, y + 6 + n * 4, 2, 2, "y")


def cci(a):
    """A tray of twelve files, each a band ending in its tab: the complaints
    the competition regulator closed without investigating. The five yellow
    ones are the 42% that were never competition matters, or came with no
    evidence, and took the same route as the rest. Which five is
    illustrative."""
    worry = (1, 4, 6, 9, 10)
    nudge, runs = (1, 0, 2, 0, 1, 3, 0, 2, 1, 0, 2, 1), (0, 3, 1, 4, 2, 0, 3, 1, 4, 0, 2, 3)
    if a.wide:
        piles, top, long, thick, tray = ((6, 0), (33, 6)), 5, 15, 3, (4, 29, 57)
    elif a.square:
        piles, top, long, thick, tray = ((8, 0),), 6, 38, 3, (5, 54, 54)
    else:
        piles, top, long, thick, tray = ((5, 0),), 6, 27, 3, (3, 54, 42)
    each = 12 // len(piles)
    for x0, first in piles:
        for j in range(each):
            i = first + j
            k, x, y = "y" if i in worry else "m", x0 + nudge[i], top + j * (thick + 1)
            a.box(x, y, long + runs[i], thick, k)
            a.box(x + long + runs[i] + 1, y, thick, thick, k)
    x, y, w = tray
    a.box(x, y, w, 1); a.box(x, y - 3, 1, 3); a.box(x + w - 1, y - 3, 1, 3)
    for fx in (x + 4, x + w - 6):
        a.box(fx, y + 1, 2, 2)


def viaduct(a):
    """A flyover that stops half way: three spans built, and the rest only
    loose pixels above two bare piers. Underneath, in yellow, every plot of
    the land, bought and paid for first. Compulsory acquisition makes the
    state spend heavily on land before it can build what gives the land its
    value. Five piers and three spans are illustrative."""
    a.shift = (1, 0)
    if a.wide:
        piers, pw, cap, deck, floor, plot = (9, 20, 31, 42, 53), 2, (6, 2), (4, 4, 34, 4), 29, (5, 5, 3, 9)
    elif a.square:
        piers, pw, cap, deck, floor, plot = (8, 19, 30, 41, 52), 3, (7, 2), (4, 10, 34, 6), 52, (5, 6, 5, 8)
    else:
        piers, pw, cap, deck, floor, plot = (5, 14, 23, 32, 41), 2, (6, 2), (3, 9, 27, 6), 55, (3, 5, 5, 7)
    dx, dy, dw, dh = deck
    a.box(dx, dy, dw, dh)
    for x in piers:
        a.box(x - (cap[0] - pw) // 2, dy + dh, cap[0], cap[1])
        a.box(x, dy + dh + cap[1], pw, floor - dy - dh - cap[1])
    px, x = dh - 1, dx + dw + 2                           # the spans not built
    while x + px <= piers[-1] + pw + (cap[0] - pw) // 2 + 1:
        a.box(x, dy, px, px)
        x += px + 2
    px0, pw_, ph, n = plot
    for i in range(n):
        a.box(px0 + i * (pw_ + 1), floor, pw_, ph, "y")


def gst(a):
    """A company's account book. On the left page, before 2017, the tax on
    its goods had a line of its own, here the dark one. On the right page,
    under GST, that line is only loose pixels: the tax passes through the
    firm and is netted out of its profit and loss account, so nobody outside
    can see it."""
    if a.wide:
        x0, y0, pw, ph, head, first, pitch, bar, lens = 5, 4, 26, 24, (2, 3, 10, 2), 8, 4, 2, (12, 9, 13, 8)
    elif a.square:
        x0, y0, pw, ph, head, first, pitch, bar, lens = 5, 6, 26, 47, (2, 4, 12, 3), 13, 9, 3, (13, 9, 14, 8)
    else:
        x0, y0, pw, ph, head, first, pitch, bar, lens = 3, 5, 20, 50, (2, 4, 9, 3), 14, 9, 3, (9, 6, 10, 5)
    a.box(x0, y0, 2 * pw + 4, ph + 3)
    a.box(x0 + pw + 1, y0, 2, 1, "g")
    a.box(x0 + pw + 1, y0 + ph + 3, 2, 2, "s"); a.box(x0 + pw + 1, y0 + ph + 6, 2, 0 if a.wide else 2, "s")
    for side, x in enumerate((x0 + 1, x0 + pw + 3)):
        a.box(x, y0 + 1, pw, ph, "g")
        a.box(x + head[0], y0 + head[1], head[2], head[3])
        for i, w in enumerate(lens):
            y = y0 + first + i * pitch
            if i == 1 and side:                           # the line that is no longer there
                for px in range(x + 2, x + pw - 2 - bar, 2 * bar):
                    a.box(px, y, bar, bar, "y")
                continue
            k = "m" if i == 1 else "s"
            a.box(x + 2, y, w, bar, k); a.box(x + pw - 2 - bar, y, bar, bar, k)


def blackbox(a):
    """A sealed black box and the punched tape that runs out of it. A
    supervisor cannot open an AI system and read how it decides, so the
    article asks that every deployment keep a record of what it did: which
    version, which inputs, when a person overruled it. The holes are
    illustrative."""
    deep = 5
    if a.wide:
        box, way = (5, 6, 20, 20), [(25, 11), (38, 11), (38, 25), (48, 25)]
    elif a.square:
        box, way = (6, 6, 28, 28), [(34, 12), (48, 12), (48, 50), (15, 50)]
    else:
        box, way = (4, 5, 26, 26), [(30, 11), (36, 11), (36, 52), (13, 52)]
    bx, by, bw, bh = box
    a.box(*box)
    for x in (bx + 2, bx + bw - 5):
        a.box(x, by + bh, 3, 2)
    for x, y in ((bx + 2, by + 2), (bx + bw - 3, by + 2), (bx + 2, by + bh - 3), (bx + bw - 3, by + bh - 3)):
        a.box(x, y, 1, 1, "g")
    rng, holes = np.random.default_rng(7), []
    for (x0, y0), (x1, y1) in zip(way, way[1:]):
        a.box(min(x0, x1), min(y0, y1), abs(x1 - x0) + deep, abs(y1 - y0) + deep, "y")
        for t in range(2, max(abs(x1 - x0), abs(y1 - y0)), 2):
            for side in (1, 3):
                if rng.random() < .5:
                    holes.append((x0 + side, y0 + t) if x1 == x0 else
                                 (x0 + t if x1 > x0 else x0 + deep - 1 - t, y0 + side))
    for x, y in holes:
        a.box(x, y, 1, 1, "m")
    (x0, y0), (x1, y1) = way[-2:]                         # the tape ends in loose pixels
    for i, j, size in ((1, 0, 2), (1, 3, 2), (4, 1, 2), (7, 3, 1), (8, 0, 1)):
        a.box(x1 + deep + i if x1 > x0 else x1 - i - size, y1 + j, size, size, "y")


def vendors(a):
    """A street-food cart with three licence plates on its side. Two a
    vendor already needs: a certificate of vending and a food-safety
    registration. The yellow one is the third layer the Karnataka High Court
    ordered, health and safety rules for vendors alone, without finding that
    the first two had failed."""
    if a.wide:
        x0, n, roof, body, plate, wheel, pot, base, grip = 10, 13, (2, 2, 2, 17), (17, 10), (9, 5, 1), 8, (8, 13, 8, 4), (5, 33, 54), 5
    elif a.square:
        a.shift = (1, 0)
        x0, n, roof, body, plate, wheel, pot, base, grip = 7, 15, (6, 3, 3, 33), (33, 15), (11, 9, 2), 12, (9, 27, 11, 6), (4, 57, 57), 6
    else:
        a.shift = (1, 0)
        x0, n, roof, body, plate, wheel, pot, base, grip = 3, 13, (5, 3, 3, 35), (35, 15), (9, 9, 2), 12, (7, 29, 10, 6), (2, 59, 44), 1
    W = n * 3
    ry, rh, vh, floor = roof
    a.box(x0, ry, W, rh)
    for i in range(n):                                    # the awning's stripes, each ending in a pixel
        a.box(x0 + i * 3, ry + rh, 3, vh, "s" if i % 2 else "m")
        if i % 2 == 0:
            a.box(x0 + i * 3 + 1, ry + rh + vh + 1, 1, 1)
    for x in (x0 + 1, x0 + W - 3):
        a.box(x, ry + rh + vh, 2, floor - ry - rh - vh)
    by, bh = body
    a.box(x0, by, W, bh); a.box(x0 + W, by + 1, grip, 2); a.box(x0 + W + grip + 1, by + 1, 2, 2)
    px, py, pw, ph = pot
    a.box(x0 + px, py, pw, ph); a.box(x0 + px + 1, py - 1, pw - 2, 1); a.box(x0 + px + pw // 2 - 1, py - 2, 2, 1)
    for i in range(3 if a.wide else 5):                   # steam
        a.box(x0 + px + pw // 2 + (0, 1, -1, 1, 0)[i], py - 4 - 2 * i, 1, 1, "s")
    w, h, t = plate
    left = x0 + (W - 3 * w - 6) // 2
    for i in range(3):
        a.box(left + i * (w + 3), by + t, w, h, "y" if i == 2 else "g")
        a.box(left + i * (w + 3) + 2, by + t + h // 2, w - 4, 1, "m")
    for x in (x0 + 4, x0 + W - 4 - wheel):
        y = by + bh - wheel // 6
        disc(a, x - 1, y - 1, wheel + 2, "g"); disc(a, x, y, wheel); disc(a, x + 1, y + 1, wheel - 2, "g")
        if a.wide:
            a.box(x + 3, y + 3, 2, 2)
        else:
            a.box(x + wheel // 2 - 1, y + 1, 2, wheel - 2); a.box(x + 1, y + wheel // 2 - 1, wheel - 2, 2)
    a.box(*base[:2], base[2], 1, "s")


def psu(a):
    """A state bus and its route, which thins to loose pixels as it climbs
    away from town and ends at one yellow stop. The article asks that a
    public enterprise be judged by whether it reaches what the market would
    not serve, here the remote stop, and at what cost: not by its profit."""
    if a.wide:
        bus, ww, wheel, way, stop = (4, 15, 28, 12), 3, 6, [(34, 31), (44, 31), (44, 21), (55, 21), (55, 12)], 4
    elif a.square:
        bus, ww, wheel, way, stop = (5, 38, 36, 15), 4, 8, [(43, 58), (57, 58), (57, 30), (12, 30), (12, 13), (46, 13)], 5
    else:
        bus, ww, wheel, way, stop = (4, 43, 32, 14), 3, 8, [(38, 62), (43, 62), (43, 34), (7, 34), (7, 15), (34, 15)], 5
    bx, by, bw, bh = bus
    road, wh = way[0][1], bh // 3 + 1
    a.box(bx, by, bw, bh); a.box(bx + bw - 1, by, 1, 1, "g")
    for i in range(5):                                    # five windows, a door and the windscreen
        a.box(bx + 2 + i * (ww + 1), by + 2, ww, wh, "g")
    door = bx + 3 + 5 * (ww + 1)
    a.box(door, by + 2, ww - 1, bh - 4, "g"); a.box(bx + bw - ww, by + 2, ww - 1, wh + 1, "g")
    a.box(bx + 2, by + wh + 4, door - bx - 4, 1, "s")
    for x in (bx + 3, bx + bw - 4 - wheel):
        disc(a, x, road - wheel, wheel); a.box(x + wheel // 2 - 1, road - wheel // 2 - 1, 2, 2, "g")
    a.box(bx - 1, road, way[0][0] - bx + 1, 1)
    far = sum(abs(c - p) + abs(d - q) for (p, q), (c, d) in zip(way, way[1:]))
    done, last = 0, -9
    for (p, q), (c, d) in zip(way, way[1:]):              # the road, thinning with distance
        n = abs(c - p) + abs(d - q)
        for i in range(n):
            if done + i - last >= (2 if done + i < far * .35 else 3 if done + i < far * .7 else 4):
                a.box(p + (c - p) * i // n, q + (d - q) * i // n, 1, 1)
                last = done + i
        done += n
    (p, q), (x, y) = way[-2:]
    a.box(x + 2 if x > p else x - stop // 2, y - stop // 2 if x > p else y - stop - 1, stop, stop, "y")


def fineprint(a):
    """A contract under a magnifying glass. On the page the terms are rows
    of dots too small to read; in the glass they are lines, and one clause
    is yellow. A customer with an AI assistant can now check what a bank or
    insurer promises, where she used to trust the name at the top."""
    if a.wide:
        page, lens, R, grip = (150, 95, 1000, 710), (1050, 440), 300, (1445, 810)
    elif a.square:
        page, lens, R, grip = (170, 110, 900, 1380), (985, 930), 400, (1470, 1430)
    else:
        page, lens, R, grip = (95, 110, 790, 1380), (745, 1010), 345, (1110, 1490)
    x, y, w, h = page
    z, cut = R / 400, 130 * R / 400
    a.poly([(x, y), (x + w - cut, y), (x + w, y + cut), (x + w, y + h), (x, y + h)], "q")
    a.poly([(x + w - cut, y), (x + w, y + cut), (x + w - cut, y + cut)], "s")
    m = 80 * z
    a.poly([(x + m, y + m), (x + m + w * .42, y + m), (x + m + w * .42, y + m + 62 * z), (x + m, y + m + 62 * z)])
    ends = (1, .93, .97, .55, 0, 1, .9, .96, 1, .4, 0, .95, 1, .88, .62)
    row = 0
    while y + m + 150 * z + row * 46 * z < y + h - m:
        f = ends[row % len(ends)]
        yy = y + m + 150 * z + row * 46 * z
        for i in range(int((w - 2 * m) * f / (30 * z)) + 1 if f else 0):
            a.dot(x + m + 9 * z + i * 30 * z, yy, 8.5 * z, "s")
        row += 1
    cx, cy = lens
    u = math.hypot(grip[0] - cx, grip[1] - cy)
    ux, uy = (grip[0] - cx) / u, (grip[1] - cy) / u
    a.line([(cx + ux * R, cy + uy * R), grip], 74 * z)
    a.dot(cx, cy, R); a.dot(cx, cy, R - 46 * z, "g")
    glass = Image.new("RGB", a.im.size, a.col("g"))
    d = ImageDraw.Draw(glass)
    for i, f in enumerate((1, .5, 1, 1, .3)):
        yy = cy + (i - 2) * 118 * z
        d.rectangle([0, (yy - 29 * z) * SS, (cx - R + 2 * R * f) * SS, (yy + 29 * z) * SS],
                    fill=a.col("y" if i == 2 else "m"))
    mask = Image.new("L", a.im.size, 0)
    r = R - 74 * z
    ImageDraw.Draw(mask).ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=255)
    a.im.paste(glass, mask=mask)


def melody(a):
    """Two toffees in the same wrapper. The dotted one is Parle Products,
    which makes Melody and has no shares to buy. The solid yellow one is
    Parle Industries, an unrelated small company whose share hit the upper
    limit five days running when a video of the sweet went round."""
    if a.wide:
        L, real, wrong = 690, (405, 480, -8), (1195, 420, 8)
    elif a.square:
        L, real, wrong = 1080, (790, 1175, -14), (810, 445, 14)
    else:
        L, real, wrong = 1000, (600, 1235, -22), (600, 395, 20)

    def toffee(cx, cy, turn, solid):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        at = lambda u, v: (cx + (u * c - v * s) * L, cy + (u * s + v * c) * L)
        half, b, r, f, n = .24, .135, .07, .16, .04
        body = [(half - r + r * math.cos(t), sy * (b - r) + r * math.sin(t))
                for sy, t0 in ((-1, -math.pi / 2), (1, 0)) for t in np.linspace(t0, t0 + math.pi / 2, 12)]
        body += [(-u, v) for u, v in body[::-1]]
        body = body[-12:] + body[:-12]
        fan = [(half - .005, -n), (.5, -f), (.462, -f / 2), (.5, 0), (.462, f / 2), (.5, f), (half - .005, n)]
        if solid:
            a.poly([at(*p) for p in body], "y")
            for sx in (-1, 1):
                a.poly([at(sx * u, v) for u, v in fan], "y")
                for v in (-f / 2, f / 2):
                    a.line([at(sx * (half + .03), v * .3), at(sx * .455, v)], L * .009, "g")
                a.line([at(sx * (half - .075), -b), at(sx * (half - .075), b)], L * .012, "g")
            return
        ring = body[:24] + fan[1:-1] + body[24:] + [(-u, v) for u, v in fan[1:-1]][::-1] + body[:1]
        pts = np.array([at(*p) for p in ring])
        far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
        for d in np.linspace(0, far[-1], round(far[-1] / (L * .034)), endpoint=False):
            a.dot(np.interp(d, far, pts[:, 0]), np.interp(d, far, pts[:, 1]), L * .0105)
        for sx in (-1, 1):
            for t in np.linspace(-1, 1, 7):
                a.dot(*at(sx * (half - .075), t * (b - .03)), L * .0075)
    toffee(*wrong, True)
    toffee(*real, False)


def regimes(a):
    """A chart recorder and its tape, with two pens. One draws what is said
    about the rupee: a straight, unbroken band, because the official
    description of a market-determined rate never changed. The other draws
    what the rupee did, in loose pixels: six stretches, one for each
    exchange rate regime since 2000, each scattered as widely as the rupee's
    volatility against the dollar in it (2.2%, 4.1%, 8.7%, 5%, 1.5% and 5% a
    year). The yellow stretch is the near-peg of September 2023 to December
    2024. The six are drawn the same length, which they were not."""
    if a.wide:
        case, paper, t0, said, mid, run, bands = (3, 4, 6, 28), (9, 6, 50, 24), 12, 8, 20, 6, (5, 9, 17, 11, 3, 11)
    else:
        case, paper, t0, said, mid, run, bands = (6, 3, 52, 6), (8, 9, 48, 53), 11, 12, 36, 7, (7, 13, 28, 16, 5, 16)
    put = lambda t, v, lt, lv, k="m": a.box(t, v, lt, lv, k) if a.wide else a.box(v, t, lv, lt, k)
    a.box(*case); a.box(*paper, "q")
    edge, deep = (paper[1], paper[3]) if a.wide else (paper[0], paper[2])
    rng, far = np.random.default_rng(2000), 6 * run + 5
    for i, band in enumerate(bands):
        t = t0 + i * (run + 1)
        if i == 4:
            put(t, edge, run, deep, "y")
        for j in range(run):
            spots = []
            while len(spots) < (1 if band <= 5 else 2 if band <= 13 else 3):
                v = int(np.clip(round(rng.normal(0, band / 4)), -(band // 2), band // 2))
                if all(abs(v - w) > 1 for w in spots):
                    spots.append(v)
            for v in spots:
                put(t + j, mid + v, 1, 1)
    put(t0, said, far, 2); put(t0 + far + 1, said, 2, 2)
    for v in (said, mid - 1):
        put((case[0] if a.wide else case[1]) + 2, v, 2, 2, "g")


def stamp(a):
    """A rubber stamp, and the mark it left: a faint frame of loose pixels,
    much of it missing. SEBI's final orders on insider trading (176 of them,
    2009 to 2023) and the appeal tribunal's (42) left no mark on the share
    price of the company concerned: over the 21 days around an order the
    abnormal return cannot be told from zero. Which pixels are missing is
    illustrative."""
    rng = np.random.default_rng(176)
    if a.wide:
        cx, top, knob, neck, shoulder, base, mark = 17, 5, 8, (4, 8), (12, 3), (22, 5), (33, 9, 26, 18)
    else:
        cx, top, knob, neck, shoulder, base, mark = 32, 4, 12, (6, 11), (20, 4), (38, 7), (13, 42, 38, 18)
    y = top
    disc(a, cx - knob // 2, y, knob); y += knob - 1
    for w, h in (neck, shoulder, base):
        a.box(cx - w // 2, y, w, h); y += h
    a.box(cx - base[0] // 2 + 2, y, base[0] - 4, 1 + (not a.wide))
    mx, my, mw, mh = mark
    for x in range(mx, mx + mw, 4):
        for y in range(my, my + mh, 4):
            rim = x in (mx, mx + mw - 2) or y in (my, my + mh - 2)
            word = y == my + 8 and mx + 4 < x < mx + mw - 6
            if (rim or word) and rng.random() < (1 if rim else .8) - .55 * (x - mx) / mw:
                a.box(x, y, 2, 2, "y")


def hourglass(a):
    """Two hourglasses. In the first the sand has run out: the time limit for
    the arbitral award has passed. The second, in yellow, has simply been
    set running: the Delhi High Court extended the time in 198 of 202 cases
    (98%) and almost never imposed a consequence. The amount of sand is
    illustrative."""
    rng = np.random.default_rng(29)
    if a.wide:
        H, W, top, xs, r = 740, 440, 80, (480, 1120), 15
    else:
        H, W, top, xs, r = 1320, 620, 140, (430, 1170), 21
    p = H * .045
    G, Wg, yc = (H - 2 * p) / 2, W / 2 - p * 1.9, top + H / 2
    shape = smooth([(0, .90), (.12, .97), (.28, 1.0), (.5, .86), (.72, .50), (.9, .17), (1, .06)])
    shape = shape[np.argsort(shape[:, 0])]
    floor = yc + G
    for cx, fresh in zip(xs, (False, True)):
        half = lambda y: Wg * np.interp(1 - abs(y - yc) / G, shape[:, 0], shape[:, 1])
        for y in (top, top + H - p):
            a.poly([(cx - W / 2 + p / 2, y), (cx + W / 2 - p / 2, y), (cx + W / 2 - p / 2, y + p), (cx - W / 2 + p / 2, y + p)])
            for s in (-1, 1):
                a.dot(cx + s * (W / 2 - p / 2), y + p / 2, p / 2)
        for s in (-1, 1):
            a.line([(cx + s * (W / 2 - p), top + p), (cx + s * (W / 2 - p), top + H - p)], p * .35)
            a.line([(cx + s * half(y), y) for y in np.linspace(yc - G, yc + G, 120)], p * .22, "s")
        grains = []
        for _ in range(20000):
            x, y = rng.uniform(cx - Wg, cx + Wg), rng.uniform(yc - G, floor)
            u = abs(x - cx)
            if u > half(y) - r - p * .3:
                continue
            if fresh and not (yc - G * .8 + max(0, 1 - u / (Wg * .6)) * G * .12 < y < yc - r * 1.5):
                continue
            if not fresh and not (floor - G * .8 + u / Wg * G * .42 < y < floor - r * 1.2):
                continue
            if all((x - q) ** 2 + (y - w) ** 2 > (2.6 * r) ** 2 for q, w in grains):
                grains.append((x, y))
        for x, y in grains:
            a.dot(x, y, r, "y" if fresh else "m")
        if fresh:
            y = yc + r * 1.5
            while y < floor - r * 5:
                a.dot(cx, y, r * .8, "y")
                y += r * 3.4
            for u in (-2.7, 0, 2.7):
                a.dot(cx + u * r, floor - r * 1.4, r, "y")


def unbuilt(a):
    """A tower crane over a power station's cooling tower. Only the base is
    built, in yellow: the bottom 15% of its height, as 15% of the
    conventional generating capacity ever announced in India has been
    completed (9% of the renewable). The rest is only its outline in loose
    pixels: announced, not built."""
    if a.wide:
        ground, mx, jy, head, back, reach, drop, tower = (3, 33, 55), 8, 4, 2, 5, 36, 1, (42, 12, 20, 3, 4, 2, 2, 3)
    else:
        ground, mx, jy, head, back, reach, drop, tower = (4, 57, 54), 11, 10, 5, 7, 33, 3, (41, 14, 33, 4, 5, 2, 3, 5)
    gx, gy, gw = ground
    a.box(gx, gy, gw, 2); a.box(gx + gw + 1, gy, 2, 2)
    a.box(mx, jy - head, 3, head)
    a.box(mx - back, jy, back + 3 + reach, 2); a.box(mx + 3 + reach + 1, jy, 2, 2)
    a.box(mx - back, jy + 2, head // 2 + 2, head // 2 + 2)
    for i in range(1, head):
        a.box(mx + 2 + i * 3, jy - head + i)
        if 2 * i < back:
            a.box(mx - 2 * i, jy - head + i)
    for y in range(jy + 2, gy):
        a.box(mx, y); a.box(mx + 2, y)
        if (y - jy) % 2:
            a.box(mx + 1, y)
    a.box(mx - 2, gy - 1, 7, 1)
    a.box(mx + 3, jy + 2, 3, 2 + (not a.wide))
    cx, hw, rows, every, steps, up, per, solid = tower
    a.box(cx - 1, jy + 2, 3, 1)
    for i in range(drop):
        a.box(cx, jy + 4 + 2 * i)
    a.box(cx - 1, jy + 4 + 2 * drop, 3, 2)
    for r in range(rows):
        y, w = gy - 1 - r, hw - min(steps, r // every) + max(0, (r - rows + up * per) // per + 1)
        if r < solid:
            a.box(cx - w, y, 2 * w + 1, 1, "y")
        elif r == rows - 1:
            for x in range(cx - w, cx + w + 1, 2):
                a.box(x, y)
        elif (r - solid) % 2:
            a.box(cx - w, y); a.box(cx + w, y)


def doors(a):
    """Three doors, only one of them real. It carries three plates: the
    Securities Market Code Bill leaves one regulator to write the rules on
    market abuse, to investigate and to adjudicate. The two doors drawn in
    loose pixels are the separate offices that are not there."""
    a.shift = (1, 0)
    if a.wide:
        x0, w, gap, top, h, plate, floor = 6, 13, 7, 4, 25, (7, 2, 4), (3, 29, 56)
    else:
        x0, w, gap, top, h, plate, floor = 6, 15, 4, 9, 45, (9, 3, 6), (3, 54, 56)
    a.box(floor[0], floor[1], floor[2], 2); a.box(floor[0] + floor[2] + 1, floor[1], 2, 2)
    pw, ph, pitch = plate
    for i in range(3):
        x = x0 + i * (w + gap)
        if i == 1:
            a.box(x, top, w, h)
            for j in range(3):
                a.box(x + (w - pw) // 2, top + 3 + j * pitch, pw, ph, "y")
            a.box(x + w - 4, top + h // 2 + 4, 2, 2, "g")
            continue
        for px in range(x, x + w, 2):
            a.box(px, top)
        for py in range(top, top + h, 2):
            a.box(x, py); a.box(x + w - 1, py)
        a.box(x + w - 4, top + h // 2 + 4, 2, 2, "s")


def footprints(a):
    """The block diagram of regulators, one box for each, redrawn as the
    article asks: the boxes overlap, and their perimeters are only loose
    pixels. In the yellow overlaps a firm, the small square, has a choice of
    regulator; one firm sits outside all three. Three boxes are
    illustrative."""
    if a.wide:
        boxes = ((4, 3, 25, 21), (20, 13, 27, 19), (38, 5, 23, 19))
        tags, firms = ((7, 6), (23, 27), (47, 8)), ((23, 17), (41, 17), (52, 28))
    else:
        boxes = ((4, 5, 31, 29), (26, 21, 33, 29), (10, 41, 29, 19))
        tags, firms = ((7, 8), (42, 24), (13, 54)), ((29, 26), (31, 44), (48, 9))
    for b in boxes:
        a.box(*b, "q")
    for i, (x, y, w, h) in enumerate(boxes):
        for p, q, u, v in boxes[i + 1:]:
            l, t, r, b = max(x, p), max(y, q), min(x + w, p + u), min(y + h, q + v)
            if r > l and b > t:
                a.box(l, t, r - l, b - t, "y")
    for x, y, w, h in boxes:
        for px in range(x, x + w, 2):
            a.box(px, y); a.box(px, y + h - 1)
        for py in range(y, y + h, 2):
            a.box(x, py); a.box(x + w - 1, py)
    for x, y in tags:
        a.box(x, y, 8, 2); a.box(x + 9, y, 2, 2)
    for x, y in firms:
        a.box(x, y, 3, 3)


def ticket(a):
    """An air ticket with its stub torn off. The stub is a fifth of the
    ticket: the 20% collected at source, up front and whatever tax is
    finally due, on most money sent abroad under the Liberalised Remittance
    Scheme, and on overseas tour packages until the 2026 Budget proposed 2%.
    The loose pixels are the perforation where it came away."""
    if a.wide:
        x, y, L, S, H, z = 3, 6, 44, 11, 23, 1
    else:
        x, y, L, S, H, z = 3, 11, 44, 11, 41, 2
    a.box(x, y, L, H); a.box(x + 1, y + 1, L - 2, H - 2, "g")
    a.box(x + L - 1, y, 1, H, "g")
    for j in range(0, H, 2):
        a.box(x + L - 1, y + j)
    a.box(x + 3, y + 3, 12, 1 + z); a.box(x + 16, y + 3, 1 + z, 1 + z)
    mid = y + H // 2
    plane = ("...X.....", "...XX....", "X...XX...", "XXXXXXXXX", "X...XX...", "...XX....", "...X.....")
    px, py = x + (L - 9 * z) // 2, mid - 3 * z - (z > 1)
    for j, row in enumerate(plane):
        for i, c in enumerate(row):
            if c == "X":
                a.box(px + i * z, py + j * z, z, z)
    m, top = (3, mid - 1) if z == 1 else (4, mid - 2)
    a.box(x + 4, top, m, m); a.box(x + L - 4 - m, top, m, m)
    for u in list(range(x + 4 + m + z, px - z, 2 * z)) + list(range(px + 10 * z, x + L - 4 - m - z, 2 * z)):
        a.box(u, mid - (z > 1), z, z)
    a.box(x + 3, y + H - 2 - 4 * z, 14, z, "s"); a.box(x + 3, y + H - 2 - 2 * z, 9, z, "s")
    sx, sy = x + L + 2, y + 2
    a.box(sx, sy, S, H, "y")
    for j in range(1, H, 2):
        a.box(sx, sy + j, 1, 1, "g")
    for c in (3, 5, 6, 8):
        a.box(sx + c, sy + 3, 1, H - 6)


def crossroads(a):
    """A crossroads seen from above. Three of its roads are barred and break
    up into loose pixels: an insurer selling compulsory third-party motor
    cover may not choose its customers, set its price or cap what it owes.
    Everything goes down the one road left open, in yellow, to the tribunal,
    where more than a million claims are queued. The number of cars is
    illustrative."""
    if a.wide:
        jx, jy, rw, arms, way, run, car, bar = 14, 13, 10, {"W": 11, "N": 10, "S": 12}, "E", 32, (3, 5), 5
    else:
        jx, jy, rw, arms, way, run, car, bar = 26, 24, 12, {"N": 21, "W": 23, "E": 23}, "S", 22, (4, 6), 10

    def spot(d, far, off, long=1, wide=1, k="m"):         # far along the arm, off across it
        if d == "E":
            a.box(jx + rw + far, jy + off, long, wide, k)
        elif d == "W":
            a.box(jx - far - long, jy + off, long, wide, k)
        elif d == "S":
            a.box(jx + off, jy + rw + far, wide, long, k)
        else:
            a.box(jx + off, jy - far - long, wide, long, k)
    rng = np.random.default_rng(146)
    a.box(jx, jy, rw, rw, "s")
    for d, n in arms.items():
        spot(d, 0, 0, bar + 4, rw, "s")
        for far in range(2, bar - 2, 4):
            spot(d, far, rw // 2 - 1, 2, 2, "g")
        for i, far in enumerate(range(bar + 5, n, 2)):    # past the barrier the road breaks up
            for off in range(i % 2, rw, 2):
                if rng.random() < .95 - .8 * i / max(1, (n - bar - 6) // 2):
                    spot(d, far, off, 1, 1, "s")
        spot(d, bar, -1, 2, rw + 2)
    spot(way, 0, 0, run, rw, "y")
    cw, cl = car

    def motor(far, lane):
        spot(way, far, lane, cl, cw)
        spot(way, far + cl - 2, lane + 1, 1, cw - 2, "g")
        if cl > 5:
            spot(way, far + 1, lane + 1, 1, cw - 2, "g")
    for lane, far in zip((1, rw - 1 - cw), (2, 6)):
        i = 0
        while far + cl < run:
            motor(far, lane)
            far += cl + max(1, 4 - i)
            i += 1
    motor(-rw // 2 - 3, rw - 1 - cw)
    for far, off in ((run + 1, 1), (run + 1, rw - 3), (run + 4, rw // 2 - 1)):
        spot(way, far, off, 2, 2, "y")


def bridge(a):
    """A cable-stayed bridge. The yellow deck is one project loan, a single
    asset. It hangs from many stays, drawn only in dots: the investors who
    could each hold a part of it once the loan is securitised, and who are
    not there yet. Since 2021 a lender may securitise a single loan, and
    nobody has. Twelve stays are illustrative."""
    if a.wide:
        top, road, deep, half, foot, n, r = 60, 640, 44, 720, 840, 6, 9
    else:
        top, road, deep, half, foot, n, r = 150, 1150, 56, 700, 1450, 6, 11
    cx, step = a.cx, (half - 40) / n
    slope = (road - top - 40) / (step * n)
    a.poly([(cx - half, road), (cx + half, road), (cx + half, road + deep), (cx - half, road + deep)], "y")
    wt, wb = deep * .33, deep * .6
    a.poly([(cx - wt, top), (cx + wt, top), (cx + wb, foot), (cx - wb, foot)])
    a.poly([(cx - wb * 2.2, foot - deep * .5), (cx + wb * 2.2, foot - deep * .5), (cx + wb * 2.2, foot), (cx - wb * 2.2, foot)])
    for s in (-1, 1):
        x = cx + s * (half - deep * .9)
        a.poly([(x - deep * .4, road + deep), (x + deep * .4, road + deep), (x + deep * .4, foot), (x - deep * .4, foot)])
        for i in range(n):
            off = step * (i + 1)
            a.dot(cx + s * off, road + deep / 2, deep * .3)
            long, pitch = off * math.hypot(1, slope), 4 * r
            j = 1
            while (off - j * pitch * off / long) > 3.5 * r:
                d = j * pitch * off / long
                a.dot(cx + s * (off - d), road - d * slope, r)
                j += 1
    x = cx - half
    while x < cx + half - 60:
        a.line([(x, foot + deep * .5), (x + 60, foot + deep * .5)], 10, "s")
        x += 110


def stairs(a):
    """Two flights of stairs to the same landing, and at the foot of each a
    regulator, drawn as equal squares. One flight is solid: the airports
    regulator may appeal to the Supreme Court when a tribunal overturns its
    tariff. The other is only loose yellow pixels: an electricity commission
    may not, because the Court has called the same work quasi-judicial."""
    if a.wide:
        n, tread, rise, land, stub, top, size = 7, 3, 3, 6, 5, 6, 4
    else:
        n, tread, rise, land, stub, top, size = 7, 3, 6, 6, 5, 9, 4
    W = 2 * (stub + n * tread) + land
    x0, floor = (a.cols - W) // 2, top + n * rise
    left = [(x0 + stub + n * tread, top)]
    for i in range(n):
        x, y = left[-1]
        left += [(x, y + rise), (x - tread, y + rise)]
    a.path(left, "m", 2)
    a.box(x0 + stub + n * tread, top, land, 2)
    a.path([(2 * x0 + W - 2 - x, y) for x, y in left[:-1]], "y", 2, 3)
    a.box(x0, floor, W, 2)
    a.box(x0, floor - size, size, size); a.box(x0 + W - size, floor - size, size, size)


def scatter(rng, cells, n, gap=1):
    """n of the cells, picked so that no two come within gap of each other."""
    cells, out = list(cells), []
    for i in rng.permutation(len(cells)):
        x, y = cells[i]
        if len(out) < n and all(abs(x - p) > gap or abs(y - q) > gap for p, q in out):
            out.append((x, y))
    return out


def credit(a):
    """A pipe, and the input tax credit that should run the length of it, in
    loose pixels. The yellow deposits are where the GST law stops the
    credit: blocked credits, apportionment, refunds that leave out capital
    goods. After each one less gets through, and the tax left behind becomes
    a cost. Three deposits, and how much passes each, are illustrative."""
    rng = np.random.default_rng(2017)
    if a.wide:
        t, way, stops, humps = 18, [(3, 9), (39, 9)], (9, 24, 39), (1, 2, 4, 5, 6, 5, 4, 2, 1)
    else:
        t, way, stops, humps = 14, [(3, 4), (47, 4), (47, 26), (3, 26), (3, 48), (36, 48)], (15, 82, 143), (1, 2, 3, 4, 4, 4, 3, 2, 1)
    B, bore = t - 4, [(x + 2, y + 2) for x, y in way]
    (x0, y0), (x1, y1) = way[0], way[-1]
    a.path(way, "m", t)
    a.box(x0, y0 - 1, 3, t + 2); a.box(x1 + t - 3, y1 - 1, 3, t + 2)        # a flange at each end
    a.path(bore, "g", B)
    a.box(x0, y0 + 2, 3, B, "g"); a.box(x1 + t - 3, y1 + 2, 3, B, "g")
    far, step = {}, 0                                     # how far along the pipe each cell of the bore is
    for (p, q), (c, d) in zip(bore, bore[1:]):
        n = abs(c - p) + abs(d - q)
        for i in range(n + 1):
            x, y = p + (c - p) * i // n, q + (d - q) * i // n
            for u in range(B):
                for v in range(B):
                    if i == n or (u == 0 if q == d else v == 0):
                        more = 0 if i < n else u if c > p else B - 1 - u if c < p else v if d > q else B - 1 - v
                        far.setdefault((x + u, y + v), step + i + more)
        step += n
    clot = set()
    for s in stops:
        for i, tall in enumerate(humps):
            across = sorted(c for c, d in far.items() if d == s + i)
            clot |= set(across[:tall] + across[-tall:])
    for x, y in clot:
        a.box(x, y, 1, 1, "y")
    room = lambda x, y: {(x + u, y + v) for u in range(-1, 3) for v in range(-1, 3)}       # a pixel and the space round it
    half = len(humps) // 2
    for i, rate in enumerate((1 / 7, 1 / 16, 1 / 40, 1 / 110)):
        lo, hi = ([-half] + list(stops))[i] + half + 1, (list(stops) + [step + B])[i] + half
        cells = [c for c, d in far.items() if lo <= d <= hi and room(*c) <= far.keys() and not room(*c) & clot]
        for x, y in scatter(rng, sorted(cells), max(1, round(rate * len(cells))), 2):
            a.box(x, y, 2, 2)
    a.box(x1 + t + 1, y1 + t // 2 - 1, 2, 2)
    if not a.wide:
        a.box(x1 + t + 5, y1 + t // 2)


def review(a):
    """The book under review, with a flag at every proposal the reviewer
    stops at, each a band ending in a pixel. The dark ones he agrees with:
    templates, virtual hearings, realistic interest, costs. The three yellow
    ones come apart into loose pixels: the proposals he warns against, an
    inquisitorial system, decisions left to AI, and settled principles
    traded for indigenous instinct. Twelve flags, and where they sit, are
    illustrative."""
    tabs, doubt = (5, 7, 4, 6, 5, 8, 4, 6, 7, 5, 4, 6), (3, 7, 10)
    if a.wide:
        x, y, w, h, spine, title, thick, more = 5, 4, 41, 26, 6, (15, 9, 16, 3), 1, 3
    else:
        x, y, w, h, spine, title, thick, more = 8, 6, 38, 50, 7, (19, 13, 16, 4), 2, 0
    a.box(x, y, w, h); a.box(x + spine, y + 2, w - spine - 2, h - 4, "q")
    a.box(*title)
    for i, n in enumerate((12, 8)):
        a.box(title[0], title[1] + title[3] + 2 + i * (3 if a.wide else 4), n, thick, "s")
    a.box(x + 1, y + h, w - 2, 1, "q"); a.box(x + 1, y + h + 1, w - 2, 1, "s"); a.box(x, y + h + 2, w, 2 - a.wide)
    for i, n in enumerate(tabs):
        at = y + 3 - a.wide + i * 2 * thick
        if i in doubt:                                    # a flag that comes apart
            a.box(x + w, at, 3 + more // 3, thick, "y")
            for far in (5, 9, 14) if thick > 1 else (6, 9, 13):
                a.box(x + w + far - 1, at, thick, thick, "y")
            continue
        a.box(x + w, at, n + more, thick); a.box(x + w + n + more + 1, at, thick, thick)


def outage(a):
    """A street of three houses on one line. Where the line fails it breaks
    into loose yellow pixels: Delhi's distribution companies report a great
    many outages, about 87 a day for one of them. The two houses beyond the
    break are only dotted outlines, because two of the three companies do
    not say whether an outage reached any consumer. Three houses are
    illustrative."""
    w, loose = 14, (27, 31, 36, 42, 49, 57)
    if a.wide:
        floor, top, homes, wall = 32, 4, (10, 28, 46), 9
    else:
        floor, top, homes, wall = 57, 11, (9, 28, 47), 21
    eave = floor - wall
    a.box(3, floor, 58, 2)
    a.box(5, top, 2, floor - top); a.box(3, top + 2, 6, 2)
    a.box(3, top + 1); a.box(8, top + 1)
    a.box(9, top + 2, homes[0] + w + 1 - 9, 2)            # the line, as far as it holds
    a.box(homes[0] + w // 2, top + 4, 1, eave - w // 2 - top - 4)             # the drop to the first house
    for x in loose:
        a.box(x, top + 2, 2, 2, "y")
    for n, x in enumerate(homes):
        for r in range(w // 2):
            if n == 0:
                a.box(x + w // 2 - r - 1, eave - w // 2 + r, 2 * r + 2, 1)
            elif r % 2 == 0:
                a.box(x + w // 2 - r - 1, eave - w // 2 + r); a.box(x + w // 2 + r, eave - w // 2 + r)
        if n:
            for y in range(eave + 1, floor - 1, 2):
                a.box(x, y); a.box(x + w - 1, y)
            continue
        a.box(x, eave, w, wall)
        a.box(x + 3, floor - 6, 3, 6, "g")
        for i, y in enumerate(range(eave + 3, floor - 5, 7)):
            a.box(x + 8, y, 3, 3 + (not a.wide), "g")
            if y < floor - 14:
                a.box(x + 3, y, 3, 4, "g")


def baseline(a):
    """A cheque, and the twelve hearing dates a cheque dishonour case took
    in Kollam before the reform (the median: 609 days, 12 hearings). Only
    two of the twelve are solid: 19% of hearings were substantive, and the
    first of them came after 240 days, about the fifth date. The other ten
    are single loose pixels: dates on which nothing moved. Two in twelve is
    17%."""
    if a.wide:
        x, y, w, h, lx, ly, lw, lh, per, px, py = 3, 9, 29, 17, 35, 5, 4, 7, 4, 7, 10
        a.box(x, y, w, h); a.box(x + 1, y + 1, w - 2, h - 2, "g")
        a.path([(x + 1, y + 3), (x + 3, y + 1)]); a.path([(x + 1, y + 7), (x + 7, y + 1)])
        a.box(x + 10, y + 2, 6, 2)
        for i in range(3):
            a.box(x + w - 4 - i * 3, y + 2, 2, 2)
        a.box(x + 10, y + 6, w - 13, 1, "s"); a.box(x + 3, y + 9, w - 16, 1, "s")
        a.box(x + w - 11, y + 8, 9, 4); a.box(x + w - 10, y + 9, 7, 2, "g")
        sx, sy = x + w - 11, y + h - 3
        a.path([(sx, sy), (sx + 1, sy - 1), (sx + 2, sy), (sx + 3, sy - 1), (sx + 4, sy)]); a.box(sx + 5, sy, 4, 1)
        code = 7
    else:
        x, y, w, h, lx, ly, lw, lh, per, px, py = 6, 6, 52, 23, 6, 34, 7, 10, 6, 9, 14
        a.box(x, y, w, h); a.box(x + 1, y + 1, w - 2, h - 2, "g")
        a.path([(x + 1, y + 6), (x + 6, y + 1)]); a.path([(x + 1, y + 10), (x + 10, y + 1)])
        a.box(x + 14, y + 3, 10, 2)
        for i in range(4):
            a.box(x + w - 5 - i * 3, y + 3, 2, 2)
        a.box(x + 14, y + 8, w - 18, 1, "s"); a.box(x + 4, y + 12, w - 23, 1, "s")
        a.box(x + w - 16, y + 10, 13, 5); a.box(x + w - 15, y + 11, 11, 3, "g"); a.box(x + w - 13, y + 12, 7, 1)
        sx, sy = x + w - 17, y + h - 4
        a.path([(sx, sy), (sx + 2, sy - 2), (sx + 4, sy), (sx + 6, sy - 2), (sx + 8, sy)]); a.box(sx + 9, sy, 5, 1)
        code = 11
    for i in range(code):                                 # the code line
        if i % 4 != 3:
            a.box(x + 3 + i * 2, y + h - 4, 1, 2)
    for n in range(12):
        u, v = lx + n % per * px, ly + n // per * py
        if n in (4, 9):
            a.box(u, v, lw, 2); a.box(u, v + 2, lw, lh - 2, "y")          # a date with something written on it
            a.box(u + 1, v + 4, lw - 2, 1); a.box(u + 1, v + 6 - (lw < 6), lw - 4 + (lw < 6), lw > 4)
        else:
            a.box(u + lw // 2 - 1, v + lh // 2 - 1, 2 + lw % 2, 2 + lw % 2)


def costs(a):
    """A bill of costs, as long as a till receipt: one line for each of
    twenty-five decisions, each a band ending in a pixel where the costs
    order would be. One line is marked in yellow and has an amount. The
    Bombay High Court ordered costs in 4 of its 102 arbitration decisions of
    2023 and 2024 (3.9%), which is one in twenty-five. The wide picture has
    the same bill in two columns."""
    lens = (14, 19, 11, 16, 21, 13, 18, 10, 15, 20, 12, 17, 22, 14, 9, 19, 16, 11, 20, 13, 18, 10, 15, 21, 12)
    paid = 16
    if a.wide:
        x, y, w, h, head, first, cols, cut = 3, 2, 58, 32, (6, 4, 14, 2), 8, ((6, 13, 29), (35, 12, 58)), lambda n: 6 + n * 2 // 3
    else:
        x, y, w, h, head, first, cols, cut = 15, 3, 34, 58, (18, 6, 14, 3), 11, ((18, 25, 45),), lambda n: n
    a.box(x, y, w, h, "q")
    for u in range(w):                                    # the torn end
        if u % 4 < 3:
            a.box(x + u, y + h, 1, 1, "q")
        if u % 4 == 1:
            a.box(x + u, y + h + 1, 1, 1, "q")
    a.box(*head)
    i = 0
    for left, count, end in cols:
        for row in range(count):
            at = first + row * 2
            if i == paid:
                a.box(left - 2 if a.wide else x, at - 1, x + w - left + 2 if a.wide else w, 3, "y")
                a.box(end - 4, at, 5, 1)
            else:
                a.box(end, at)
            a.box(left, at, cut(lens[i]), 1)
            i += 1


def pension(a):
    """A combination padlock with four wheels, one for each thing that
    makes a saving scheme a pension: it is compulsory, it is locked in until
    old age, it is cheap to run, and it pays out as an income. One wheel is
    only loose yellow pixels: take any one away and what is left is an
    ordinary investment account. Which wheel is illustrative. In the wide
    picture the lock lies on its side."""
    if a.wide:
        put = lambda t, v, lt, lv, k="m": a.box(t, v, lt, lv, k)
        t0, v0, bow, legs, thick, body, deep, wheel, gap = 3, 3, 18, 23, 4, 35, 30, (4, 21), 2
    else:
        put = lambda t, v, lt, lv, k="m": a.box(v, t, lv, lt, k)
        t0, v0, bow, legs, thick, body, deep, wheel, gap = 5, 8, 28, 25, 5, 29, 48, (8, 14), 3
    mid = v0 + deep // 2
    put(t0, mid - bow // 2 + 2, thick, bow - 4); put(t0 + 1, mid - bow // 2 + 1, thick - 1, bow - 2)
    for v in (mid - bow // 2, mid + bow // 2 - thick):
        put(t0 + 2, v, legs - 2, thick)
    put(t0 + thick, mid - bow // 2 + thick, 1, 1); put(t0 + thick, mid + bow // 2 - thick - 1, 1, 1)
    top = t0 + legs
    put(top, v0, body, deep); put(top + 2, v0 + 2, body - 4, deep - 4, "g")
    for t, v in ((top, v0), (top + body - 1, v0), (top, v0 + deep - 1), (top + body - 1, v0 + deep - 1)):
        put(t, v, 1, 1, "g")
    wt, wv = wheel
    first, at = v0 + (deep - 4 * wt - 3 * gap) // 2, top + (body - wv) // 2
    for i in range(4):
        v = first + i * (wt + gap)
        if i == 2:
            for du, dv in ((0, 0), (5, 1), (2, 4), (6, 6), (0, 8), (4, 10), (7, 12), (2, 13), (5, 16), (0, 18)):
                if dv + 2 <= wv and du * wt // 8 + 2 <= wt:
                    put(at + dv, v + du * wt // 8, 2, 2, "y")
            continue
        put(at, v, wv, wt); put(at + wv // 2 - 2, v + (1 if a.wide else 2), 4, wt - (2 if a.wide else 4), "g")


def meters(a):
    """Two electricity meters on the same kind of home, a household in the
    richest quarter of urban India. Under each is what it pays for
    electricity in a month, one square for every Rs 75. Twenty squares in
    Bombay, Delhi and Calcutta, where distribution is private (Rs 1,500).
    One square, in yellow, in Bangalore and Madras, where it is public
    (Rs 75); the small dots are the nineteen that are not paid."""
    if a.wide:
        xs, y, w, body, glass, digits, plug, per, size, gap = (3, 33), 2, 28, 16, (3, 2, 22, 6), 6, (4, 20, 5), 7, 2, 1
    else:
        xs, y, w, body, glass, digits, plug, per, size, gap = (6, 36), 5, 22, 22, (3, 3, 16, 8), 5, (3, 16, 5), 4, 3, 2
    for side, x in enumerate(xs):
        a.box(x, y, w, body)
        for cx, cy in ((x, y), (x + w - 1, y), (x, y + body - 1), (x + w - 1, y + body - 1)):
            a.box(cx, cy, 1, 1, "g")
        gx, gy, gw, gh = glass
        a.box(x + gx, y + gy, gw, gh, "g")
        for i in range(digits):
            a.box(x + gx + (gw - digits * 3 + 1) // 2 + i * 3, y + gy + (gh - 4) // 2, 2, 4)
        ly = y + gy + gh + 3 - a.wide
        a.box(x + gx, ly, gw, 1, "g"); a.box(x + gx + gw // 3, ly, 2, 1)         # the slot of the turning disc
        a.box(x + gx, ly + 3, 2, 2, "g")
        inset, pw, ph = plug
        a.box(x + inset, y + body, pw, ph)
        top = y + body + ph + (5 if not a.wide else 4)
        x0 = x + (w - per * (size + gap) + gap) // 2
        for n in range(20):
            u, v = x0 + n % per * (size + gap), top + n // per * (size + gap)
            if side == 0:
                a.box(u, v, size, size)
            elif n == 0:
                a.box(u, v, size, size, "y")
            else:
                a.box(u + (size - 1) // 2, v + (size - 1) // 2, 1, 1, "s")


def rights(a):
    """A house on its plot, drawn with twenty-six pixels, one for each of
    the interviews. The house is only an outline because the right to
    property was taken out of the list of fundamental rights in 1978. The
    plot is solid yellow because the people interviewed still treat
    property as the ground the other freedoms stand on."""
    if a.wide:
        d, roof, walls, door, plot = 2, [(31 - 3 * i, 2 + 2 * i) for i in range(9)], [(7, 21 + 3 * j) for j in range(4)], (31, 30), (3, 33, 58, 3)
    else:
        a.shift = (1, 0)
        d, roof, walls, door, plot = 3, [(7 + 4 * i, 29 - 4 * i) for i in range(6)] + [(31, 5)], [(7, 33 + 4 * j) for j in range(6)], (31, 53), (4, 58, 57, 4)
    spots = set()
    for x, y in roof + walls + [door]:
        spots |= {(x, y), (62 - x, y)}
    assert len(spots) == 26
    for x, y in spots:
        a.box(x, y, d, d)
    a.box(*plot, "y")


def aqui(a):
    """A particle sensor plugged into a phone. The loose pixels are the
    dust in the air, coarse and fine, which nobody can see; on the screen
    they become a reading, in yellow. A sensor of about Rs 1,200 borrows
    the phone's screen, battery and processor, so the monitor costs about
    Rs 2,000 where a commercial one costs Rs 10,000. The number of
    particles is illustrative."""
    if a.wide:
        box, fan, pipe, phone, way = (17, 7, 22, 22), (20, 10, 12), (14, 11, 3, 4), (46, 3, 15, 30), [(27, 29), (27, 33), (52, 33)]
        big = ((5, 8), (9, 16), (4, 24), (10, 28), (8, 3), (11, 12))
        small = ((11, 6), (3, 13), (12, 21), (6, 20), (7, 31), (3, 30), (13, 25), (6, 13), (3, 4), (13, 16), (8, 24), (2, 19))
        seen = ((50, 21, 2), (54, 23, 1), (56, 21, 1), (52, 26, 1), (55, 26, 2), (50, 25, 1))
    else:
        box, fan, pipe, phone, way = (5, 22, 26, 26), (8, 25, 14), (23, 18, 4, 4), (39, 7, 20, 52), [(17, 48), (17, 60), (48, 60), (48, 59)]
        big = ((6, 5), (15, 9), (27, 4), (33, 12), (20, 13), (25, 9), (9, 15))
        small = ((10, 12), (4, 15), (12, 3), (22, 6), (30, 8), (35, 5), (28, 14), (18, 4), (4, 10), (34, 17), (15, 16), (23, 15), (31, 3))
        seen = ((43, 36, 2), (48, 39, 1), (53, 36, 2), (45, 43, 1), (51, 44, 2), (55, 41, 1), (43, 48, 2), (49, 49, 1), (54, 48, 1))
    a.box(*box)
    fx, fy, fd = fan
    disc(a, fx, fy, fd, "g"); disc(a, fx + fd // 2 - 2, fy + fd // 2 - 2, 4)
    a.box(box[0] + box[2] - 9, box[1] + box[3] - 5, 6, 1, "g"); a.box(box[0] + box[2] - 9, box[1] + box[3] - 3, 4, 1, "g")
    a.box(*pipe)
    for x, y in big:
        a.box(x, y, 2, 2)
    for x, y in small:
        a.box(x, y)
    px, py, pw, ph = phone
    a.path(way, "m", 2)
    a.box(*phone)
    for cx, cy in ((px, py), (px + pw - 1, py), (px, py + ph - 1), (px + pw - 1, py + ph - 1)):
        a.box(cx, cy, 1, 1, "g")
    top = 3 if a.wide else 4
    a.box(px + 2, py + top, pw - 4, ph - 2 * top, "g")
    a.box(px + pw // 2 - 2, py + 1 + (not a.wide), 4, 1, "g")
    a.box(px + 4, py + top + 2, pw - 10, 1, "s"); a.box(px + 4, py + top + 4, pw - 12, 1, "s")
    a.box(px + 4, py + top + 7 + 3 * (not a.wide), pw - 8, 6 + 5 * (not a.wide), "y")
    for x, y, s in seen:
        a.box(x, y, s, s, "y")


def families(a):
    """Six folders, one for each case filed, and four yellow slips sticking
    out of them: the interim applications and other sub-cases that belong to
    a main case and are heard with it. Official figures count all ten. On
    the Original Side of the Bombay High Court 40% of filings are sub-cases
    (95,435 of 2,36,953), so the caseload is overcounted by 66%. Most cases
    have none and a suit has several, as here."""
    if a.wide:
        cols, rows, w, h, tab, slip, subs = (3, 23, 43), (8, 24), 17, 10, 6, (3, 3), (3, 0, 0, 0, 1, 0)
    else:
        cols, rows, w, h, tab, slip, subs = (5, 35), (8, 28, 48), 24, 13, 8, (4, 4), (3, 0, 0, 1, 0, 0)
    for n, k in enumerate(subs):
        x, y = cols[n % len(cols)], rows[n // len(cols)]
        a.box(x, y - 2, tab, 2); a.box(x, y, w, h); a.box(x + 2, y + 2, w - 4, h - 4, "g")
        a.box(x + 4, y + h // 2 - 1, w // 2 - 2, 3 - a.wide)
        for j in range(k):
            a.box(x + w - slip[0] - j * (slip[0] + 1), y - slip[1], *slip, "y")


def envelope(a, x, y, w, h, k="m", fill="g"):
    """An envelope w by h, w odd, its flap a V from the two top corners."""
    a.box(x, y, w, h, k); a.box(x + 1, y + 1, w - 2, h - 2, fill)
    deep = (h - 1) // 2
    for i in range(1, w // 2 + 1):
        j = (2 * i * deep + w // 2) // (w - 1)
        a.box(x + i, y + j, 1, 1, k); a.box(x + w - 1 - i, y + j, 1, 1, k)


def remand(a):
    """Five appeals against a regulator's order, each an envelope at the end
    of its dotted way to the tribunal. Four are decided there. The fifth, in
    yellow, has gone all the way and come back to where it started: the
    Appellate Tribunal for Electricity remanded one case in five (200 of 919,
    2013 to 2022), and in 2024 more often than not for reasons the law on
    remand does not recognise. Which of the five is illustrative. In the
    square the appeals travel across; in the wide one they travel down."""
    back = 3
    if a.wide:
        a.shift = (1, 0)
        w, h = 9, 7
        for n, c in enumerate((7, 19, 31, 43, 55)):
            if n != back:
                for y in range(3, 24, 2):
                    a.box(c, y)
                envelope(a, c - w // 2, 26, w, h)
                continue
            envelope(a, c - w // 2, 3, w, h, "m", "y")
            for y in range(12, 32, 2):                    # the way out
                a.box(c - 3, y)
            for u in (-3, -1, 1):
                a.box(c + u, 33)
            for y in range(30, 17, -4):                   # and the way back
                a.box(c + 2, y, 2, 2, "y")
            a.box(c + 2, 12, 2, 1, "y"); a.box(c + 1, 13, 4, 2, "y"); a.box(c, 15, 6, 1, "y")
        return
    w, h = 17, 9
    for n in range(5):
        y = 6 + n * 11
        if n != back:
            for x in range(5, 40, 2):
                a.box(x, y + 4)
            envelope(a, 42, y, w, h)
            continue
        envelope(a, 5, y, w, h, "m", "y")
        for x in range(25, 58, 2):                        # the way out
            a.box(x, y + 1)
        for v in (1, 3, 5):
            a.box(59, y + v)
        for x in range(54, 29, -4):                       # and the way back
            a.box(x, y + 5, 2, 2, "y")
        a.box(24, y + 5, 1, 2, "y"); a.box(25, y + 4, 2, 4, "y"); a.box(27, y + 3, 1, 6, "y")


def lamps(a):
    """A control-room panel with a lamp for each of India's 72 electricity
    distribution companies. Thirty-six never come on, and are single loose
    pixels: those companies publish nothing about outages. Twenty-eight are
    dark squares: some outage data, for scattered years or for today only.
    The eight yellow ones are the companies whose data goes back at least
    five years. Which lamp is which is illustrative. The panel is nine
    lamps by eight in the square and twelve by six in the wide one."""
    rng = np.random.default_rng(5)
    kinds = rng.permutation(["off"] * 36 + ["some"] * 28 + ["long"] * 8)
    if a.wide:
        fx, fy, fw, fh, t, cols, x0, y0, pitch = 3, 3, 58, 30, 1, 12, 6, 7, 4
    else:
        a.shift = (1, 0)
        fx, fy, fw, fh, t, cols, x0, y0, pitch = 3, 3, 57, 58, 2, 9, 10, 9, 5
    a.box(fx, fy, fw, fh); a.box(fx + t, fy + t, fw - 2 * t, fh - 2 * t, "g")
    for n, kind in enumerate(kinds):
        x, y = x0 + n % cols * pitch, y0 + n // cols * pitch
        if kind == "off":
            a.box(x + 1, y + 1)
        else:
            a.box(x, y, 3, 3, "y" if kind == "long" else "m")
    if a.wide:                                            # the controls: two knobs and three switches
        a.box(54, 6, 1, 24, "s")
        for y in (7, 12):
            a.box(56, y, 3, 3); a.box(57, y + 1, 1, 1, "g")
        for y in (19, 23, 27):
            a.box(56, y, 3, 2, "s")
    else:
        a.box(8, 49, 47, 1, "s")
        for x in (10, 19, 28):
            disc(a, x, 51, 6); a.box(x + 2, 53, 2, 2, "g")
        for x in (40, 45, 50):
            a.box(x, 51, 2, 6, "s"); a.box(x, 51, 2, 2)


def target(a):
    """A target. The bull is the 4% inflation target. The yellow ring round
    it is one percentage point either side, the 3 to 5% band the article
    asks for. The ring beyond it, out to the dotted edge, is the rest of
    today's 2 to 6% band, and is coming apart into loose pixels: the part
    to give up. Radii are to scale, one point of inflation to the width of
    the yellow ring. In the wide picture the loose pixels drift off to the sides."""
    rng = np.random.default_rng(4)
    cx, cy, U, bull = a.cols / 2, a.rows / 2, (8 if a.wide else 14), (2 if a.wide else 3)
    far = lambda x, y: math.hypot(x + .5 - cx, y + .5 - cy)
    loose = []
    for y in range(a.rows):
        for x in range(a.cols):
            r = far(x, y)
            if r <= bull:
                a.box(x, y)
            elif r <= U - 1:
                a.box(x, y, 1, 1, "y")
            elif r <= U + .6:
                a.box(x, y)
            elif r >= U + 2.5:
                loose.append((x, y))
    n = round(TAU * 2 * U / 3)                            # the old edge of the band, dotted
    edge = {(int(cx + 2 * U * math.cos(TAU * i / n)), int(cy + 2 * U * math.sin(TAU * i / n))) for i in range(n)}
    for x, y in edge:
        a.box(x, y, 1, 1, "s")
    near = lambda x, y: any(abs(x - p) <= 1 and abs(y - q) <= 1 for p, q in edge)
    if a.wide:
        inner = [c for c in loose if far(*c) <= 2 * U - 2 and not near(*c)]
        outer = [(x, y) for x, y in loose if far(x, y) > 2 * U + 1.5 and 2 < y < a.rows - 3 and 3 <= x <= 60]
        big = scatter(rng, [c for c in inner if far(*c) <= 1.5 * U and far(c[0] + 1, c[1] + 1) <= 2 * U - 2], 16, 2)
        for x, y in big:
            a.box(x, y, 2, 2)
        free = lambda c: all(not (p - 1 <= c[0] <= p + 2 and q - 1 <= c[1] <= q + 2) for p, q in big)
        drift = scatter(rng, [c for c in outer if abs(c[0] + .5 - cx) <= 24], 26, 2)
        drift += scatter(rng, [c for c in outer if abs(c[0] + .5 - cx) > 24], 7, 2)
        for x, y in scatter(rng, [c for c in inner if free(c)], 30, 1) + drift:
            a.box(x, y)
        return
    inner = [c for c in loose if far(*c) <= 2 * U - 2]
    big = scatter(rng, [c for c in inner if far(*c) <= 1.55 * U and far(c[0] + 1, c[1] + 1) <= 1.6 * U], 44, 2)
    for x, y in big:
        a.box(x, y, 2, 2)
    free = lambda c: all(not (p - 1 <= c[0] <= p + 2 and q - 1 <= c[1] <= q + 2) for p, q in big)
    for x, y in scatter(rng, [c for c in inner if free(c) and far(*c) > 1.45 * U], 70, 1):
        a.box(x, y)


def abacus(a):
    """A counting frame with ten rods, one for each test in the score card
    for public consultations, and five beads on each, one for each point.
    The dark beads are the 37 points out of 50 that the consultation on
    Kerala's draft IT policy scored: 5, 5, 4, 4, then 5, 4, then 2, 3, then
    1, 4. The yellow beads, pushed to the far end, are the 13 it lost, most
    of them on how feedback was collected and whether what came in was ever
    published. The rods sit in the score card's four groups. They run
    across in the square and down in the wide one."""
    got, group = (5, 5, 4, 4, 5, 4, 2, 3, 1, 4), (0, 0, 0, 0, 1, 1, 2, 2, 3, 3)
    assert sum(got) == 37
    lo, long = (2, 33) if a.wide else (3, 58)             # where the frame starts along the rods, and its length
    a.box(3, lo, 58, long) if a.wide else a.box(lo, 3, long, 58)
    a.box(5, lo + 2, 54, long - 4, "g") if a.wide else a.box(lo + 2, 5, long - 4, 54, "g")
    for i, n in enumerate(got):
        c = 6 + i * 5 + group[i]
        a.box(c + 1, lo + 2, 2, long - 4, "q") if a.wide else a.box(lo + 2, c + 1, long - 4, 2, "q")
        for j in range(5):
            if a.wide:                                    # scored beads sit at the bottom
                disc(a, c, lo + long - 7 - j * 5 if j < n else lo + 3 + (4 - j) * 5, 4, "m" if j < n else "y")
            else:                                         # and at the left
                disc(a, lo + 4 + j * 5 if j < n else lo + long - 8 - (4 - j) * 5, c, 4, "m" if j < n else "y")


def barrage(a):
    """A barrage across a river, seen from downstream: four piers built of
    blocks, a deck with a hoist over each bay, and three gates. The gates
    are the article's three locks on Chinese capital in Indian
    infrastructure: no say in running the asset, no Chinese technology in
    it, and a start with plain roads, bridges and canals only. Each is let
    down almost to the sill, and what comes through under it is a thin
    stream of loose pixels. How far the gates are open is illustrative."""
    rng = np.random.default_rng(3)
    a.shift = (1, 0)
    if a.wide:
        hoist, deck, gate, sill, end, river = (2, 2), (4, 2), (11, 10), 23, 30, (32, 34)
    else:
        hoist, deck, gate, sill, end, river = (4, 4), (9, 3), (19, 20), 42, 54, (57, 59, 61)
    top = deck[0] + deck[1]
    a.box(3, deck[0], 57, deck[1])
    for x in range(4, 59, 2):                             # the railing
        a.box(x, deck[0] - 2)
    for x in (4, 21, 38, 55):                             # piers, block on block
        for y in range(top, sill):
            if (y - top) % 4 != 3:
                a.box(x, y, 4, 1, "s")
    a.box(3, sill, 57, 2)
    for n, x in enumerate((8, 25, 42)):
        a.box(x + 4, hoist[0], 5, hoist[1] + 1, "g"); a.box(x + 4, hoist[0], 5, hoist[1])
        a.box(x + 6, top, 1, gate[0] - top)
        a.box(x, gate[0], 13, gate[1], "y")
        for y in range(gate[0] + 3, gate[0] + gate[1] - 2, 5 if a.wide else 6):      # its stiffening ribs
            a.box(x + 1, y, 11, 1, "g")
        for u in (1, 4, 8, 11):                           # what gets under the gate
            a.box(x + u, sill - 2)
        rows = list(range(sill + 3, end + 1, 2))
        for i, y in enumerate(rows):                      # and falls away below the sill
            cells = [(x + 1 + u, y) for u in range(i % 2, 11, 2)]
            for cx, cy in scatter(rng, cells, max(1, round(5 - 3.5 * i / max(1, len(rows) - 1))), 1):
                a.box(cx, cy)
    for i, y in enumerate(river):
        for x in range(4 + 3 * (i % 2), 58, 6):
            a.box(x, y, 3, 1, "s")


def racks(a):
    """Three racks of servers in a data centre, every unit a band ending in
    its light. Two feeds come out of the floor: the power supply, which
    ends in a plug, and the network, which ends in a router. Both break up
    into loose yellow pixels before they get there. The article's point is
    that India's AI plans rest on those two things, and that grid outages
    and internet shutdowns (India ordered 28% of the world's in 2024) make
    both unreliable. The number of units, and where each feed fails, are
    illustrative."""
    if a.wide:
        xs, w, top, units, band, down, mast = (9, 25, 41), 14, 2, 4, 5, 5, 2
    else:
        xs, w, top, units, band, down, mast = (5, 24, 43), 16, 4, 8, 7, 10, 5
    tall = 4 * units + 5
    floor = top + tall + 1
    for x in xs:
        a.box(x, top, w, tall); a.box(x + 1, top + 2, w - 2, tall - 3, "g")
        for j in range(units):
            y = top + 4 + j * 4
            a.box(x + 3, y, band, 2); a.box(x + 4 + band, y, 2, 2)
        a.box(x + 1, floor - 1, 3, 1); a.box(x + w - 4, floor - 1, 3, 1)
    a.box(3, floor, 58, 1, "s")
    y = floor + down
    a.box(30, floor + 1, 2, down + 1); a.box(27, y, 3, 2)                      # the power cable, as far as it holds
    a.box(33, floor + 1, 2, down + 1); a.box(35, y, 3, 2)                      # and the network cable
    for x in (23, 19, 15, 40, 44, 48):                    # where each fails
        a.box(x, y, 2, 2, "y")
    a.box(8, y - 1, 5, 4); a.box(6, y - 1, 2, 1); a.box(6, y + 2, 2, 1)       # a plug
    a.box(52, y - 1, 8, 4)                                # a router
    for x in (54, 56):
        a.box(x, y, 1, 1, "g")
    for x in (53, 58):
        a.box(x, y - 1 - mast, 1, mast)


def controls(a):
    """The controls of a car: a steering wheel and two pedals. The book
    under review likens a teenager's brain to a fast, untested car. The
    part that drives impulse and reward, its accelerator, is fully there:
    the solid pedal. The part that plans and holds back, its brake, is
    still being built: the pedal drawn only in loose yellow pixels.
    Resilience, the book says, is what parents help build in the
    meantime."""
    if a.wide:
        wx, wy, d, rim, hub, brake, gas, arm, floor = 5, 3, 30, 4, 8, (38, 14, 14, 14), (56, 12, 6, 18), 9, (36, 32, 26)
    else:
        wx, wy, d, rim, hub, brake, gas, arm, floor = 15, 3, 34, 4, 10, (13, 46, 17, 14), (43, 44, 8, 16), 6, (8, 61, 48)
    mid = d // 2
    disc(a, wx, wy, d); disc(a, wx + rim, wy + rim, d - 2 * rim, "g")
    a.box(wx + rim, wy + mid - 2, d - 2 * rim, 4)
    a.box(wx + mid - 2, wy + mid, 4, mid - rim)
    disc(a, wx + mid - hub // 2, wy + mid - hub // 2, hub)
    a.box(wx + mid - 1, wy + mid - 1, 2, 2, "g")
    gx, gy, gw, gh = gas
    a.box(gx, gy, gw, gh); a.box(gx + gw // 2 - 1, brake[1] - arm, 2, gy - brake[1] + arm)
    for y in range(gy + 2, gy + gh - 1, 3):               # its tread
        a.box(gx + 1, y, gw - 2, 1, "g")
    bx, by, bw, bh = brake                                # the brake: the same pedal, not yet there
    a.path([(bx, by), (bx + bw - 2, by), (bx + bw - 2, by + bh - 2), (bx, by + bh - 2), (bx, by)], "y", 2, 3)
    a.path([(bx + bw // 2 - 1, by - 3), (bx + bw // 2 - 1, by - arm)], "y", 2, 3)
    a.box(*floor, 1, "s")


def seat(a, x, y, n, back, k="m", loose=False):
    """A chair seen from above: a seat n across, its back on the N, S, E or W side."""
    bx, by, bw, bh = {"N": (x, y - 3, n, 2), "S": (x, y + n + 1, n, 2), "W": (x - 3, y, 2, n), "E": (x + n + 1, y, 2, n)}[back]
    if not loose:
        a.box(x, y, n, n, k); a.box(bx, by, bw, bh, k)
        return
    for i in range(0, n, 2):
        for u, v in ((x + i, y), (x + i, y + n - 1), (x, y + i), (x + n - 1, y + i)):
            a.box(u, v, 1, 1, k)
    for i in range(0, max(bw, bh), 2):
        a.box(bx + (i if bw > bh else 0), by + (0 if bw > bh else i), 1, 1, k)


def table(a):
    """A negotiating table seen from above, a draft agreement on it, and
    eight chairs drawn up to it. Seven are the advanced economies other
    than the United States that still want open trade: the article names
    the UK, the EU, Japan, Canada, Australia and South Korea, and others.
    The yellow chair is India's: a place among the founders of a new, deep
    trade arrangement. The two large chairs standing apart, drawn only in
    loose pixels, are the United States and China, to be dealt with later
    and from strength. Seven chairs, and the sizes, are illustrative."""
    if a.wide:
        n, big, tx, ty, tw, th = 5, 7, 14, 12, 36, 12
        seats = [(18, 6, "N"), (30, 6, "N"), (42, 6, "N"), (18, 25, "S"), (30, 25, "S"), (42, 25, "S"),
                 (8, 16, "W"), (51, 16, "E")]
        away, mine, sheet = [(53, 5, "N"), (4, 24, "S")], 4, (27, 15, 10, 6)
    else:
        n, big, tx, ty, tw, th = 6, 9, 20, 20, 24, 24
        seats = [(22, 12, "N"), (36, 12, "N"), (22, 46, "S"), (36, 46, "S"), (12, 22, "W"), (12, 36, "W"),
                 (46, 22, "E"), (46, 36, "E")]
        away, mine, sheet = [(50, 6, "N"), (5, 49, "S")], 3, (27, 25, 10, 14)
    a.box(tx, ty, tw, th); a.box(tx + 2, ty + 2, tw - 4, th - 4, "g")
    sx, sy, sw, sh = sheet
    a.box(sx, sy, sw, sh, "q")
    for i, y in enumerate(range(sy + 2, sy + sh - 1, 2)):
        a.box(sx + 2, y, (6, 5, 6, 3, 6, 4)[i % 6], 1)
    for i, (x, y, back) in enumerate(seats):
        seat(a, x, y, n, back, "y" if i == mine else "m")
    for x, y, back in away:
        seat(a, x, y, big, back, "m", True)


def frontlights(a):
    """Night, seen by a satellite: the lights of two economies either side
    of a front, which is the dark band with nothing in it. Lights are few
    and dim near the front and brighter far from it: radiance in the
    Russian regions near Ukraine fell by 10 to 58.8% while the eastern
    regions grew by 8 to 18.56%. The yellow marks are each economy's
    centre of gravity: a ring where it was, a dotted track, and a square
    where it is now. Russia's moved 245 km east between January 2019 and
    January 2025; Ukraine's moved west. The lights, the scale and the size
    of Ukraine's move are illustrative, and this is not a map."""
    rng = np.random.default_rng(2022)
    if a.wide:
        top, end, front, row = 11, 34, 21, 22
        body, cells, dish = (44, 3, 4, 4), ((35, 38, 41, 49, 52, 55), 4, 2), (45, 7, 2, 1)
    else:
        top, end, front, row = 17, 61, 21, 39
        body, cells, dish = (40, 4, 6, 6), ((30, 33, 36, 47, 50, 53), 5, 4), (42, 10, 2, 2)
    a.box(*body)
    xs, cy, ch = cells
    for x in xs:
        a.box(x, cy, 2, ch, "s")
    a.box(xs[2] + 2, cy + ch // 2 - (ch > 2), xs[3] - xs[2] - 2, 1 + (ch > 2), "s"); a.box(*body)
    a.box(*dish, "s")
    marks = ((14, 8, 4), (33, 44, 5))                     # was, is, size
    clear = lambda x, y: not any(min(p, q) - 3 <= x <= max(p, q) + s + 2 and row - 3 <= y <= row + s + 2 for p, q, s in marks)
    field = [(x, y) for y in range(top, end) for x in range(3, 61) if clear(x, y)]
    away = lambda c: abs(c[0] + .5 - front)
    faint = scatter(rng, [c for c in field if 3 <= away(c) < 9], 26, 1)
    dim = scatter(rng, [c for c in field if 6 <= away(c) < 18], 60 if not a.wide else 34, 1)
    lit = scatter(rng, [c for c in field if away(c) >= 14 and (c[0] > front or away(c) >= 16)], 110 if not a.wide else 60, 1)
    for x, y in faint:
        a.box(x, y, 1, 1, "q")
    for x, y in dim:
        a.box(x, y, 1, 1, "s")
    for x, y in lit:
        a.box(x, y)
    big = scatter(rng, [c for c in field if c[0] - front >= 22 and clear(c[0] + 1, c[1] + 1) and c[0] < 59 and c[1] < end - 1],
                  26 if not a.wide else 14, 3)
    for x, y in big:
        a.box(x - 1, y - 1, 4, 4, "g"); a.box(x, y, 2, 2)
    for was, now, s in marks:
        for u, v in ((0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2)):
            a.box(was + u, row + v, 1, 1, "y")
        step = 1 if now > was else -1
        for x in range(was + (4 if step > 0 else -2), now - 1 if step > 0 else now + s, 2 * step):
            a.box(x, row + 1, 1, 1, "y")
        a.box(now, row + 1 - s // 2, s, s, "y")


def crate(a):
    """A crate on a pallet: a company's goods, given to a lender as
    security. It carries three tags, because the same charge has to be
    registered three times under three laws: with the Registrar of
    Companies, with the central registry CERSAI, and with an information
    utility. The dark tag is the one registration that should be enough.
    The two yellow ones are the extra two."""
    a.shift = (1, 0)
    if a.wide:
        x, y, w, h, feet, tags, tw, th = 10, 3, 43, 26, 2, ((15, 9), (27, 13), (39, 8)), 9, 12
    else:
        x, y, w, h, feet, tags, tw, th = 7, 5, 49, 51, 3, ((12, 16), (26, 24), (40, 14)), 11, 17
    a.box(x, y, w, h); a.box(x + 3, y + 3, w - 6, h - 6, "g")
    for sx in range(x + 4, x + w - 4, 6):                 # the slats
        a.box(sx, y + 3, 5, h - 6, "s")
    for cx, cy in ((x + 1, y + 1), (x + w - 2, y + 1), (x + 1, y + h - 2), (x + w - 2, y + h - 2)):
        a.box(cx, cy, 1, 1, "g")
    for fx in (x + 2, x + w // 2 - 3, x + w - 9):
        a.box(fx, y + h, 7, feet)
    a.box(x - 1, y + h + feet, w + 2, 1)
    for n, (tx, ty) in enumerate(tags):
        k, ink = ("m", "g") if n == 0 else ("y", "m")
        mid = tx + tw // 2
        for sy in range(y + 3, ty + 1, 2):                # the string
            a.box(mid, sy)
        a.box(mid, y + 1, 1, 1, "g")
        a.box(tx + 2, ty, tw - 4, 1, k); a.box(tx + 1, ty + 1, tw - 2, 1, k); a.box(tx, ty + 2, tw, th - 2, k)
        a.box(mid, ty + 2, 1, 1, ink)
        a.box(tx + 2, ty + th // 2, tw - 4, 1, ink); a.box(tx + 2, ty + th // 2 + 3, tw - 6, 1, ink)
        a.box(tx + tw - 3, ty + th // 2 + 3, 1, 1, ink)


ARTICLES = [
    ("2026/12/why-and-when-governments-should-lease-land", "sage", Pixel, lease),
    ("2026/12/platform-capabilities-demonstration", "beige", Pixel, platform),
    ("2026/12/renewable-energy-capacity-india", "sage", Clean, renewable),
    ("2026/11/let-there-be-light-hansalpur", "black", Clean, hansalpur),
    ("2026/11/who-owns-frontier-technologies", "blush", Pixel, frontier),
    ("2026/11/concentration-in-market-liquidity-of", "beige", Clean, liquidity),
    ("2026/11/financing-public-parks-indian-cities", "sage", Clean, parks),
    ("2026/11/saul-kriger-wilson-origins-of-land", "beige", Clean, land),
    ("2026/11/how-courts-choose-arbitrators", "blush", Pixel, arbitrators),
    ("2026/10/a-district-level-dataset-of-building", "black", Clean, districts),
    ("2026/10/better-public-procurement-for-it-in", "sage", Pixel, procurement),
    ("2026/10/spending-as-planned-efficiency-of-drug", "beige", Pixel, drugs),
    ("2026/10/supply-stress-and-shortfalls-how-india", "blush", Clean, shortfall),
    ("2026/10/solar-and-batteries-have-beaten-coal", "sage", Pixel, coal),
    ("2026/10/cross-border-frictions-in-india-and", "beige", Pixel, frictions),
    ("2026/10/deposit-surplus-credit-deficient-non", "sage", Clean, kerala),
    ("2026/10/fairy-tales-of-western-development-by", "blush", Pixel, fairytales),
    ("2026/09/renewable-energy-with-storage-can-match", "black", Pixel, storage),
    ("2026/09/regulating-regulators-assessing", "sage", Pixel, regulators),
    ("2026/09/envisioning-inr-as-floating-exchange", "blush", Clean, rupee),
    ("2026/09/the-curious-case-of-definition-and", "beige", Pixel, frontrunning),
    ("2026/08/reassessment-after-finance-act-2021", "blush", Pixel, reassessment),
    ("2026/08/foreign-equity-investment-in-india", "sage", Pixel, fpi),
    ("2026/08/what-happens-when-cci-decides-not-to", "beige", Pixel, cci),
    ("2026/08/using-land-for-economic-development", "blush", Pixel, viaduct),
    ("2026/08/what-do-we-observe-about-gst-at-firm", "sage", Pixel, gst),
    ("2026/07/supervising-what-you-cannot-inspect", "beige", Pixel, blackbox),
    ("2026/06/when-remedies-become-regulation", "blush", Pixel, vendors),
    ("2026/06/trust-in-era-of-ai-informed-customer", "sage", Clean, fineprint),
    ("2026/06/information-distortion-and-price", "beige", Clean, melody),
    ("2026/05/a-market-failure-framework-for", "sage", Pixel, psu),
    ("2026/05/words-and-deeds-in-indian-exchange-rate", "beige", Pixel, regimes),
    ("2026/05/market-reaction-to-insider-trading", "blush", Pixel, stamp),
    ("2026/04/what-happens-when-arbitration-deadlines", "sage", Clean, hourglass),
    ("2026/04/evaluating-indias-energy-ambitions", "beige", Pixel, unbuilt),
    ("2026/04/comments-on-securities-market-code-bill", "blush", Pixel, doors),
    ("2026/03/gains-from-messy-regulatory-footprints", "sage", Pixel, footprints),
    ("2026/02/lrs-tcs-and-overseas-travel-policy", "beige", Pixel, ticket),
    ("2026/02/the-mact-litigation-overload-how-indias", "blush", Pixel, crossroads),
    ("2026/02/beyond-syndication-unlocking-power-of", "sage", Clean, bridge),
    ("2026/02/are-all-regulators-equal-supreme-court", "beige", Pixel, stairs),
    ("2026/01/cholesterol-in-indian-gst", "blush", Pixel, credit),
    ("2025/12/high-voltage-treatment-for-comatose", "beige", Pixel, review),
    ("2025/12/an-analysis-of-electricity-outages-in", "sage", Pixel, outage),
    ("2025/11/establishing-baseline-for-kollam", "blush", Pixel, baseline),
    ("2025/11/from-statute-to-zero-cost-section-31a", "beige", Pixel, costs),
    ("2025/11/anchor-pension-policy-to-its-core", "sage", Pixel, pension),
    ("2025/11/electricity-cost-recovery-and-political", "blush", Pixel, meters),
    ("2025/10/how-indians-rank-their-rights-what-26", "beige", Pixel, rights),
    ("2025/10/a-frugal-diy-air-quality-monitor", "sage", Pixel, aqui),
    ("2025/10/beyond-pendency-counting-cases-correctly", "beige", Pixel, families),
    ("2025/10/return-to-sender-misuse-of-remand", "blush", Pixel, remand),
    ("2025/09/a-review-of-outage-reporting-by-indian", "sage", Pixel, lamps),
    ("2025/09/reinforcing-anchor-next-five-years-of", "beige", Pixel, target),
    ("2025/09/a-score-card-for-pre-legislative", "blush", Pixel, abacus),
    ("2025/09/a-narrow-path-for-india-and-china-de-8", "sage", Pixel, barrage),
    ("2025/09/powering-ai-with-reliable-grids-and", "beige", Pixel, racks),
    ("2025/08/book-review-of-resilience-decoded-by", "blush", Pixel, controls),
    ("2025/08/indian-economic-strategy-in-new", "sage", Pixel, table),
    ("2025/08/the-economies-of-russia-and-ukraine-in", "black", Pixel, frontlights),
    ("2025/08/registration-of-security-interest", "beige", Pixel, crate),
    ("announcements/2026/07/cross-border-flows-conference", "blush", Pixel, conference),
]


# Drawings kept one to a file, in scripts/thumbnail-drawings/SLUG.py (since the thumbnails were
# redone on 2026-12-30). Each file says where its article is (FOLDER, as in ARTICLES), its PAPER, and
# has draw(shape), which returns the finished picture for "square" or "wide". A file here takes
# the place of the article's line in ARTICLES.
DRAWINGS = ROOT / "scripts" / "thumbnail-drawings"


def drawing_files():
    import importlib.util
    found = {}
    for f in sorted(DRAWINGS.glob("*.py")):
        spec = importlib.util.spec_from_file_location("drawing_" + f.stem.replace("-", "_"), f)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        found[mod.FOLDER] = mod
    return found


def make(job):
    folder, out = job
    files = drawing_files()
    if folder not in files:
        paper, way, fn = next(a[1:] for a in ARTICLES if a[0] == folder)
    sizes = []
    for shape in WRITTEN:
        name, size = SHAPES[shape]
        if folder in files:
            way, im = Found, files[folder].draw(shape)
        else:
            a = way(shape, paper)
            if way is Found:
                a.work = thumblib.CACHE / folder.rsplit("/", 1)[-1]
            fn(a)
            im = a.image()
        assert im.size == size
        if out:
            pathlib.Path(out).mkdir(parents=True, exist_ok=True)
            dst = pathlib.Path(out) / f"{folder.rsplit('/', 1)[-1]}{name[9:]}"
        else:
            dst = (ROOT if folder.startswith("announcements/") else POSTS) / folder / name
        if way is Found:
            thumblib.write(im, dst)       # smooth tones: cut to 256 colours if the file would be large
        else:
            im.save(dst, optimize=True)
        sizes.append(f"{dst.name} {dst.stat().st_size // 1024} KB")
    return f"{folder}  ->  {', '.join(sizes)}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="draw only the articles whose folder contains this text")
    ap.add_argument("--out", help="write previews to this directory instead of the article folders")
    args = ap.parse_args()
    names = list(dict.fromkeys([*drawing_files(), *(f for f, *_ in ARTICLES)]))
    todo = [(f, args.out) for f in names if not args.only or args.only in f]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for line in pool.map(make, todo):
            print(line, flush=True)


if __name__ == "__main__":
    main()

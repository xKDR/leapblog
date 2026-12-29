#!/usr/bin/env python3
"""Draw every article and announcement thumbnail in code, in the journal's house style.

One recognisable object per article, large and centred on a plain paper, with
Leap yellow marking the finding. Built or digital things are drawn in chunky
pixels; things that need a curve or a taper are drawn clean. The rules, and
the prompt that applies them to a new article, are in
prompts/thumbnails/. Each function's docstring says what its picture
shows. For a new article, scripts/new-thumbnail.sh starts Claude Code on it.

Each article gets three files, each composed for its own shape. The site
shows whichever is closest to the space there is (scripts/optimize-site.py):

  thumbnail.png          1600 x 900, wide
  thumbnail-square.png   1600 x 1600, square
  thumbnail-tall.png     1200 x 1600, tall

Run with the project's virtualenv:

  .venv/bin/python scripts/make-thumbnails.py                 # all
  .venv/bin/python scripts/make-thumbnails.py --only parks    # one
  .venv/bin/python scripts/make-thumbnails.py --out /tmp/x    # previews
"""
import argparse
import math
import pathlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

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
    """A low compound wall and, between its two pillars, the gate. The wall
    is the ownership, which stays where it is; the yellow gate is the right
    to come in and use the land, which is all a lease hands over."""
    a.shift = (1, 0)
    if a.wide:
        base, floor, o0, pw, pt, cap, wt, w0, bar, top, step, rails, rail = (5, 32, 55, 2), 32, 24, 4, 9, 2, 22, 7, 2, 14, 1, (17, 28), 1
    elif a.square:
        base, floor, o0, pw, pt, cap, wt, w0, bar, top, step, rails, rail = (4, 56, 57, 3), 56, 21, 5, 13, 3, 38, 6, 3, 24, 2, (29, 50), 2
    else:
        base, floor, o0, pw, pt, cap, wt, w0, bar, top, step, rails, rail = (3, 57, 43, 3), 57, 16, 4, 11, 3, 40, 4, 2, 22, 2, (28, 51), 2
    ow = 6 * bar + 5
    a.box(*base)
    for x in (w0, o0 + ow + pw):
        a.box(x, wt, o0 - pw - w0, floor - wt)
    for x in (o0 - pw, o0 + ow):
        a.box(x, pt, pw, floor - pt); a.box(x - 1, pt - cap, pw + 2, cap)
    for i in range(6):                                    # six bars, rising to the middle
        y = top - min(i, 5 - i) * step
        a.box(o0 + i * (bar + 1), y, bar, floor - y, "y")
    for y in rails:
        a.box(o0, y, ow, rail, "y")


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
    """A coal power station whose chimney is ten bands tall, the top one
    yellow: the tenth by which firm solar with batteries undercut new coal
    (Rs 5.25 a unit against Rs 5.38 to 6.30)."""
    if a.wide:
        base, ch, boiler, hall, towers, size = (6, 32, 52, 2), (8, 5, 2, 3), (15, 11, 8, 21), (23, 20, 7, 12), (31, 44), (12, 13, 19)
    elif a.square:
        base, ch, boiler, hall, towers, size = (4, 56, 56, 3), (4, 7, 4, 7), (14, 24, 10, 32), (24, 40, 8, 16), (33, 47), (13, 28, 28)
    else:
        base, ch, boiler, hall, towers, size = (3, 56, 42, 3), (3, 6, 4, 7), (11, 22, 8, 34), (19, 40, 4, 16), (24, 35), (10, 32, 24)
    a.box(*base)
    for i in range(10):
        a.box(ch[0], ch[3] + i * (ch[2] + 1), ch[1], ch[2], "y" if i == 0 else "m")
    a.box(*boiler); a.box(*hall)
    wide, top, deep = size                                # cooling towers, flaring to the ground in shorter and shorter steps
    for x in towers:
        for r in range(deep):
            inset = sum(r < deep * f for f in ((.5, .8) if a.wide or a.tall else (.4, .65, .85)))
            a.box(x + inset, top + r, wide - 2 * inset, 1)
        u = 2 if a.wide else 3                            # three puffs of steam
        for i, dx in enumerate((0, u, -1)):
            a.box(x + wide // 2 - u // 2 + dx, top - (i + 1) * (u + 1), u, u, "s")


def frictions(a):
    """A container ship carrying five boxes, one for each kind of flow the
    article scores: trade, capital, technology, data and finance. The three
    yellow ones are those where India's friction is rated high."""
    if a.wide:
        hull, fore, bridge, glass, funnel, sea = (6, 57, 23, 8, 5), (53, 21, 5, 2), (8, 10, 7, 13), (9, 12, 5, 1), (10, 6, 3, 4), (4, 31, 56, 2)
        size, spots = (10, 5), ((18, 18, "y"), (29, 18, "m"), (40, 18, "y"), (18, 12, "m"), (29, 12, "y"))
    elif a.square:
        hull, fore, bridge, glass, funnel, sea = (4, 59, 44, 12, 8), (54, 41, 6, 3), (6, 17, 9, 27), (7, 20, 7, 2), (8, 10, 4, 7), (3, 56, 58, 2)
        size, spots = (11, 9), ((18, 35, "y"), (30, 35, "m"), (42, 35, "y"), (18, 25, "m"), (30, 25, "y"))
    else:
        hull, fore, bridge, glass, funnel, sea = (3, 44, 45, 12, 8), (40, 42, 5, 3), (5, 19, 7, 26), (6, 22, 5, 2), (6, 13, 4, 6), (3, 57, 42, 2)
        size, spots = (12, 7), ((14, 38, "y"), (27, 38, "m"), (14, 30, "m"), (27, 30, "y"), (14, 22, "y"))
    x0, x1, top, rows, flat = hull
    for j in range(rows):                                 # the bow slopes, the stern is cut under
        left = x0 + max(0, j - flat)
        a.box(left, top + j, x1 - j - left + 1, 1)
    a.box(*fore); a.box(*bridge); a.box(*glass, "g"); a.box(*funnel)
    for x, y, k in spots:
        a.box(x, y, *size, k)
    a.box(*sea, "s")


def kerala(a):
    """Two stacks of coins. On the left, every ten rupees deposited in
    Kerala's banks: about seven by residents, three by non-residents, in the
    paler shade. On the right, in yellow, what the banks lend in the state:
    about seven (a credit-deposit ratio of 72.9%), which is as much as
    residents deposit (104.3% of it)."""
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
            if i:
                a.poly([(x - rx, top + ry), (x + rx, top + ry), (x + rx, top + h + gap), (x - rx, top + h + gap)], "g")
                a.poly([(x + rx * math.cos(t), top + h + gap + ry * math.sin(t)) for t in turn], "g")
            coin(x, top, k)
        a.line([(x + rx * math.cos(t), top + ry * math.sin(t)) for t in np.linspace(0, math.pi, 60)], gap * .7, "g")


def fairytales(a):
    """A tower among lower buildings, its top three floors yellow: floor
    space sold above the ordinary limit, the kind of land-based finance the
    review asks Indian cities to count as revenue in its own right. Nine
    floors and three are illustrative."""
    if a.wide:
        base, x, wide, top, pitch, wins, glass, low = (8, 32, 48, 2), 25, 14, 3, 3, (2, 6, 10), (2, 2), ((12, 17, 10, (2, 6)), (42, 22, 10, (2, 6)))
    elif a.square:
        base, x, wide, top, pitch, wins, glass, low = (5, 57, 54, 3), 22, 20, 10, 5, (2, 8, 14), (4, 3), ((8, 33, 12, (2, 7)), (44, 41, 12, (2, 7)))
    else:
        base, x, wide, top, pitch, wins, glass, low = (3, 57, 42, 3), 14, 20, 10, 5, (2, 8, 14), (4, 3), ((3, 34, 9, (3,)), (36, 43, 9, (3,)))
    floor = base[1]
    a.box(*base)
    for bx, by, bw, offs in low:
        a.box(bx, by, bw, floor - by, "s")
        for wy in range(by + 2, floor - glass[1] - 1, glass[1] + 2):
            for dx in offs:
                a.box(bx + dx, wy, min(3, glass[0]), glass[1], "g")
    a.box(x, top, wide, floor - top)
    a.box(x, top, wide, 1 + 3 * pitch, "y")
    for i in range(9):
        for dx in wins:
            a.box(x + dx, top + 1 + i * pitch + (i > 2), *glass, "m" if i < 3 else "g")


def storage(a):
    """Night. A solar panel, and beside it a battery still full of the day's
    sun: the thermal-mimic auction asked solar with storage to supply power
    through the evening and night as a coal plant would, and it was bid at
    less than new coal. The four bars are illustrative."""
    if a.wide:
        panel, body, cap, bar, ground, moon = (7, 10, 6, 4, 8), (38, 12, 18, 20), (43, 10, 8, 2), 3, (4, 32, 56, 1), (35, 5, 3)
        stars = ((5, 4), (22, 3), (47, 4), (59, 7), (60, 20))
    elif a.square:
        panel, body, cap, bar, ground, moon = (5, 30, 6, 6, 7), (38, 22, 20, 35), (44, 19, 8, 3), 7, (3, 57, 58, 2), (30, 11, 5)
        stars = ((7, 9), (15, 19), (47, 7), (57, 13), (22, 4))
    else:
        panel, body, cap, bar, ground, moon = (4, 32, 4, 5, 8), (29, 18, 16, 39), (33, 15, 8, 3), 8, (3, 57, 42, 2), (13, 12, 5)
        stars = ((5, 4), (36, 6), (43, 11), (22, 21), (30, 3))
    a.box(*ground, "s")
    for sx, sy in stars:
        a.box(sx, sy, 1, 1, "s")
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
        a.box(x, py + 3 * deep + 2, 2, legs)
    bx, by, bw, bh = body
    a.box(*body); a.box(bx + 1, by + 1, bw - 2, bh - 2, "g"); a.box(*cap)
    for i in range(4):
        a.box(bx + 2, by + 2 + i * (bar + 1), bw - 4, bar, "y")


def regulators(a):
    """A checklist for making a regulation. Two steps are ticked: every one
    of the six financial regulators now has a written procedure, and four of
    the six papers said what problem they meant to solve. The two yellow
    boxes are the steps none of the six took: weighing alternatives, and
    counting costs against benefits."""
    if a.wide:
        board, paper, clip, x, box, pitch, y0, bars, tick = (19, 4, 26, 30), (21, 7, 22, 25), (27, 2, 10, 5), 23, 5, 6, 8, (10, 7, 11, 8), ((1, 2), (2, 3), (3, 2), (3, 1))
    elif a.square:
        board, paper, clip, x, box, pitch, y0, bars, tick = (10, 8, 44, 52), (13, 13, 38, 44), (24, 4, 16, 8), 17, 7, 10, 17, (19, 14, 20, 16), ((1, 3), (2, 4), (3, 5), (4, 3), (5, 1), (4, 4), (5, 2))
    else:
        board, paper, clip, x, box, pitch, y0, bars, tick = (5, 7, 38, 54), (8, 12, 32, 46), (17, 3, 14, 8), 11, 7, 11, 16, (16, 12, 17, 13), ((1, 3), (2, 4), (3, 5), (4, 3), (5, 1), (4, 4), (5, 2))
    a.box(*board); a.box(*paper, "g"); a.box(*clip)
    a.box(clip[0] + clip[2] // 2 - 1, clip[1] + 1, 2, 1 if a.wide else 2, "g")
    for i, w in enumerate(bars):
        y = y0 + i * pitch
        a.box(x, y, box, box, "m" if i < 2 else "y")
        if i < 2:
            for p, q in tick:
                a.box(x + p, y + q, 1, 1, "g")
        a.box(x + box + 2, y + (box - 3) // 2, w, 3)


def rupee(a):
    """Two banknotes. The dark one lies almost flat, as the rupee did when it
    was pegged to the dollar (volatility of 1.43%). The yellow one ripples
    about five times as much, as it did when the RBI stayed out of the market
    from June 2009 to October 2011 (7.4%). The two ripples are in that
    proportion."""
    if a.wide:
        W, H, ys, amp = 900, 270, (245, 620), 62
    elif a.square:
        W, H, ys, amp = 1260, 430, (430, 1110), 100
    else:
        W, H, ys, amp = 1010, 460, (430, 1130), 104
    x0 = a.cx - W / 2
    for cy, swing, body, ink in ((ys[0], amp * 1.43 / 7.4, "m", "g"), (ys[1], amp, "y", "m")):
        wave = lambda x: swing * math.sin(TAU * 1.5 * (x - x0) / W)
        xs = np.linspace(x0, x0 + W, 140)
        a.poly([(x, cy - H / 2 + wave(x)) for x in xs] + [(x, cy + H / 2 + wave(x)) for x in xs[::-1]], body)
        m = H * .15
        xi = np.linspace(x0 + m, x0 + W - m, 60)
        frame = [(x, cy - H / 2 + m + wave(x)) for x in xi] + [(x, cy + H / 2 - m + wave(x)) for x in xi[::-1]]
        a.line(frame + frame[:1], H * .045, ink)
        a.dot(a.cx, cy + wave(a.cx), H * .2, ink)
        for s in (-1, 1):
            x = a.cx + s * W * .3
            a.dot(x, cy + wave(x), H * .07, ink)


def frontrunning(a):
    """A trading screen with its queue of orders. The long dark bar is a
    large order; the yellow one has got in ahead of it, and its end breaks
    up into loose pixels, because the law never says where front running
    begins and ends."""
    if a.wide:
        screen, edge, x, pitch, deep, rows, stand, foot = (11, 3, 42, 25), 1, 15, 5, 3, (9, 33, 22, 15), (30, 28, 4, 3), (23, 31, 18, 2)
    elif a.square:
        screen, edge, x, pitch, deep, rows, stand, foot = (5, 9, 54, 41), 2, 11, 9, 6, (10, 40, 28, 18), (29, 50, 6, 4), (20, 54, 24, 3)
    else:
        screen, edge, x, pitch, deep, rows, stand, foot = (4, 7, 40, 43), 2, 9, 9, 6, (8, 30, 21, 14), (21, 50, 6, 5), (13, 55, 22, 3)
    sx, sy, sw, sh = screen
    a.box(*screen); a.box(sx + edge, sy + edge, sw - 2 * edge, sh - 2 * edge, "g")
    a.box(*stand); a.box(*foot)
    y0 = sy + (sh - 3 * pitch - deep + 1) // 2
    for i, w in enumerate(rows):
        a.box(x, y0 + i * pitch, w, deep, "ymss"[i])
    u = deep // 3
    for i, j in ((1, 0), (1, 2), (3, 1), (5, 0), (5, 2), (8, 1)):     # the yellow order's far end, coming apart
        a.box(x + rows[0] + i * u, y0 + j * u, u, u, "y")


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
    ("announcements/2026/07/cross-border-flows-conference", "blush", Pixel, conference),
]


def make(job):
    folder, out = job
    paper, way, fn = next(a[1:] for a in ARTICLES if a[0] == folder)
    sizes = []
    for shape, (name, size) in SHAPES.items():
        a = way(shape, paper)
        fn(a)
        im = a.image()
        assert im.size == size
        if out:
            pathlib.Path(out).mkdir(parents=True, exist_ok=True)
            dst = pathlib.Path(out) / f"{folder.rsplit('/', 1)[-1]}{name[9:]}"
        else:
            dst = (ROOT if folder.startswith("announcements/") else POSTS) / folder / name
        im.save(dst, optimize=True)
        sizes.append(f"{dst.name} {dst.stat().st_size // 1024} KB")
    return f"{folder}  ->  {', '.join(sizes)}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="draw only the articles whose folder contains this text")
    ap.add_argument("--out", help="write previews to this directory instead of the article folders")
    args = ap.parse_args()
    todo = [(f, args.out) for f, *_ in ARTICLES if not args.only or args.only in f]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for line in pool.map(make, todo):
            print(line, flush=True)


if __name__ == "__main__":
    main()

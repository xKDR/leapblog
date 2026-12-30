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


def disc(a, x, y, d, k="m"):
    """A pixel circle d across, its top left corner at x, y."""
    for j in range(d):
        for i in range(d):
            if (i + .5 - d / 2) ** 2 + (j + .5 - d / 2) ** 2 <= (d / 2) ** 2:
                a.box(x + i, y + j, 1, 1, k)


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


def envelope(a, x, y, w, h, k="m", fill="g"):
    """An envelope w by h, w odd, its flap a V from the two top corners."""
    a.box(x, y, w, h, k); a.box(x + 1, y + 1, w - 2, h - 2, fill)
    deep = (h - 1) // 2
    for i in range(1, w // 2 + 1):
        j = (2 * i * deep + w // 2) // (w - 1)
        a.box(x + i, y + j, 1, 1, k); a.box(x + w - 1 - i, y + j, 1, 1, k)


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


# Most articles were redrawn on 2026-12-30 and live in scripts/thumbnail-drawings/, one file each.
# The ones listed here kept the drawing they had.
ARTICLES = [
    ("2026/11/concentration-in-market-liquidity-of", "beige", Clean, liquidity),
    ("2026/10/a-district-level-dataset-of-building", "black", Clean, districts),
    ("2026/10/spending-as-planned-efficiency-of-drug", "beige", Pixel, drugs),
    ("2026/10/supply-stress-and-shortfalls-how-india", "blush", Clean, shortfall),
    ("2026/06/information-distortion-and-price", "beige", Clean, melody),
    ("2026/02/beyond-syndication-unlocking-power-of", "sage", Clean, bridge),
    ("2025/11/electricity-cost-recovery-and-political", "blush", Pixel, meters),
    ("2025/10/a-frugal-diy-air-quality-monitor", "sage", Pixel, aqui),
    ("2025/09/a-review-of-outage-reporting-by-indian", "sage", Pixel, lamps),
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

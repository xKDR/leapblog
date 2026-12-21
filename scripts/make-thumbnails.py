#!/usr/bin/env python3
"""Draw every article thumbnail in code.

The three styles and their rules are in prompts/thumbnail_prompts/README.md:

  A  Generative data art   treemaps, dot fields, packed marks, timelines
  B  Codex notebook        sepia ink on stained parchment, red chalk, script
  C  Field collage         a cut-out photograph on flat colour blocks
                           (photoreal: needs a real photograph or an image
                           generator, so no article is drawn in it here)

Each article gets a fixed seed, so a re-run writes the same two files into
its folder:

  thumbnail-square.png   1600 x 1600, the 1:1 master (shown on the article)
  thumbnail.png          1600 x 900, the centre 16:9 crop of that master
                         (rows 350-1250), shown on cards and listings

Everything is drawn at 2x (3200 x 3200) and reduced with LANCZOS. The
subject and the highlight sit inside the centre 16:9 band; the top and
bottom 22% only carry background, texture and script.

Run with the project's virtualenv:

  .venv/bin/python scripts/make-thumbnails.py                 # all
  .venv/bin/python scripts/make-thumbnails.py --only parks    # one
  .venv/bin/python scripts/make-thumbnails.py --out /tmp/x    # previews
"""
import argparse
import math
import pathlib

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"

N = 1600                 # final size of the 1:1 master
SS = 2                   # supersampling
W = N * SS
CROP = (0, 350, 1600, 1250)   # the 16:9 card crop of the master

PEACH = (255, 95, 87)
MUD = (135, 39, 14)
JADE = (19, 165, 85)
FOREST = (0, 63, 36)
SKY = (0, 183, 226)
SAPPHIRE = (0, 38, 104)
YELLOW = (255, 206, 0)
CREAM = (255, 249, 224)
INK = (22, 22, 21)
GREY = (142, 142, 136)

SEPIA = (74, 46, 23)         # #4A2E17
PARCHMENT = (234, 220, 184)  # #EADCB8
CHALK = (168, 67, 42)        # #A8432A

TAU = 2 * math.pi


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def vnoise(rng, size, cell, octaves=1, gain=0.5):
    """Smooth value noise in 0..1, `size` px square, features about `cell` px."""
    out = np.zeros((size, size), np.float32)
    amp, tot = 1.0, 0.0
    for _ in range(octaves):
        n = max(2, int(math.ceil(size / cell)) + 3)
        a = rng.random((n, n)).astype(np.float32)
        big = Image.fromarray(a).resize((n * 16, n * 16), Image.BICUBIC)
        big = big.resize((int(n * cell), int(n * cell)), Image.BICUBIC)
        arr = np.asarray(big)
        o = int(cell)
        out += amp * arr[o:o + size, o:o + size]
        tot += amp
        amp *= gain
        cell = max(2.0, cell / 2.0)
    out /= tot
    lo, hi = float(out.min()), float(out.max())
    return (out - lo) / (hi - lo + 1e-9)


def fblur(a, sigma):
    """Gaussian blur of a float array (Pillow cannot filter mode F)."""
    r = max(1, int(math.ceil(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2).astype(np.float32)
    k /= k.sum()
    for ax in (0, 1):
        acc = np.zeros_like(a)
        for i, wk in enumerate(k):
            acc += wk * np.roll(a, i - r, axis=ax)
        a = acc
    return a


def arc_pts(cx, cy, r, a0, a1, ry=None, rot=0.0, step=3.0):
    """Points on a circle/ellipse arc; angles in degrees, y pointing down."""
    ry = r if ry is None else ry
    n = max(6, int(abs(a1 - a0) / 360.0 * TAU * max(r, ry) / step))
    t = np.radians(np.linspace(a0, a1, n))
    x, y = r * np.cos(t), ry * np.sin(t)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return np.column_stack([cx + x * c - y * s, cy + x * s + y * c])


def rect_poly(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def clip_poly(poly, a, b, c, keep_greater=False):
    """The part of a polygon where a*x + b*y <= c (or >= c)."""
    sgn = -1.0 if keep_greater else 1.0
    pts = [tuple(map(float, q)) for q in poly]
    out = []
    for i, cur in enumerate(pts):
        prv = pts[i - 1]
        dc = sgn * (a * cur[0] + b * cur[1] - c)
        dp = sgn * (a * prv[0] + b * prv[1] - c)
        if (dc <= 0) != (dp <= 0):
            t = dp / (dp - dc)
            out.append((prv[0] + t * (cur[0] - prv[0]), prv[1] + t * (cur[1] - prv[1])))
        if dc <= 0:
            out.append(cur)
    return out


def crescent(cx, cy, r, d, ang=45.0):
    """The shaded side of a ball: a disc minus the same disc moved `d`
    towards the light. `ang` is where the shadow sits (degrees, y down)."""
    h = math.degrees(math.acos(min(1.0, d / (2.0 * r))))
    t = math.radians(ang)
    ox, oy = cx - d * math.cos(t), cy - d * math.sin(t)
    return np.vstack([arc_pts(cx, cy, r, ang - 180 + h, ang + 180 - h),
                      arc_pts(ox, oy, r, ang + h, ang - h)])


def smooth(pts, k=8):
    """Catmull-Rom curve through pts."""
    p = np.asarray(pts, float)
    if len(p) < 3:
        return p
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    t = np.linspace(0, 1, k, endpoint=False)[:, None]
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[i + 2]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t
                          + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(p[-1][None, :])
    return np.vstack(out)


def _resample(p, step):
    p = np.asarray(p, float)
    seg = np.hypot(np.diff(p[:, 0]), np.diff(p[:, 1]))
    L = np.concatenate([[0.0], np.cumsum(seg)])
    if L[-1] < 1e-6:
        return p[:1], np.zeros(1)
    n = max(2, int(L[-1] / step) + 1)
    t = np.linspace(0, L[-1], n)
    return np.column_stack([np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1])]), t


def _stamp(draw, pts, w, rng, jit=0.0, taper=0.3, closed=False, fill=255, wvar=0.16):
    """A hand-drawn stroke: the path wanders a little and the nib pressure
    varies. Drawn as overlapping discs so the width can change along it.
    All values are in 2x pixels."""
    q, t = _resample(pts, 2.0)
    n = len(q)
    if n < 2:
        return
    L = t[-1]
    d = np.gradient(q, axis=0)
    nn = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    nx, ny = -d[:, 1] / nn, d[:, 0] / nn
    off = np.zeros(n)
    if jit > 0:
        for wl, a in ((640.0, 1.0), (230.0, 0.5), (84.0, 0.22)):
            if closed:
                k = max(1, round(L / wl))
                off += a * np.sin(TAU * k * t / L + rng.uniform(0, TAU))
            else:
                off += a * np.sin(TAU * t / (wl * rng.uniform(0.8, 1.25)) + rng.uniform(0, TAU))
        off *= jit
        if not closed:
            off *= np.minimum(1.0, np.minimum(t, L - t) / 50.0)
    x = q[:, 0] + nx * off
    y = q[:, 1] + ny * off
    wv = (1 + wvar * np.sin(TAU * t / (300 * rng.uniform(0.7, 1.4)) + rng.uniform(0, TAU))
          + 0.5 * wvar * np.sin(TAU * t / 97.0 + rng.uniform(0, TAU)))
    if taper and not closed:
        wv *= (1 - taper) + taper * np.minimum(1.0, np.minimum(t, L - t) / 24.0)
    r = np.maximum(0.6, 0.5 * w * wv)
    for xi, yi, ri in zip(x, y, r):
        draw.ellipse((xi - ri, yi - ri, xi + ri, yi + ri), fill=fill)


def finish(img, grain=0.0, seed=0):
    """2x canvas -> 1600 master, with optional film grain added at 1:1."""
    out = img.convert("RGB").resize((N, N), Image.LANCZOS)
    if grain > 0:
        rng = np.random.default_rng(seed + 9001)
        a = np.asarray(out, np.float32)
        g = rng.normal(0.0, grain, (N, N)).astype(np.float32)
        g = fblur(g, 0.55)
        a = np.clip(a + g[..., None] * 1.9, 0, 255)
        out = Image.fromarray(a.astype(np.uint8))
    return out


# --------------------------------------------------------------------------
# Style B: Codex notebook
# --------------------------------------------------------------------------
def parchment(rng):
    """Stained, mottled parchment as a float RGB array (2x size)."""
    h = W // 2                       # the soft layers are built at half size
    big = vnoise(rng, h, 520, octaves=4, gain=0.55)
    mid = vnoise(rng, h, 110, octaves=3, gain=0.5)
    lum = 1.0 + 0.085 * (big - 0.5) * 2 + 0.035 * (mid - 0.5) * 2

    yy, xx = np.mgrid[0:h, 0:h].astype(np.float32)
    edge = np.minimum(np.minimum(xx, h - 1 - xx), np.minimum(yy, h - 1 - yy)) / h
    edge = edge + 0.06 * (big - 0.5) + 0.03 * (mid - 0.5)
    lum -= 0.20 * np.clip(1.0 - edge / 0.15, 0, 1) ** 2
    lum -= 0.10 * np.clip(1.0 - edge / 0.035, 0, 1) ** 1.5

    # water stains: a soft patch with a darker tide line round it
    for _ in range(7):
        cx, cy = rng.uniform(0, h, 2)
        if 0.30 * h < cy < 0.70 * h and 0.2 * h < cx < 0.8 * h:
            cy = rng.choice([rng.uniform(0, 0.24 * h), rng.uniform(0.76 * h, h)])
        r = rng.uniform(0.06, 0.17) * h
        f = 1.0 - np.hypot(xx - cx, yy - cy) / r + 0.55 * (mid - 0.5) + 0.35 * (big - 0.5)
        inside = 1.0 / (1.0 + np.exp(-f * 14.0))
        ring = np.exp(-(f / 0.07) ** 2)
        k = rng.uniform(0.5, 1.0)
        lum -= k * (0.028 * inside + 0.05 * ring)

    # foxing: small brown spots
    spots = Image.new("L", (h, h), 0)
    d = ImageDraw.Draw(spots)
    for _ in range(170):
        x, y = rng.uniform(0, h, 2)
        r = rng.uniform(0.8, 4.5) * (2.2 if rng.random() < 0.08 else 1.0)
        d.ellipse((x - r, y - r, x + r, y + r), fill=int(rng.uniform(60, 200)))
    spots = np.asarray(spots.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255.0
    lum -= 0.075 * spots

    lum = np.asarray(Image.fromarray(lum.astype(np.float32)).resize((W, W), Image.BICUBIC))

    # fibre and grain at full size
    fine = rng.normal(0, 1, (W, W)).astype(np.float32)
    fine = fblur(fine, 1.1)
    fib = rng.normal(0, 1, (W // 8, W)).astype(np.float32)
    fib = fblur(np.asarray(Image.fromarray(fib).resize((W, W), Image.BICUBIC)), 1.0)
    lum = lum + 0.030 * fine + 0.010 * fib

    lum = np.clip(lum, 0.3, 1.12)
    base = np.array(PARCHMENT, np.float32)
    # darker patches turn browner, not greyer
    rgb = np.stack([base[0] * lum ** 0.92, base[1] * lum ** 1.12, base[2] * lum ** 1.5], axis=-1)
    return np.clip(rgb, 0, 255)


class Codex:
    """A notebook page. Coordinates are given in 1600-px space.

    Ink goes on three tone layers (faint construction lines, mid hatching
    and script, dark outlines) and red chalk on a fourth; render() lays
    them on the parchment."""

    LAYERS = ("faint", "mid", "dark", "chalk")
    PEN = 1.22          # nib width multiplier for every stroke
    SHAKE = 1.4         # how far the hand wanders, for every stroke

    def __init__(self, seed):
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.img = {k: Image.new("L", (W, W), 0) for k in self.LAYERS}
        self.drw = {k: ImageDraw.Draw(v) for k, v in self.img.items()}

    # ---- strokes ---------------------------------------------------------
    def path(self, pts, layer="dark", w=2.2, jit=1.0, closed=False, taper=0.3):
        p = np.asarray(pts, float) * SS
        if closed and (abs(p[0] - p[-1]).sum() > 1e-6):
            p = np.vstack([p, p[:1]])
        _stamp(self.drw[layer], p, w * SS * self.PEN, self.rng, jit * SS * self.SHAKE, taper, closed)

    def line(self, a, b, layer="dark", w=2.2, jit=1.0, over=0.0):
        a, b = np.asarray(a, float), np.asarray(b, float)
        if over:
            v = b - a
            v = v / (np.hypot(*v) + 1e-9)
            a = a - v * over * self.rng.uniform(0.3, 1.0)
            b = b + v * over * self.rng.uniform(0.3, 1.0)
        self.path([a, b], layer, w, jit)

    def poly(self, pts, layer="dark", w=2.2, jit=0.9, over=2.5):
        """Closed outline drawn edge by edge, so the corners cross slightly."""
        pts = [tuple(p) for p in pts]
        for i in range(len(pts)):
            self.line(pts[i], pts[(i + 1) % len(pts)], layer, w, jit, over)

    def circle(self, cx, cy, r, layer="dark", w=2.2, jit=0.5, a0=None, a1=None):
        if a0 is None:
            a0 = self.rng.uniform(0, 360)
            a1 = a0 + 360 + self.rng.uniform(3, 10)      # the compass overlaps its start
        self.path(arc_pts(cx, cy, r, a0, a1), layer, w, jit, taper=0.25)

    def ellipse(self, cx, cy, rx, ry, rot=0.0, a0=0.0, a1=365.0, layer="dark", w=2.2, jit=0.5):
        self.path(arc_pts(cx, cy, rx, a0, a1, ry=ry, rot=rot), layer, w, jit, taper=0.25)

    def dot(self, cx, cy, r, layer="dark"):
        x, y, r = cx * SS, cy * SS, r * SS
        self.drw[layer].ellipse((x - r, y - r, x + r, y + r), fill=255)

    def prick(self, cx, cy, layer="dark", s=7):
        """A compass point: a dot with a small cross through it."""
        self.dot(cx, cy, 2.4, layer)
        self.line((cx - s, cy), (cx + s, cy), "mid", 1.1, 0.2)
        self.line((cx, cy - s), (cx, cy + s), "mid", 1.1, 0.2)

    def dash(self, a, b, layer="faint", w=1.3, on=14, off=9, jit=0.4):
        a, b = np.asarray(a, float), np.asarray(b, float)
        L = float(np.hypot(*(b - a)))
        v = (b - a) / (L + 1e-9)
        s = 0.0
        while s < L:
            e = min(L, s + on * self.rng.uniform(0.8, 1.2))
            self.path([a + v * s, a + v * e], layer, w, jit)
            s = e + off * self.rng.uniform(0.8, 1.2)

    def dash_path(self, pts, layer="faint", w=1.3, on=14, off=9):
        q, t = _resample(np.asarray(pts, float), 2.0)
        s, L = 0.0, t[-1]
        while s < L:
            e = min(L, s + on * self.rng.uniform(0.8, 1.2))
            m = (t >= s) & (t <= e)
            if m.sum() >= 2:
                self.path(q[m], layer, w, 0.0)
            s = e + off * self.rng.uniform(0.8, 1.2)

    # ---- tone ------------------------------------------------------------
    def hatch(self, poly, angle=45.0, gap=6.0, layer="mid", w=1.15, jit=0.6, skip=0.0):
        """Parallel pen strokes clipped to a polygon."""
        rng = self.rng
        p = np.asarray(poly, float) * SS
        x0, y0 = np.floor(p.min(axis=0)).astype(int) - 4
        x1, y1 = np.ceil(p.max(axis=0)).astype(int) + 4
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(W, y1)
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        size = (int(x1 - x0), int(y1 - y0))
        tmp = Image.new("L", size, 0)
        d = ImageDraw.Draw(tmp)
        a = math.radians(angle)
        dv = np.array([math.cos(a), math.sin(a)])
        nv = np.array([-dv[1], dv[0]])
        c = np.array([size[0] / 2.0, size[1] / 2.0])
        R = 0.5 * math.hypot(*size) + 8
        s = -R + rng.uniform(0, gap * SS)
        while s < R:
            if rng.random() >= skip:
                tilt = rng.normal(0, 0.012)
                dd = dv + nv * tilt
                _stamp(d, [c + nv * s - dd * R, c + nv * s + dd * R], w * SS * self.PEN, rng, jit * SS, taper=0.0)
            s += gap * SS * rng.uniform(0.78, 1.22)
        mask = Image.new("L", size, 0)
        ImageDraw.Draw(mask).polygon([tuple(q) for q in (p - (x0, y0))], fill=255)
        tmp = ImageChops.multiply(tmp, mask)
        box = (int(x0), int(y0), int(x1), int(y1))
        self.img[layer].paste(ImageChops.lighter(self.img[layer].crop(box), tmp), box[:2])

    def erase(self, poly, layers=LAYERS):
        p = [tuple(q) for q in (np.asarray(poly, float) * SS)]
        for k in layers:
            self.drw[k].polygon(p, fill=0)

    # ---- script ----------------------------------------------------------
    def _word(self, x, base, xh, letters, slant):
        rng = self.rng
        pts = [(x, base - xh * rng.uniform(0.0, 0.3))]
        cx = x
        for _ in range(letters):
            adv = xh * rng.uniform(0.75, 1.35)
            u = rng.random()
            if u < 0.40:        # hump
                shape = [(0.30, 1.0), (0.62, 0.08)]
            elif u < 0.62:      # loop back
                shape = [(0.55, 0.95), (0.18, 0.62), (0.70, 0.0)]
            elif u < 0.78:      # tall loop
                shape = [(0.55, 2.25), (0.22, 2.0), (0.45, 0.05)]
            elif u < 0.90:      # tail below the line
                shape = [(0.35, 0.75), (0.45, -0.2), (0.25, -1.25), (0.02, -0.9), (0.7, 0.1)]
            else:               # low flat join
                shape = [(0.5, 0.35), (0.95, 0.05)]
            for sx, sy in shape:
                px = cx + adv * (sx + rng.uniform(-0.10, 0.10))
                py = xh * (sy + rng.uniform(-0.14, 0.14))
                pts.append((px + slant * py, base - py))
            cx += adv
        return smooth(pts, 7), cx

    def script(self, x, y, width, lines, lh=21.0, xh=5.6, layer="mid", w=1.0,
               slant=0.32, ragged=0.16, indent=0.0):
        """A block of small illegible cursive: loops and humps, no letters."""
        rng = self.rng
        for i in range(lines):
            base = y + i * lh + rng.uniform(-0.8, 0.8)
            end = x + width * (1.0 - ragged * rng.random())
            if i == lines - 1:
                end = x + width * rng.uniform(0.35, 0.75)
            cx = x + (indent if i == 0 else 0.0) + rng.uniform(0, 4)
            drift = rng.uniform(-0.010, 0.010)
            while True:
                n = int(rng.integers(2, 8))
                if cx + n * xh * 1.05 > end:
                    break
                pts, cx2 = self._word(cx, base + (cx - x) * drift, xh, n, slant)
                self.path(pts, layer, w * rng.uniform(0.85, 1.15), 0.0, taper=0.2)
                cx = cx2 + xh * rng.uniform(1.0, 1.9)

    # ---- compose ---------------------------------------------------------
    def render(self):
        rng = np.random.default_rng(self.seed + 77)
        page = parchment(rng)

        def lay(name, blur):
            return np.asarray(self.img[name].filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255.0

        f, m, d = lay("faint", 0.7), lay("mid", 0.6), lay("dark", 0.65)
        dens = 1.0 - (1.0 - 0.46 * f) * (1.0 - 0.78 * m) * (1.0 - 0.96 * d)
        uneven = vnoise(rng, W, 46, octaves=2)
        speck = fblur(rng.random((W, W)).astype(np.float32), 1.0)
        dens = dens * (0.80 + 0.20 * uneven) * (0.90 + 0.20 * (speck - 0.5) * 4).clip(0.7, 1.05)
        dens = np.clip(dens, 0, 1)[..., None]
        ink = np.array(SEPIA, np.float32)
        out = page * (1 - dens) + ink * dens

        c = lay("chalk", 1.3)
        tooth = fblur(np.asarray(Image.fromarray(rng.random((W // 2, W // 2)).astype(np.float32))
                                 .resize((W, W), Image.BICUBIC)), 0.8)
        tooth = np.clip((tooth - 0.30) * 2.6, 0.0, 1.0)
        c = np.clip(c * (0.42 + 0.58 * tooth) * 0.92, 0, 1)[..., None]
        out = out * (1 - c) + np.array(CHALK, np.float32) * c

        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    # ---- compound figures ------------------------------------------------
    def gear(self, cx, cy, n, m=8.2, phase=0.0, w=2.2, spokes=5, layer="dark", shade=True):
        """Spur gear with `n` teeth of module `m`; returns its pitch radius."""
        R = m * n
        ra, rd = R + 0.85 * m, R - 1.05 * m
        p = TAU / n
        pts = []
        for k in range(n):
            a = phase + k * p
            for da, rr in ((-0.5, rd), (-0.28, rd), (-0.15, ra), (0.15, ra), (0.28, rd)):
                pts.append((cx + rr * math.cos(a + da * p), cy + rr * math.sin(a + da * p)))
        self.path(pts, layer, w, 0.5, closed=True)
        rim = rd - 1.5 * m
        self.circle(cx, cy, rim, layer, w * 0.8, 0.5)
        hub = max(11.0, 0.24 * R)
        self.circle(cx, cy, hub, layer, w * 0.9, 0.4)
        self.circle(cx, cy, hub * 0.42, layer, w * 0.8, 0.3)
        if spokes:
            for k in range(spokes):
                a = phase + 0.3 + k * TAU / spokes
                ca, sa = math.cos(a), math.sin(a)
                for side in (-1, 1):
                    o0, o1 = side * hub * 0.34, side * hub * 0.22
                    p0 = (cx + ca * hub * 0.96 - sa * o0, cy + sa * hub * 0.96 + ca * o0)
                    p1 = (cx + ca * rim * 0.985 - sa * o1, cy + sa * rim * 0.985 + ca * o1)
                    self.line(p0, p1, layer, w * 0.8, 0.5)
        if shade:
            # shadow on the lower right of the rim and hub
            band = np.vstack([arc_pts(cx, cy, rd, 5, 115), arc_pts(cx, cy, rim, 115, 5)])
            self.hatch(band, 52, 4.2, "mid", 1.0, 0.4)
            hb = np.vstack([arc_pts(cx, cy, hub, 0, 130), arc_pts(cx, cy, hub * 0.42, 130, 0)])
            self.hatch(hb, 52, 3.6, "mid", 1.0, 0.3)
        return R

    @staticmethod
    def mesh_phase(phase_a, n_a, phi, n_b):
        """Phase for gear b so that it meshes with gear a along direction phi."""
        p_a = TAU / n_a
        d = ((phi - phase_a + p_a / 2) % p_a) - p_a / 2
        return phi + math.pi + d * n_a / n_b + math.pi / n_b


def codex_it_procurement(seed):
    """Gear train, hoist and a sealed contract scroll."""
    k = Codex(seed)
    m = 8.2
    n1, n2, n3 = 28, 15, 8
    R1, R2, R3 = m * n1, m * n2, m * n3
    c1 = np.array([430.0, 805.0])
    phi12 = math.radians(-27)
    c2 = c1 + (R1 + R2) * np.array([math.cos(phi12), math.sin(phi12)])
    phi23 = math.radians(38)
    c3 = c2 + (R2 + R3) * np.array([math.cos(phi23), math.sin(phi23)])

    # construction: axes, pitch circles, line of centres
    for c, R in ((c1, R1), (c2, R2), (c3, R3)):
        k.line((c[0] - R - 90, c[1]), (c[0] + R + 90, c[1]), "faint", 1.2, 0.5)
        k.line((c[0], c[1] - R - 90), (c[0], c[1] + R + 90), "faint", 1.2, 0.5)
        k.circle(c[0], c[1], R, "faint", 1.2, 0.3)
    v = (c2 - c1) / np.hypot(*(c2 - c1))
    k.line(c1 - v * 330, c2 + v * 420, "faint", 1.2, 0.5)
    v = (c3 - c2) / np.hypot(*(c3 - c2))
    k.line(c2 - v * 240, c3 + v * 330, "faint", 1.2, 0.5)
    k.circle(c1[0], c1[1], R1 + 62, "faint", 1.2, 0.3, a0=150, a1=292)
    k.circle(c2[0], c2[1], R2 + 44, "faint", 1.2, 0.3, a0=-170, a1=-20)
    k.line((70, 1122), (1560, 1122), "faint", 1.2, 0.5)
    k.line((1330, 330), (1330, 1290), "faint", 1.2, 0.5)

    # frame board and ground
    k.poly(rect_poly(150, 462, 1002, 1122), "mid", 1.8, 1.0, over=8)
    k.poly(rect_poly(962, 392, 1002, 462), "mid", 1.8, 0.6, over=3)
    k.line((962, 462), (962, 1122), "mid", 1.6, 0.8)
    k.line((190, 462), (190, 1122), "mid", 1.6, 0.8)
    k.hatch(rect_poly(150, 462, 190, 1122), 60, 6.5, "mid", 1.0, 0.4)
    k.hatch(rect_poly(962, 392, 1002, 1122), 60, 6.5, "mid", 1.0, 0.4)
    k.line((96, 1122), (1120, 1122), "dark", 2.4, 1.2)
    k.hatch(rect_poly(100, 1124, 1110, 1148), 118, 9, "mid", 1.1, 0.4)

    # gears
    ph1 = phi12
    ph2 = Codex.mesh_phase(ph1, n1, phi12, n2)
    ph3 = Codex.mesh_phase(ph2, n2, phi23, n3)
    k.gear(c1[0], c1[1], n1, m, ph1, 2.4, spokes=6)
    k.gear(c2[0], c2[1], n2, m, ph2, 2.3, spokes=4)
    k.gear(c3[0], c3[1], n3, m, ph3, 2.2, spokes=0)

    # crank on the big wheel
    a = math.radians(-128)
    e = c1 + 150 * np.array([math.cos(a), math.sin(a)])
    nrm = np.array([-math.sin(a), math.cos(a)])
    arm = [c1 + nrm * 9, e + nrm * 6, e - nrm * 6, c1 - nrm * 9]
    k.erase(arm)
    k.poly(arm, "dark", 2.0, 0.5, over=1.5)
    k.hatch(arm, 20, 4, "mid", 1.0, 0.3)
    k.erase(arc_pts(e[0], e[1], 15, 0, 360))
    k.circle(e[0], e[1], 15, "dark", 2.0, 0.3)
    k.circle(e[0], e[1], 6, "dark", 1.6, 0.2)
    k.circle(c1[0], c1[1], 150, "faint", 1.3, 0.3, a0=-185, a1=-80)

    # hoist: drum on the pinion shaft, fixed pulley on a beam, hanging weight
    beam = rect_poly(930, 392, 1168, 428)
    k.poly(beam, "dark", 2.2, 0.8, over=3)
    k.hatch(beam, 62, 5, "mid", 1.0, 0.4)
    pc = np.array([1050.0, 512.0])
    pr = 46.0
    k.line((1040, 428), (1044, pc[1]), "dark", 1.8, 0.4)
    k.line((1060, 428), (1056, pc[1]), "dark", 1.8, 0.4)
    k.circle(pc[0], pc[1], pr, "dark", 2.2, 0.4)
    k.circle(pc[0], pc[1], pr - 8, "dark", 1.5, 0.3)
    k.circle(pc[0], pc[1], 8, "dark", 1.6, 0.2)
    k.hatch(np.vstack([arc_pts(pc[0], pc[1], pr - 8, 10, 120), arc_pts(pc[0], pc[1], 8, 120, 10)]),
            52, 4, "mid", 1.0, 0.3)
    drum = 30.0
    k.circle(c3[0], c3[1], drum, "dark", 1.9, 0.3)
    k.circle(c3[0], c3[1], 9, "dark", 1.6, 0.2)
    k.line((c3[0] + drum * 0.86, c3[1] - drum * 0.5), (pc[0] - pr * 0.93, pc[1] + pr * 0.36), "dark", 1.8, 1.4)
    k.line((c3[0] + drum * 0.86 - 5, c3[1] - drum * 0.5 - 2), (pc[0] - pr * 0.93 - 5, pc[1] + pr * 0.36 - 2),
           "mid", 1.2, 1.4)
    wx = pc[0] + pr
    k.line((wx, pc[1]), (wx, 836), "dark", 1.8, 1.2)
    k.line((wx - 5, pc[1] + 6), (wx - 5, 832), "mid", 1.2, 1.2)
    k.circle(wx, 846, 10, "dark", 1.8, 0.2)
    wt = [(wx - 40, 858), (wx + 40, 858), (wx + 56, 972), (wx - 56, 972)]
    k.poly(wt, "dark", 2.3, 0.7, over=2)
    k.hatch(wt, 50, 5.5, "mid", 1.1, 0.4)
    k.hatch([(wx + 4, 858), (wx + 40, 858), (wx + 56, 972), (wx + 8, 972)], 128, 6, "mid", 1.0, 0.4)

    # the contract: a scroll with a wax seal on ribbons
    sx0, sx1, sy0, sy1 = 1214, 1446, 548, 1012
    left = smooth([(sx0, sy0), (sx0 - 5, sy0 + 150), (sx0 + 4, sy0 + 300), (sx0 - 3, sy1)], 12)
    right = smooth([(sx1, sy0), (sx1 + 5, sy0 + 140), (sx1 - 4, sy0 + 320), (sx1 + 3, sy1)], 12)
    k.path(left, "dark", 2.1, 0.6)
    k.path(right, "dark", 2.1, 0.6)
    for yy, flip in ((sy0, 1), (sy1, -1)):          # rolled ends
        ry = 21
        k.line((sx0 - 14, yy - ry), (sx1 + 14, yy - ry), "dark", 2.0, 0.7)
        k.line((sx0 - 14, yy + ry), (sx1 + 14, yy + ry), "dark", 2.0, 0.7)
        for ex, sgn in ((sx0 - 14, -1), (sx1 + 14, 1)):
            k.ellipse(ex, yy, 9, ry, a0=0, a1=365, layer="dark", w=1.9, jit=0.2)
            sp = [(ex + sgn * 0 + 6 * math.cos(t) * (1 - t / 14), yy + 15 * math.sin(t) * (1 - t / 14))
                  for t in np.linspace(0, 9.5, 40)]
            k.path(sp, "mid", 1.2, 0.0)
        k.hatch(rect_poly(sx0 - 6, yy + (2 if flip > 0 else -ry + 1), sx1 + 6, yy + (ry - 1 if flip > 0 else -2)),
                90, 5.5, "mid", 1.0, 0.3)
    k.script(sx0 + 22, sy0 + 62, sx1 - sx0 - 44, 12, lh=24.5, xh=5.4)
    k.line((sx0 + 26, sy0 + 372), (sx1 - 26, sy0 + 372), "mid", 1.2, 0.6)
    k.script(sx0 + 22, sy0 + 396, (sx1 - sx0 - 44) * 0.5, 2, lh=22, xh=5.2)

    seal = (1338, 1068)
    for dx, tip in ((-26, (1284, 1196)), (20, (1378, 1204))):
        rib = [(seal[0] + dx - 13, 1034), (seal[0] + dx + 13, 1034), (tip[0] + 16, tip[1]),
               (tip[0], tip[1] - 16), (tip[0] - 16, tip[1] + 4)]
        k.poly(rib, "chalk", 3.0, 0.8, over=1)
        k.hatch(rib, 70, 5.5, "chalk", 2.2, 0.5)
    k.erase(arc_pts(seal[0], seal[1], 52, 0, 360))
    k.circle(seal[0], seal[1], 52, "chalk", 4.2, 0.9)
    k.circle(seal[0], seal[1], 39, "chalk", 2.6, 0.5)
    k.hatch(arc_pts(seal[0], seal[1], 50, 0, 360), 48, 4.6, "chalk", 2.4, 0.5)
    k.hatch(np.vstack([arc_pts(seal[0], seal[1], 50, -10, 140), arc_pts(seal[0], seal[1], 20, 140, -10)]),
            128, 5.5, "chalk", 2.2, 0.5)
    k.line((seal[0], sy1 + 20), (seal[0] - 8, seal[1] - 50), "chalk", 2.6, 0.4)

    # notes
    k.script(96, 386, 330, 4, lh=20, xh=5.2)
    k.script(1196, 388, 300, 5, lh=20, xh=5.2)
    k.script(110, 118, 470, 8, lh=22, xh=5.8)
    k.script(930, 150, 520, 6, lh=22, xh=5.8)
    k.script(120, 1318, 560, 7, lh=22, xh=5.8)
    k.script(1010, 1330, 440, 8, lh=22, xh=5.8)

    # margin studies: a pair of teeth in mesh (top), a pulley block (bottom)
    k.circle(770, 210, 74, "mid", 1.5, 0.4)
    k.circle(770, 210, 60, "faint", 1.2, 0.3)
    tp = []
    for i in range(9):
        a = math.radians(-160 + i * 20)
        for da, rr in ((-6, 60), (-3, 74), (3, 74), (6, 60)):
            tp.append((770 + rr * math.cos(a + math.radians(da)), 210 + rr * math.sin(a + math.radians(da))))
    k.path(tp, "mid", 1.4, 0.3)
    k.prick(770, 210)
    k.line((640, 210), (900, 210), "faint", 1.2, 0.4)
    k.circle(820, 1420, 46, "mid", 1.6, 0.4)
    k.circle(820, 1420, 12, "mid", 1.4, 0.2)
    k.line((774, 1420), (760, 1548), "mid", 1.4, 0.8)
    k.line((866, 1420), (880, 1300), "mid", 1.4, 0.8)
    k.line((820, 1290), (820, 1560), "faint", 1.2, 0.4)
    return k.render()


def codex_platform(seed):
    """A screw printing press in front elevation, pulling a printed sheet."""
    k = Codex(seed)
    cx = 800.0

    # construction
    k.line((cx, 318), (cx, 1296), "faint", 1.2, 0.5)
    for y in (470, 626, 906, 1130):
        k.line((300, y), (1300, y), "faint", 1.2, 0.5)
    k.line((480, 470), (1120, 1130), "faint", 1.2, 0.5, over=60)
    k.line((1120, 470), (480, 1130), "faint", 1.2, 0.5, over=60)
    k.ellipse(cx, 728, 252, 50, a0=-40, a1=215, layer="faint", w=1.3, jit=0.3)
    k.circle(480, 1130, 660, "faint", 1.2, 0.3, a0=-92, a1=-42)
    k.circle(1120, 1130, 660, "faint", 1.2, 0.3, a0=-138, a1=-88)

    # ground and sill
    k.line((290, 1177), (1310, 1177), "dark", 2.4, 1.2)
    k.hatch(rect_poly(300, 1179, 1300, 1202), 118, 9, "mid", 1.1, 0.4)
    sill = rect_poly(408, 1130, 1192, 1177)
    k.poly(sill, "dark", 2.3, 0.9, over=3)
    k.hatch(rect_poly(408, 1156, 1192, 1177), 60, 5, "mid", 1.0, 0.4)

    # cheeks (the two uprights)
    for x0, x1 in ((480, 546), (1054, 1120)):
        k.poly(rect_poly(x0, 470, x1, 1130), "dark", 2.4, 1.0, over=3)
        k.hatch(rect_poly(x1 - 24, 470, x1, 1130), 62, 4.6, "mid", 1.05, 0.4)
        k.path(smooth([(x0 + 16, 480), (x0 + 19, 700), (x0 + 14, 920), (x0 + 18, 1124)], 10), "faint", 1.2, 0.8)
        k.path(smooth([(x0 + 30, 480), (x0 + 27, 760), (x0 + 32, 1124)], 10), "faint", 1.2, 0.8)

    # cap with moulding, and the head that carries the nut
    cap = rect_poly(436, 410, 1164, 470)
    k.poly(cap, "dark", 2.4, 1.0, over=3)
    k.poly(rect_poly(422, 392, 1178, 410), "dark", 2.1, 0.8, over=2)
    k.hatch(rect_poly(436, 448, 1164, 470), 60, 4.6, "mid", 1.05, 0.4)
    head = rect_poly(546, 560, 1054, 626)
    k.poly(head, "dark", 2.3, 0.9, over=2)
    k.hatch(rect_poly(546, 602, 1054, 626), 60, 4.6, "mid", 1.05, 0.4)
    nut = rect_poly(736, 560, 864, 626)
    k.erase(nut, ("mid",))
    k.poly(nut, "dark", 2.1, 0.6, over=2)
    k.line((736, 560), (864, 626), "mid", 1.2, 0.4)
    k.line((864, 560), (736, 626), "mid", 1.2, 0.4)

    # the screw
    for y0, y1 in ((470, 560), (626, 702)):
        k.line((770, y0), (770, y1), "dark", 2.2, 0.5)
        k.line((830, y0), (830, y1), "dark", 2.2, 0.5)
        y = y0 + 6
        while y < y1 - 8:
            k.line((768, y + 9), (832, y), "dark", 1.7, 0.3)
            k.line((768, y + 14), (832, y + 5), "mid", 1.1, 0.3)
            y += 13.5
        k.hatch(rect_poly(812, y0, 830, y1), 90, 3.4, "mid", 1.0, 0.2)

    # hub and bar
    hub = rect_poly(746, 702, 854, 756)
    k.poly(hub, "dark", 2.3, 0.6, over=2)
    k.hatch(rect_poly(822, 702, 854, 756), 62, 4.2, "mid", 1.0, 0.3)
    bar = [(854, 716), (1016, 730), (1016, 746), (854, 742)]
    k.poly(bar, "dark", 2.1, 0.6, over=1.5)
    k.hatch([(854, 731), (1016, 739), (1016, 746), (854, 742)], 10, 3.2, "mid", 1.0, 0.2)
    grip = arc_pts(1040, 739, 30, 0, 360, ry=14, rot=5)
    k.erase(grip)
    k.path(grip, "dark", 2.2, 0.3, closed=True)
    k.hatch(np.vstack([arc_pts(1040, 739, 30, 0, 180, ry=14, rot=5)]), 62, 3.6, "mid", 1.0, 0.2)
    stub = [(746, 720), (712, 723), (712, 737), (746, 740)]
    k.poly(stub, "dark", 2.0, 0.4, over=1)
    k.ellipse(800, 729, 17, 11, layer="dark", w=1.7, jit=0.2)

    # toe, hose, cords and platen
    hose = rect_poly(738, 770, 862, 848)
    k.poly([(778, 756), (822, 756), (812, 770), (788, 770)], "dark", 1.9, 0.4, over=1)
    k.poly(hose, "dark", 2.2, 0.7, over=2)
    k.line((738, 770), (862, 848), "mid", 1.2, 0.4)
    k.line((862, 770), (738, 848), "mid", 1.2, 0.4)
    k.hatch(rect_poly(838, 770, 862, 848), 62, 4.2, "mid", 1.0, 0.3)
    for a, b in (((742, 848), (648, 874)), ((858, 848), (952, 874)), ((772, 848), (734, 874)), ((828, 848), (866, 874))):
        k.line(a, b, "dark", 1.6, 0.6)
    platen = rect_poly(634, 874, 966, 908)
    k.poly(platen, "dark", 2.4, 0.8, over=2)
    k.hatch(platen, 60, 4.4, "mid", 1.05, 0.4)
    k.hatch(rect_poly(634, 893, 966, 908), 120, 4.4, "mid", 1.0, 0.3)

    # forme of type, coffin, rails and their posts
    k.poly(rect_poly(604, 932, 996, 948), "dark", 1.9, 0.5, over=1)
    x = 610.0
    while x < 992:
        k.line((x, 933), (x, 947), "mid", 1.1, 0.1)
        x += k.rng.uniform(5, 9)
    coffin = rect_poly(574, 948, 1026, 988)
    k.poly(coffin, "dark", 2.2, 0.8, over=2)
    k.hatch(rect_poly(574, 970, 1026, 988), 60, 4.6, "mid", 1.0, 0.4)
    rails = rect_poly(546, 988, 1054, 1016)
    k.poly(rails, "dark", 2.2, 0.8, over=2)
    k.hatch(rails, 118, 5.5, "mid", 1.0, 0.4)
    for x0 in (612, 954):
        post = rect_poly(x0, 1016, x0 + 34, 1130)
        k.poly(post, "dark", 2.0, 0.7, over=2)
        k.hatch(rect_poly(x0 + 20, 1016, x0 + 34, 1130), 62, 4.4, "mid", 1.0, 0.3)

    # the printed sheet, in red chalk, drawn off the forme and hanging in front
    lft = smooth([(668, 926), (664, 990), (672, 1050), (667, 1108)], 10)
    bot = smooth([(667, 1108), (760, 1116), (860, 1108), (912, 1092)], 10)
    rgt = smooth([(912, 1092), (934, 1040), (930, 980), (934, 926)], 10)
    sheet = np.vstack([lft, bot, rgt])
    k.erase(sheet)
    k.path(lft, "chalk", 3.4, 0.6)
    k.path(bot, "chalk", 3.4, 0.6)
    k.path(rgt, "chalk", 3.4, 0.6)
    k.line((668, 926), (934, 926), "chalk", 3.0, 0.5)
    curl = [(912, 1092), (938, 1112), (946, 1076)]
    k.path(smooth([(912, 1092), (930, 1110), (946, 1104), (942, 1070), (931, 1046)], 8), "chalk", 2.8, 0.3)
    k.hatch(curl, 40, 4.0, "chalk", 1.8, 0.2)
    drop = rect_poly(690, 954, 728, 992)
    k.poly(drop, "chalk", 2.4, 0.4, over=1)
    k.hatch(drop, 50, 4.6, "chalk", 1.9, 0.3)
    for i in range(8):
        y = 958 + i * 17.5
        x = 742.0 if i < 2 else 690.0
        end = 912 - (0 if i < 7 else 90)
        while x < end - 14:
            ln = min(end - x, k.rng.uniform(16, 52))
            pts = [(x + t * ln, y + 1.6 * math.sin(t * ln / 5.0 + i) + k.rng.uniform(-0.6, 0.6))
                   for t in np.linspace(0, 1, max(3, int(ln / 5)))]
            k.path(pts, "chalk", 2.1, 0.0, taper=0.15)
            x += ln + k.rng.uniform(6, 11)

    # left study: the screw and its nut, enlarged
    sc = (248.0, 792.0)
    k.circle(sc[0], sc[1], 122, "mid", 1.7, 0.4)
    k.circle(sc[0], sc[1], 134, "faint", 1.2, 0.3)
    k.line((216, 696), (216, 888), "dark", 1.9, 0.4)
    k.line((280, 696), (280, 888), "dark", 1.9, 0.4)
    y = 700.0
    while y < 876:
        k.line((204, y + 14), (292, y), "dark", 1.7, 0.3)
        k.line((204, y + 14), (216, y + 21), "mid", 1.3, 0.1)
        k.line((292, y), (280, y + 9), "mid", 1.3, 0.1)
        y += 17
    nutb = rect_poly(186, 772, 310, 826)
    k.erase(nutb)
    k.poly(nutb, "dark", 2.0, 0.5, over=2)
    k.hatch(nutb, 60, 4.6, "mid", 1.0, 0.3)
    k.dash((368, 770), (766, 664), "faint", 1.3)
    k.prick(sc[0], sc[1] - 122)

    # right study: the page and its type area, found with diagonals
    px0, py0, pw, ph = 1232.0, 606.0, 212.0, 318.0
    page = rect_poly(px0, py0, px0 + pw, py0 + ph)
    k.poly(page, "dark", 2.0, 0.7, over=4)
    k.line((px0, py0), (px0 + pw, py0 + ph), "faint", 1.3, 0.4, over=24)
    k.line((px0 + pw, py0), (px0, py0 + ph), "faint", 1.3, 0.4, over=24)
    k.line((px0 + pw / 2, py0 - 26), (px0 + pw / 2, py0 + ph + 26), "faint", 1.2, 0.4)
    k.circle(px0 + pw / 2, py0 + pw / 2 + 8, pw / 2, "faint", 1.3, 0.3)
    tb = rect_poly(px0 + pw / 9, py0 + ph / 9, px0 + pw * 7 / 9, py0 + ph * 7 / 9)
    k.poly(tb, "mid", 1.5, 0.5, over=3)
    k.script(tb[0][0] + 6, tb[0][1] + 20, tb[1][0] - tb[0][0] - 12, 12, lh=16.6, xh=4.0, w=0.9, ragged=0.08)
    k.circle(px0, py0 + ph, pw, "faint", 1.2, 0.3, a0=-92, a1=2)
    k.dash((940, 1010), (px0, py0 + ph * 0.8), "faint", 1.3)

    # notes
    k.script(96, 392, 300, 4, lh=20, xh=5.2)
    k.script(1210, 392, 290, 5, lh=20, xh=5.2)
    k.script(100, 962, 270, 7, lh=20, xh=5.2)
    k.script(1226, 968, 270, 7, lh=20, xh=5.2)
    k.script(120, 112, 500, 8, lh=22, xh=5.8)
    k.script(940, 136, 520, 6, lh=22, xh=5.8)
    k.script(120, 1318, 540, 7, lh=22, xh=5.8)
    k.script(980, 1326, 480, 8, lh=22, xh=5.8)

    # margin studies: a pair of ink balls (top), a sheet's proportions (bottom)
    for bx, tilt in ((726, -16), (818, 14)):
        t = math.radians(tilt)
        ax, ay = math.sin(t), -math.cos(t)
        k.path(arc_pts(bx, 250, 36, 180 + tilt, 360 + tilt), "mid", 1.6, 0.3)
        k.line((bx - 36 * math.cos(t), 250 - 36 * math.sin(t)), (bx + 36 * math.cos(t), 250 + 36 * math.sin(t)),
               "mid", 1.5, 0.3)
        k.line((bx + ax * 36, 250 + ay * 36), (bx + ax * 96, 250 + ay * 96), "mid", 2.6, 0.3)
        k.hatch(arc_pts(bx, 250, 36, 180 + tilt, 360 + tilt), 60, 4.4, "mid", 1.0, 0.3)
    sp = rect_poly(736, 1338, 866, 1522)
    k.poly(sp, "mid", 1.5, 0.6, over=4)
    k.line(sp[0], sp[2], "faint", 1.2, 0.4)
    k.line(sp[1], sp[3], "faint", 1.2, 0.4)
    k.circle(801, 1403, 65, "faint", 1.2, 0.3)
    return k.render()


def codex_frontier(seed):
    """A divided circle with dividers set on it: one sector, the share held
    at home, in red chalk; three smaller circles carry other shares."""
    k = Codex(seed)
    C = np.array([620.0, 800.0])
    R = 322.0
    ri = R - 26

    def at(a, r, c=C):
        t = math.radians(a)
        return (c[0] + r * math.cos(t), c[1] + r * math.sin(t))

    # construction
    k.line((60, C[1]), (1560, C[1]), "faint", 1.2, 0.5)
    k.line((C[0], 330), (C[0], 1280), "faint", 1.2, 0.5)
    for a in (45, 135):
        k.line(at(a, R + 150), at(a + 180, R + 150), "faint", 1.2, 0.5)
    k.poly(rect_poly(C[0] - R, C[1] - R, C[0] + R, C[1] + R), "faint", 1.3, 0.5, over=22)
    k.poly([at(a, R) for a in (0, 90, 180, 270)], "faint", 1.2, 0.4, over=10)
    k.circle(C[0], C[1], R * math.sqrt(2), "faint", 1.2, 0.3, a0=198, a1=252)
    k.circle(C[0], C[1], R * math.sqrt(2), "faint", 1.2, 0.3, a0=18, a1=72)
    k.circle(C[0], C[1], R * math.sqrt(2), "faint", 1.2, 0.3, a0=108, a1=162)
    k.circle(C[0] - R, C[1] + R, R, "faint", 1.2, 0.3, a0=-90, a1=0)

    # the three smaller circles sit on one arc struck from the centre
    RA = 700.0
    k.dash_path(arc_pts(C[0], C[1], RA, -40, 40), "faint", 1.3)
    small = [(-27, 44.0), (0, 158.0), (27, 20.0)]
    for a, _ in small:
        k.line(C, at(a, RA + 120), "faint", 1.2, 0.5)

    # the rim: two circles with graduations between
    k.circle(C[0], C[1], R, "dark", 2.6, 0.5)
    k.circle(C[0], C[1], ri, "dark", 1.9, 0.4)
    for i in range(72):
        a = i * 5
        if i % 6 == 0:
            k.line(at(a, ri - 12), at(a, R), "dark", 1.8, 0.1)
        else:
            k.line(at(a, ri), at(a, ri + (16 if i % 2 == 0 else 10)), "mid", 1.3, 0.1)
    k.circle(C[0], C[1], R * 0.58, "mid", 1.4, 0.4)
    for i in range(12):
        k.line(at(i * 30, 36), at(i * 30, ri - 12), "faint", 1.3, 0.4)

    # the share
    a0, a1 = -118.0, -21.0
    sector = np.vstack([[C], arc_pts(C[0], C[1], ri, a0, a1)])
    k.hatch(sector, 58, 6.6, "chalk", 2.3, 0.6)
    outer = np.vstack([arc_pts(C[0], C[1], ri, a0, a1), arc_pts(C[0], C[1], R * 0.58, a1, a0)])
    k.hatch(outer, 126, 7.5, "chalk", 2.0, 0.6)
    k.line(C, at(a0, R + 14), "chalk", 3.8, 0.7)
    k.line(C, at(a1, R + 14), "chalk", 3.8, 0.7)
    k.path(arc_pts(C[0], C[1], ri, a0, a1), "chalk", 3.6, 0.4)
    k.path(arc_pts(C[0], C[1], R + 30, a0, a1), "chalk", 2.2, 0.4)
    for a in (a0, a1):
        k.line(at(a, R + 22), at(a, R + 38), "chalk", 2.2, 0.1)

    # hub
    k.erase(arc_pts(C[0], C[1], 34, 0, 360))
    k.circle(C[0], C[1], 34, "dark", 2.2, 0.3)
    k.circle(C[0], C[1], 13, "dark", 1.8, 0.2)
    k.hatch(np.vstack([arc_pts(C[0], C[1], 34, 0, 130), arc_pts(C[0], C[1], 13, 130, 0)]), 52, 3.6, "mid", 1.0, 0.2)

    # smaller circles
    for a, span in small:
        c = np.array(at(a, RA))
        r = 86.0
        k.circle(c[0], c[1], r, "dark", 2.3, 0.4)
        k.circle(c[0], c[1], r - 11, "mid", 1.4, 0.3)
        for i in range(24):
            k.line(at(i * 15, r - 11, c), at(i * 15, r - (0 if i % 6 == 0 else 5), c), "mid", 1.2, 0.1)
        s0 = -90 - span / 2 + 20
        sec = np.vstack([[c], arc_pts(c[0], c[1], r - 11, s0, s0 + span)])
        k.hatch(sec, 58, 4.6, "mid", 1.15, 0.4)
        k.line(c, at(s0, r, c), "dark", 1.9, 0.3)
        k.line(c, at(s0 + span, r, c), "dark", 1.9, 0.3)
        k.prick(c[0], c[1])

    # dividers: one point on the centre, the other on the rim at the sector's edge
    A = C
    B = np.array(at(a1, ri))
    ab = B - A
    L = float(np.hypot(*ab))
    up = np.array([ab[1], -ab[0]]) / L
    if up[1] > 0:
        up = -up
    H = (A + B) / 2 + up * 318
    for foot, side in ((A, -1), (B, 1)):
        v = (foot - H) / np.hypot(*(foot - H))
        nrm = np.array([-v[1], v[0]])
        leg = [H + nrm * 10, H + v * 250 + nrm * 6.5, foot, H + v * 250 - nrm * 6.5, H - nrm * 10]
        k.erase(leg)
        k.poly(leg, "dark", 2.1, 0.5, over=0.5)
        half = [H, H + v * 250, foot, H + v * 250 + nrm * 6.5 * side, H + nrm * 10 * side]
        k.hatch(half, math.degrees(math.atan2(v[1], v[0])) + 32, 3.6, "mid", 1.05, 0.2)
        k.line(H + v * 250 + nrm * 7, H + v * 250 - nrm * 7, "dark", 1.6, 0.1)
        k.line(H + v * 262 + nrm * 6, H + v * 262 - nrm * 6, "dark", 1.4, 0.1)
    k.erase(arc_pts(H[0], H[1], 22, 0, 360))
    k.circle(H[0], H[1], 22, "dark", 2.3, 0.3)
    k.circle(H[0], H[1], 8, "dark", 1.8, 0.2)
    k.hatch(np.vstack([arc_pts(H[0], H[1], 22, 0, 130), arc_pts(H[0], H[1], 8, 130, 0)]), 52, 3.4, "mid", 1.0, 0.2)
    nrm = np.array([-up[1], up[0]])
    stem = [H + up * 22 + nrm * 6, H + up * 54 + nrm * 6, H + up * 54 - nrm * 6, H + up * 22 - nrm * 6]
    k.poly(stem, "dark", 1.9, 0.3, over=0.5)
    k.hatch(stem, 20, 3.2, "mid", 1.0, 0.1)
    kc = H + up * 63
    k.circle(kc[0], kc[1], 10, "dark", 1.9, 0.2)
    k.circle(A[0], A[1], L, "faint", 1.3, 0.3, a0=-60, a1=10)

    # a bisected angle, lower left
    q = np.array([92.0, 1196.0])
    k.line(q, q + (240, 0), "mid", 1.5, 0.6)
    k.line(q, q + (196, -150), "mid", 1.5, 0.6)
    k.circle(q[0], q[1], 150, "faint", 1.3, 0.3, a0=-52, a1=8)
    k.dash(q, q + (232, -78), "mid", 1.2)
    k.circle(q[0] + 150, q[1], 96, "faint", 1.2, 0.3, a0=-120, a1=-60)
    k.circle(q[0] + 119, q[1] - 91, 96, "faint", 1.2, 0.3, a0=-25, a1=40)
    k.prick(q[0], q[1])

    # notes
    k.script(78, 398, 200, 7, lh=20, xh=5.2)
    k.script(86, 980, 210, 5, lh=20, xh=5.2)
    k.script(806, 392, 290, 4, lh=20, xh=5.2)
    k.script(1392, 596, 130, 6, lh=20, xh=5.0)
    k.script(1392, 900, 130, 6, lh=20, xh=5.0)
    k.script(874, 1146, 250, 4, lh=20, xh=5.2)
    k.script(120, 112, 480, 8, lh=22, xh=5.8)
    k.script(980, 132, 480, 7, lh=22, xh=5.8)
    k.script(140, 1322, 520, 7, lh=22, xh=5.8)
    k.script(960, 1312, 500, 8, lh=22, xh=5.8)

    # margin studies: a set square (top), a six-petal compass flower (bottom)
    tri = [(716, 286), (884, 286), (716, 150)]
    k.poly(tri, "mid", 1.6, 0.6, over=5)
    k.circle(716, 286, 60, "faint", 1.2, 0.3, a0=-92, a1=2)
    k.poly([(740, 264), (826, 264), (740, 194)], "faint", 1.2, 0.4, over=2)
    fc = (800.0, 1428.0)
    k.circle(fc[0], fc[1], 62, "mid", 1.5, 0.3)
    for i in range(6):
        p = at(i * 60, 62, fc)
        k.circle(p[0], p[1], 62, "faint", 1.3, 0.2, a0=i * 60 + 120, a1=i * 60 + 240)
    k.prick(fc[0], fc[1])
    return k.render()


def codex_parks(seed):
    """A formal garden in one-point perspective, with a coin at its centre."""
    k = Codex(seed)
    VP = np.array([800.0, 468.0])
    KZ, HALF, DEPTH = 3.733, 610.0, 712.0

    def gp(u, z):
        s = 1.0 / (1.0 + KZ * z)
        return (VP[0] + HALF * u * s, VP[1] + DEPTH * s)

    def zline(z, u0, u1, layer="mid", w=1.2, jit=0.4):
        k.line(gp(u0, z), gp(u1, z), layer, w, jit)

    def uline(u, z0, z1, layer="mid", w=1.2, jit=0.4):
        k.line(gp(u, z0), gp(u, z1), layer, w, jit)

    # construction: horizon, orthogonals through the page, arcs in the sky
    k.line((50, VP[1]), (1550, VP[1]), "faint", 1.3, 0.5)
    for u in (-2.4, -1.8, -1.4, -1.0, -0.5, 0.0, 0.5, 1.0, 1.4, 1.8, 2.4):
        far = VP + (np.array([VP[0] + HALF * u, VP[1] + DEPTH]) - VP) * 1.58
        k.line(VP, far, "faint", 1.15, 0.5)
    for r in (236, 330):
        k.circle(VP[0], VP[1], r, "faint", 1.2, 0.3, a0=182, a1=358)
    k.line((VP[0], 318), (VP[0], VP[1]), "faint", 1.2, 0.4)
    k.prick(VP[0], VP[1])

    ZC, RU, RZ = 0.25, 0.34, 0.14          # the round plaza

    # ground: outline, paths, plaza
    k.poly([gp(-1, 0), gp(1, 0), gp(1, 1), gp(-1, 1)], "dark", 2.4, 0.9, over=4)
    for u in (-0.94, 0.94):
        uline(u, 0.012, 0.975, "mid", 1.3)
    zline(0.012, -0.94, 0.94, "mid", 1.3)
    zline(0.975, -0.94, 0.94, "mid", 1.2)
    plaza = [gp(RU * math.cos(t), ZC + RZ * math.sin(t)) for t in np.linspace(0, TAU, 90)]
    inner = [gp(0.24 * math.cos(t), ZC + 0.099 * math.sin(t)) for t in np.linspace(0, TAU, 80)]

    beds = []
    for sgn in (-1, 1):
        beds.append((sgn * 0.13, sgn * 0.88, 0.028, ZC - RZ - 0.022))        # front
        beds.append((sgn * 0.13, sgn * 0.88, ZC + RZ + 0.03, 0.62))          # middle
        beds.append((sgn * 0.13, sgn * 0.88, 0.66, 0.95))                    # far
    for u0, u1, z0, z1 in beds:
        quad = [gp(u0, z0), gp(u1, z0), gp(u1, z1), gp(u0, z1)]
        k.poly(quad, "dark", 1.9, 0.6, over=2)
        # furrows: equal steps on the ground, so they close up with distance
        y = quad[0][1] - 7
        while y > quad[2][1] + 3:
            s = (y - VP[1]) / DEPTH
            z = (1.0 / s - 1.0) / KZ
            a, b = gp(u0 + math.copysign(0.012, u0), z), gp(u1 - math.copysign(0.012, u1), z)
            k.line(a, b, "mid", 1.0, 0.5)
            y -= max(3.6, 11.5 * s * s)
    k.erase(plaza, ("mid", "dark"))
    k.path(plaza, "dark", 2.2, 0.5, closed=True)
    k.path(inner, "mid", 1.5, 0.4, closed=True)
    for i in range(16):
        t = i * TAU / 16
        k.line(gp(0.24 * math.cos(t), ZC + 0.099 * math.sin(t)), gp(RU * math.cos(t), ZC + RZ * math.sin(t)),
               "mid", 1.1, 0.2)

    # far end: hedge and a small pavilion on the axis
    hedge = [gp(u, 1.0) for u in np.linspace(-1, 1, 60)]
    hed = [(x, y - 9 - 3.5 * abs(math.sin(i * 0.9))) for i, (x, y) in enumerate(hedge)]
    k.path(hed, "mid", 1.3, 0.3)
    k.hatch(hed + hedge[::-1], 62, 3.2, "mid", 0.95, 0.2)
    bx0, bx1, by = 728.0, 872.0, gp(0, 1)[1]
    pav = rect_poly(bx0, by - 64, bx1, by)
    k.erase(pav + [(800, by - 96)])
    k.poly(pav, "dark", 1.9, 0.5, over=2)
    k.poly([(bx0 - 8, by - 64), (bx1 + 8, by - 64), (800, by - 98)], "dark", 1.9, 0.5, over=2)
    for x in np.linspace(bx0 + 12, bx1 - 12, 6):
        k.line((x, by - 60), (x, by - 2), "mid", 1.4, 0.2)
    k.path(arc_pts(800, by - 24, 14, 180, 360), "dark", 1.5, 0.2)
    k.line((786, by - 24), (786, by), "dark", 1.5, 0.1)
    k.line((814, by - 24), (814, by), "dark", 1.5, 0.1)
    k.hatch(rect_poly(786, by - 24, 814, by), 62, 2.8, "mid", 1.0, 0.1)
    k.hatch([(bx0 - 8, by - 64), (bx1 + 8, by - 64), (800, by - 98)], 62, 3.4, "mid", 0.95, 0.2)

    # trees in two rows, drawn from the back forward
    def tree(u, z, phase):
        s = 1.0 / (1.0 + KZ * z)
        bx, byy = gp(u, z)
        r = 100.0 * s
        cyy = byy - 238.0 * s
        lw = max(1.3, 2.3 * s ** 0.5)
        ph = k.rng.uniform(0, TAU, 3)
        nl = 9
        lobes = [((i + k.rng.uniform(-0.22, 0.22)) * TAU / nl + ph[0],
                  r * k.rng.uniform(0.50, 0.62), r * k.rng.uniform(0.36, 0.46)) for i in range(nl)]
        crown = []
        for t in np.linspace(0, TAU, 240, endpoint=False):
            best = 0.55 * r
            for la, ld, lr in lobes:
                dsc = lr * lr - (ld * math.sin(t - la)) ** 2
                if dsc >= 0 and math.cos(t - la) > 0:
                    best = max(best, ld * math.cos(t - la) + math.sqrt(dsc))
            crown.append((bx + 0.95 * best * math.cos(t), cyy + 0.90 * best * math.sin(t)))
        tw = 9.0 * s
        trunk = [(bx - tw, byy), (bx - tw * 0.8, cyy + r * 0.7), (bx + tw * 0.8, cyy + r * 0.7), (bx + tw, byy)]
        # cast shadow on the ground
        sh = arc_pts(bx + 78 * s, byy + 2 * s, 96 * s, 0, 360, ry=13 * s)
        k.hatch(sh, 4, max(2.6, 4.6 * s), "mid", 1.0, 0.2)
        k.erase(trunk)
        k.line(trunk[0], trunk[1], "dark", lw, 0.4)
        k.line(trunk[3], trunk[2], "dark", lw, 0.4)
        k.hatch([(bx, byy), (bx, cyy + r * 0.7), trunk[2], trunk[3]], 70, max(2.4, 3.6 * s), "mid", 1.0, 0.2)
        k.erase(crown)
        k.path(crown, "dark", lw, 0.4, closed=True)
        gap = max(2.8, 7.0 * s ** 0.6)
        k.hatch(crown, 52, gap * 1.5, "mid", 1.0, 0.4, skip=0.1)
        shade = clip_poly(crown, 0.62, 0.78, 0.62 * bx + 0.78 * cyy + 0.12 * r, keep_greater=True)
        if len(shade) > 2:
            k.hatch(shade, 52, gap * 0.75, "mid", 1.05, 0.4)
            deep = clip_poly(crown, 0.62, 0.78, 0.62 * bx + 0.78 * cyy + 0.52 * r, keep_greater=True)
            if len(deep) > 2:
                k.hatch(deep, 128, gap, "mid", 1.0, 0.4)
        # leaf clumps
        for _ in range(int(4 + 7 * s)):
            a = k.rng.uniform(0, TAU)
            d = r * k.rng.uniform(0.15, 0.68)
            cr = r * k.rng.uniform(0.16, 0.28)
            a0 = k.rng.uniform(150, 260)
            k.path(arc_pts(bx + d * math.cos(a), cyy + d * math.sin(a), cr, a0, a0 + k.rng.uniform(90, 170)),
                   "mid", max(1.0, lw * 0.6), 0.2)

    for z in (0.86, 0.53, 0.32, 0.175, 0.072, 0.0):
        for sgn in (-1, 1):
            tree(sgn * 1.085, z, sgn)

    # the coin: red chalk, standing on the plaza
    base = gp(0, ZC)
    cr = 106.0
    cc = (800.0, base[1] - cr + 6)
    k.hatch(arc_pts(cc[0] + 74, base[1] + 6, 118, 0, 360, ry=15), 4, 4.0, "mid", 1.05, 0.2)
    edge = np.vstack([arc_pts(cc[0], cc[1], cr, -78, 78), arc_pts(cc[0] + 13, cc[1], cr, 78, -78)])
    k.erase(np.vstack([arc_pts(cc[0], cc[1], cr + 2, 78, 282), arc_pts(cc[0] + 13, cc[1], cr + 2, -78, 78)]))
    k.path(arc_pts(cc[0] + 13, cc[1], cr, -78, 78), "chalk", 3.4, 0.4)
    for a in range(-72, 76, 8):
        t = math.radians(a)
        k.line((cc[0] + cr * math.cos(t), cc[1] + cr * math.sin(t)),
               (cc[0] + 13 + cr * math.cos(t), cc[1] + cr * math.sin(t)), "chalk", 1.9, 0.1)
    k.circle(cc[0], cc[1], cr, "chalk", 4.4, 0.6)
    k.circle(cc[0], cc[1], cr - 15, "chalk", 2.6, 0.4)
    for a in range(0, 360, 9):
        t = math.radians(a)
        k.line((cc[0] + (cr - 12) * math.cos(t), cc[1] + (cr - 12) * math.sin(t)),
               (cc[0] + (cr - 3) * math.cos(t), cc[1] + (cr - 3) * math.sin(t)), "chalk", 1.7, 0.1)
    face = arc_pts(cc[0], cc[1], cr - 15, 0, 360)
    k.hatch(crescent(cc[0], cc[1], cr - 15, 38), 52, 4.8, "chalk", 2.0, 0.5)
    k.hatch(crescent(cc[0], cc[1], cr - 15, 17), 128, 5.4, "chalk", 1.8, 0.5)
    # device on the coin: a small tree
    tc = (cc[0] - 8, cc[1] - 22)
    dev = arc_pts(tc[0], tc[1], 31, 0, 360)
    k.erase(dev, ("chalk",))
    k.circle(tc[0], tc[1], 31, "chalk", 3.4, 0.5)
    k.hatch(crescent(tc[0], tc[1], 31, 20), 52, 4.0, "chalk", 1.9, 0.3)
    trunk = [(tc[0] - 5, tc[1] + 30), (tc[0] + 5, tc[1] + 30), (tc[0] + 7, cc[1] + 50), (tc[0] - 7, cc[1] + 50)]
    k.erase(trunk, ("chalk",))
    k.poly(trunk, "chalk", 2.8, 0.2, over=0.5)
    k.line((cc[0] - 52, cc[1] + 51), (cc[0] + 34, cc[1] + 51), "chalk", 3.0, 0.4)

    # notes
    k.script(84, 384, 340, 4, lh=20, xh=5.2)
    k.script(1176, 388, 340, 4, lh=20, xh=5.2)
    k.script(96, 506, 240, 5, lh=20, xh=5.2)
    k.script(1270, 506, 240, 5, lh=20, xh=5.2)
    k.script(110, 112, 470, 8, lh=22, xh=5.8)
    k.script(1010, 128, 470, 7, lh=22, xh=5.8)
    k.script(120, 1312, 470, 8, lh=22, xh=5.8)
    k.script(1010, 1322, 470, 7, lh=22, xh=5.8)

    # margin studies: the garden in plan (top), a measuring line (bottom)
    pl = rect_poly(706, 124, 894, 290)
    k.poly(pl, "mid", 1.6, 0.6, over=4)
    k.line((800, 124), (800, 290), "mid", 1.1, 0.4)
    k.line((706, 207), (894, 207), "mid", 1.1, 0.4)
    k.erase(arc_pts(800, 207, 30, 0, 360), ("mid",))
    k.circle(800, 207, 30, "mid", 1.5, 0.3)
    k.circle(800, 207, 12, "chalk", 2.2, 0.2)
    for qx, qy in ((753, 165), (847, 165), (753, 249), (847, 249)):
        k.hatch(rect_poly(qx - 34, qy - 28, qx + 34, qy + 28), 58, 5.0, "mid", 0.95, 0.3)
    k.line((690, 1436), (910, 1436), "mid", 1.6, 0.6)
    for i in range(12):
        x = 690 + i * 20
        k.line((x, 1436), (x, 1436 - (16 if i % 3 == 0 else 8)), "mid", 1.2, 0.1)
    k.circle(690, 1436, 110, "faint", 1.2, 0.3, a0=-62, a1=4)
    return k.render()


def codex_arbitrators(seed):
    """A balance, and five figures on a compass arc with one picked out."""
    k = Codex(seed)
    P = np.array([360.0, 556.0])              # the pivot

    def at(a, r, c=P):
        t = math.radians(a)
        return np.array([c[0] + r * math.cos(t), c[1] + r * math.sin(t)])

    RC = 842.0
    angles = (-5.5, 7.0, 19.5, 32.0, 43.5)
    chosen = 2
    mr = 62.0

    # construction: sight lines from the pivot, the arc the figures stand on
    for i, a in enumerate(angles):
        c = at(a, RC)
        k.line(P, at(a, RC + 150), "faint", 1.2, 0.5)
        v = (c - P) / RC
        nrm = np.array([-v[1], v[0]])
        if i != chosen:
            k.dash(P, c + nrm * mr, "faint", 1.2)
            k.dash(P, c - nrm * mr, "faint", 1.2)
    k.path(arc_pts(P[0], P[1], RC, -22, 58), "faint", 1.3, 0.4)
    k.path(arc_pts(P[0], P[1], RC - mr, -16, 52), "faint", 1.1, 0.4)
    k.path(arc_pts(P[0], P[1], RC + mr, -16, 52), "faint", 1.1, 0.4)
    k.line((60, P[1]), (1560, P[1]), "faint", 1.2, 0.5)
    k.line((P[0], 330), (P[0], 1290), "faint", 1.2, 0.5)
    k.circle(P[0], P[1], 216, "faint", 1.3, 0.3, a0=-34, a1=34)
    k.circle(P[0], P[1], 216, "faint", 1.3, 0.3, a0=146, a1=214)
    k.line((70, 1132), (1040, 1132), "faint", 1.2, 0.5)

    # the chosen sight cone, in chalk
    c = at(angles[chosen], RC)
    v = (c - P) / RC
    nrm = np.array([-v[1], v[0]])
    k.line(P, c + nrm * mr, "chalk", 2.2, 0.6)
    k.line(P, c - nrm * mr, "chalk", 2.2, 0.6)

    # stand
    base = [(282, 1092), (438, 1092), (470, 1132), (250, 1132)]
    k.poly(base, "dark", 2.4, 0.8, over=3)
    k.hatch(base, 60, 5.0, "mid", 1.05, 0.4)
    k.poly([(306, 1066), (414, 1066), (424, 1092), (296, 1092)], "dark", 2.1, 0.6, over=2)
    k.line((234, 1132), (486, 1132), "dark", 2.4, 0.8)
    k.hatch(rect_poly(236, 1134, 484, 1152), 118, 8, "mid", 1.05, 0.3)
    col = [(348, 578), (372, 578), (376, 1066), (344, 1066)]
    k.erase(col, ("faint",))
    k.line(col[0], col[3], "dark", 2.3, 0.7)
    k.line(col[1], col[2], "dark", 2.3, 0.7)
    k.hatch([(362, 578), (372, 578), (376, 1066), (363, 1066)], 62, 4.2, "mid", 1.05, 0.3)
    for y in (640, 652, 1000, 1012):
        k.line((342, y), (378, y), "dark", 1.6, 0.2, over=3)

    # beam, tilted a little
    tilt = 6.0
    half = 216.0
    Lp, Rp = at(180 + tilt, half), at(tilt, half)
    d = (Rp - Lp) / (2 * half)
    nb = np.array([-d[1], d[0]])
    beam = [Lp - nb * 4, P - nb * 13, Rp - nb * 4, Rp + nb * 4, P + nb * 9, Lp + nb * 4]
    k.erase(beam)
    k.poly(beam, "dark", 2.3, 0.6, over=1)
    k.hatch([Lp, P, Rp, Rp + nb * 4, P + nb * 9, Lp + nb * 4], math.degrees(math.atan2(d[1], d[0])) + 58, 3.8,
            "mid", 1.05, 0.3)
    k.erase(arc_pts(P[0], P[1], 17, 0, 360))
    k.circle(P[0], P[1], 17, "dark", 2.3, 0.3)
    k.circle(P[0], P[1], 6, "dark", 1.8, 0.2)
    tip = P - nb * 92
    k.poly([P - nb * 17 - d * 5, tip, P - nb * 17 + d * 5], "dark", 1.9, 0.3, over=0.5)
    k.circle(P[0], P[1] - 108, 108, "faint", 1.2, 0.3, a0=-112, a1=-58)
    k.line((P[0], P[1] - 17), (P[0], P[1] - 124), "mid", 1.2, 0.3)
    k.circle(P[0], P[1] - 132, 9, "dark", 1.9, 0.2)

    # pans
    for end, load in ((Lp, 2), (Rp, 1)):
        k.circle(end[0], end[1], 6, "dark", 1.8, 0.1)
        py = end[1] + 252
        rx, ry = 90.0, 15.0
        for dx in (-rx, rx, -24.0, 30.0):
            yy = py + (ry * 0.9 if abs(dx) < rx else 0)
            k.line(end, (end[0] + dx, yy), "dark", 1.5, 0.9)
        bowl = np.vstack([arc_pts(end[0], py, rx, 0, 180, ry=50), [(end[0] - rx, py)]])
        k.erase(bowl, ("faint", "mid"))
        k.ellipse(end[0], py, rx, ry, layer="dark", w=2.1, jit=0.3)
        k.path(arc_pts(end[0], py, rx, 0, 180, ry=50), "dark", 2.3, 0.4)
        k.hatch(np.vstack([arc_pts(end[0], py, rx, 0, 180, ry=50), arc_pts(end[0], py, rx, 180, 0, ry=ry)]),
                58, 4.6, "mid", 1.05, 0.4)
        k.hatch(np.vstack([arc_pts(end[0], py, rx, 0, 100, ry=50), arc_pts(end[0], py, rx, 100, 0, ry=ry)]),
                122, 5.0, "mid", 1.0, 0.4)
        # small weights standing in the pan
        xs = (-26.0, 22.0) if load == 2 else (0.0,)
        for j, dx in enumerate(xs):
            wr = 20.0 if load == 2 else 30.0
            wc = (end[0] + dx, py - wr * 0.9 + 3)
            k.erase(arc_pts(wc[0], wc[1], wr, 0, 360), ("mid", "dark"))
            k.circle(wc[0], wc[1], wr, "dark", 2.0, 0.3)
            k.hatch(crescent(wc[0], wc[1], wr, wr * 0.9), 52, 3.4, "mid", 1.0, 0.2)
            k.hatch(crescent(wc[0], wc[1], wr, wr * 0.4), 128, 3.8, "mid", 1.0, 0.2)

    # the figures
    for i, a in enumerate(angles):
        c = at(a, RC)
        red = i == chosen
        lay = "chalk" if red else "dark"
        sub = "chalk" if red else "mid"
        disc = arc_pts(c[0], c[1], mr, 0, 360)
        k.erase(disc, ("faint", "mid", "dark") if not red else ("faint", "mid", "dark", "chalk"))
        k.circle(c[0], c[1], mr, lay, 4.2 if red else 2.4, 0.5)
        k.circle(c[0], c[1], mr - 10, sub, 2.4 if red else 1.4, 0.3)
        head = (c[0], c[1] - 15)
        k.circle(head[0], head[1], 15, lay, 3.6 if red else 2.0, 0.3)
        sh = arc_pts(c[0], c[1] + 46, 36, 205, 335)
        k.path(sh, lay, 3.6 if red else 2.0, 0.3)
        k.line(sh[0], (sh[0][0] - 3, c[1] + 40), lay, 2.6 if red else 1.8, 0.2)
        k.line(sh[-1], (sh[-1][0] + 3, c[1] + 40), lay, 2.6 if red else 1.8, 0.2)
        inner = arc_pts(c[0], c[1], mr - 10, 0, 360)
        if red:
            ring = np.vstack([arc_pts(c[0], c[1], mr, 0, 360), arc_pts(c[0], c[1], mr - 10, 360, 0)])
            k.hatch(ring, 56, 3.4, "chalk", 2.0, 0.3)
            k.hatch(crescent(c[0], c[1], mr - 10, 44), 56, 4.8, "chalk", 2.0, 0.5)
            k.hatch(np.vstack([sh, [(c[0], c[1] + 44)]]), 124, 4.6, "chalk", 1.8, 0.3)
            for j in range(18):
                t = j * 20
                k.line(at(t, mr + 10, c), at(t, mr + (24 if j % 2 == 0 else 17), c), "chalk", 2.3, 0.2)
        else:
            k.hatch(crescent(c[0], c[1], mr - 10, 40), 56, 4.2, "mid", 1.05, 0.4)

    # a graded set of weights on the bench, between the stand and the figures
    gx = 552.0
    for wd, ht in ((66, 92), (56, 78), (46, 64), (37, 52), (29, 41), (22, 31)):
        body = [(gx, 1132 - ht), (gx + wd, 1132 - ht), (gx + wd + 4, 1132), (gx - 4, 1132)]
        k.erase(body, ("faint",))
        k.poly(body, "dark", 2.0, 0.5, over=1.5)
        k.hatch([(gx + wd * 0.5, 1132 - ht), (gx + wd, 1132 - ht), (gx + wd + 4, 1132), (gx + wd * 0.5, 1132)],
                60, 3.8, "mid", 1.0, 0.3)
        k.hatch([(gx + wd * 0.78, 1132 - ht), (gx + wd, 1132 - ht), (gx + wd + 4, 1132), (gx + wd * 0.78, 1132)],
                122, 4.2, "mid", 1.0, 0.3)
        kr = wd * 0.16
        k.circle(gx + wd / 2, 1132 - ht - kr - 3, kr, "dark", 1.7, 0.2)
        k.line((gx + wd / 2 - 2, 1132 - ht - 3), (gx + wd / 2 + 2, 1132 - ht - 3), "dark", 1.5, 0.1)
        gx += wd + 15
    k.line((530, 1132), (880, 1132), "dark", 2.2, 0.8)
    k.hatch(rect_poly(534, 1134, 876, 1150), 118, 8, "mid", 1.05, 0.3)

    # notes
    k.script(520, 388, 330, 4, lh=20, xh=5.2)
    k.script(1318, 548, 190, 9, lh=20, xh=5.0)
    k.script(74, 900, 190, 7, lh=20, xh=5.0)
    k.script(1196, 1046, 300, 7, lh=20, xh=5.2)
    k.script(110, 114, 500, 8, lh=22, xh=5.8)
    k.script(960, 126, 500, 7, lh=22, xh=5.8)
    k.script(130, 1316, 500, 7, lh=22, xh=5.8)
    k.script(900, 1322, 560, 8, lh=22, xh=5.8)

    # margin studies: circles in a row (top), a triangle in a half circle (bottom)
    for i in range(4):
        k.circle(700 + i * 52, 232, 22, "mid", 1.4, 0.2)
    k.line((664, 262), (896, 262), "faint", 1.2, 0.4)
    k.path(arc_pts(780, 1500, 96, 180, 360), "mid", 1.5, 0.4)
    k.line((684, 1500), (876, 1500), "mid", 1.5, 0.5)
    k.line((684, 1500), (812, 1410), "faint", 1.3, 0.4)
    k.line((876, 1500), (812, 1410), "faint", 1.3, 0.4)
    k.prick(780, 1500)
    return k.render()


# --------------------------------------------------------------------------
# Style A: Generative data art   /   Style C: Field collage
# --------------------------------------------------------------------------
class Flat:
    """A flat-colour canvas. Coordinates are given in 1600-px space."""

    def __init__(self, bg):
        self.im = Image.new("RGB", (W, W), bg)
        self.d = ImageDraw.Draw(self.im, "RGBA")

    @staticmethod
    def _p(pts):
        return [(float(x) * SS, float(y) * SS) for x, y in pts]

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1.0):
        if fill is not None:
            self.d.rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), fill=fill)
        if outline is not None:
            self.poly(rect_poly(x0, y0, x1, y1), None, outline, width)

    def poly(self, pts, fill=None, outline=None, width=1.0):
        p = self._p(pts)
        if fill is not None:
            self.d.polygon(p, fill=fill)
        if outline is not None:
            self.d.line(p + [p[0], p[1]], fill=outline, width=max(1, int(round(width * SS))), joint="curve")

    def line(self, pts, fill, width=1.0):
        self.d.line(self._p(pts), fill=fill, width=max(1, int(round(width * SS))), joint="curve")

    def circle(self, cx, cy, r, fill=None, outline=None, width=1.0):
        box = ((cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS)
        if outline is None:
            self.d.ellipse(box, fill=fill)
        else:
            self.d.ellipse(box, fill=fill, outline=outline, width=max(1, int(round(width * SS))))


def art_renewable(seed):
    """Three counts of the same fleet. Each source is a field of panel marks
    with its own footprint (solid jade, sky outline, cream outline), printed
    slightly out of register; only where all three agree is a panel yellow."""
    rng = np.random.default_rng(seed)
    c = Flat(FOREST)

    # (centre x, centre y, radius, sources that count it)
    fields = [(622, 716, 296, (0,)), (984, 724, 290, (1,)), (806, 912, 284, (2,)),
              (214, 178, 96, (0, 1)), (1352, 214, 84, (2,)), (1432, 1404, 112, (0, 2)),
              (236, 1408, 88, (1,)), (742, 1512, 58, (0,)), (800, 96, 52, (1, 2)),
              (128, 840, 76, (2,)), (1486, 884, 82, (0, 1))]
    wob = [(rng.uniform(0, TAU), rng.uniform(0, TAU), rng.uniform(0, TAU)) for _ in fields]

    def depth(i, x, y):
        cx, cy, R, _ = fields[i]
        a = math.atan2(y - cy, x - cx)
        p1, p2, p3 = wob[i]
        Rk = R * (1 + 0.075 * math.sin(3 * a + p1) + 0.05 * math.sin(5 * a + p2) + 0.03 * math.sin(9 * a + p3))
        return Rk - math.hypot(x - cx, y - cy)

    px, py = 37.0, 22.5
    tilt = math.radians(-11)
    ct, st = math.cos(tilt), math.sin(tilt)
    pw, ph = 13.6, 6.0                       # half sizes of one panel
    offs = ((0.0, 0.0), (7.5, -6.0), (-7.0, 6.5))
    dim = mix(FOREST, JADE, 0.30)

    def panel(x, y, grow=0.0):
        return [(x + sx * (pw + grow) * ct - sy * (ph + grow) * st, y + sx * (pw + grow) * st + sy * (ph + grow) * ct)
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    marks = []
    for j in range(-40, 110):
        for i in range(-30, 80):
            u = (i + 0.5 * (j % 2)) * px
            v = j * py
            x = 800 + (u - 800) * ct - (v - 800) * st
            y = 800 + (u - 800) * st + (v - 800) * ct
            if not (-30 < x < 1630 and -30 < y < 1630):
                continue
            seen = [False, False, False]
            for fi, (_, _, _, srcs) in enumerate(fields):
                for k in srcs:
                    if depth(fi, x + offs[k][0], y + offs[k][1]) + rng.normal(0, 13) > 0:
                        seen[k] = True
            marks.append((x, y, seen))

    for x, y, seen in marks:                 # empty sites: a faint lattice
        if not any(seen):
            c.circle(x, y, 1.5, fill=dim)
    for x, y, seen in marks:                 # the official count
        if seen[0] and not all(seen):
            c.poly(panel(x, y), fill=JADE)
    for x, y, seen in marks:                 # the satellite count
        if seen[1] and not all(seen):
            c.poly(panel(x + offs[1][0], y + offs[1][1]), outline=SKY, width=1.9)
    for x, y, seen in marks:                 # the project records
        if seen[2] and not all(seen):
            c.poly(panel(x + offs[2][0], y + offs[2][1]), outline=CREAM, width=1.5)
    for x, y, seen in marks:                 # agreed by all three: the highlight
        if all(seen):
            c.poly(panel(x, y, 1.2), fill=YELLOW)
    return c.im


def art_liquidity(seed):
    """Packed circles: a handful of very large ones among thousands of specks."""
    rng = np.random.default_rng(seed)
    c = Flat(SAPPHIRE)
    big = [(556, 812, 262), (1010, 618, 172), (1088, 1012, 138), (1338, 792, 104),
           (246, 556, 92), (258, 1066, 76)]
    placed = [list(b) for b in big]

    def fits(x, y, r, gap):
        a = np.asarray(placed)
        return bool(np.all(np.hypot(a[:, 0] - x, a[:, 1] - y) >= a[:, 2] + r + gap))

    def scatter(count, rmin, rmax, gap, tries, power=2.0):
        made = 0
        for _ in range(tries):
            if made >= count:
                break
            r = rmin + (rmax - rmin) * rng.random() ** power
            x, y = rng.uniform(-20, 1620, 2)
            if fits(x, y, r, gap):
                placed.append([x, y, r])
                made += 1

    scatter(46, 24, 64, 7, 6000)
    n_mid = len(placed)
    scatter(520, 8, 22, 4.5, 40000)
    n_small = len(placed)
    scatter(5200, 2.2, 7.5, 3.0, 160000, power=1.6)

    pale = mix(SAPPHIRE, SKY, 0.55)
    for i, (x, y, r) in enumerate(placed):
        if i < 3:                                   # the few that carry the market
            c.circle(x, y, r, fill=PEACH)
            rr = r - 13.0
            while rr > 6:
                c.circle(x, y, rr, outline=MUD + (150,), width=1.1)
                rr -= 13.0
            c.circle(x, y, 3.2, fill=MUD)
        elif i < len(big):
            c.circle(x, y, r, outline=PEACH, width=3.0)
            c.circle(x, y, r - 9, outline=PEACH + (120,), width=1.2)
            c.circle(x, y, 2.6, fill=PEACH)
        elif i < n_mid:
            c.circle(x, y, r, outline=SKY, width=1.8)
            if r > 40:
                c.circle(x, y, r - 7, outline=SKY + (110,), width=1.0)
            c.circle(x, y, 1.8, fill=SKY)
        elif i < n_small:
            if rng.random() < 0.5:
                c.circle(x, y, r, outline=CREAM + (215,), width=1.2)
            else:
                c.circle(x, y, r, outline=pale, width=1.2)
        else:
            u = rng.random()
            col = SKY if u < 0.42 else (CREAM if u < 0.60 else pale)
            c.circle(x, y, r, fill=col)
    return c.im


def art_land(seed):
    """A treemap read as a cadastral map: hundreds of parcels, one in yellow."""
    rng = np.random.default_rng(seed)
    c = Flat(INK)
    tints = [CREAM, mix(CREAM, JADE, 0.30), mix(CREAM, SKY, 0.34), mix(CREAM, PEACH, 0.34),
             mix(CREAM, JADE, 0.62), mix(CREAM, SKY, 0.66), mix(CREAM, GREY, 0.30)]
    wts = [0.36, 0.17, 0.15, 0.13, 0.07, 0.06, 0.06]
    leaves = []

    def split(x, y, w, h, depth, hue):
        area = w * h
        p_stop = 0.0 if area > 21000 else 0.20 if area > 8000 else 0.42 if area > 3600 else 0.66
        stop = (area < 1900) or (depth > 3 and rng.random() < p_stop)
        if min(w, h) < 26 or stop:
            leaves.append((x, y, w, h, depth, hue))
            return
        gap = 9.0 if depth == 0 else 6.0 if depth == 1 else 2.6
        if depth == 2:
            hue = int(rng.integers(0, 4))
        r = rng.uniform(0.30, 0.70)
        if (w > h) if abs(w - h) > 0.25 * max(w, h) else (rng.random() < 0.5):
            a = (w - gap) * r
            split(x, y, a, h, depth + 1, hue)
            split(x + a + gap, y, w - gap - a, h, depth + 1, hue)
        else:
            a = (h - gap) * r
            split(x, y, w, a, depth + 1, hue)
            split(x, y + a + gap, w, h - gap - a, depth + 1, hue)

    m = -4.0                                 # bleed: the map runs off every edge
    split(m, m, N - 2 * m, N - 2 * m, 0, 0)

    # the parcel that matters: mid-sized, right of centre, inside the card crop
    def score(lf):
        x, y, w, h = lf[:4]
        cx, cy = x + w / 2, y + h / 2
        return (abs(cx - 1010) / 420.0 + abs(cy - 770) / 300.0 + abs(w * h - 15000) / 5000.0
                + abs(math.log(w / h)) * 0.8 + (5 if not (430 < y and y + h < 1170) else 0))
    star = min(range(len(leaves)), key=lambda i: score(leaves[i]))

    for i, (x, y, w, h, depth, hue) in enumerate(leaves):
        if i == star:
            c.rect(x, y, x + w, y + h, fill=YELLOW)
            continue
        base = [CREAM, tints[1], tints[2], tints[3]][hue]
        col = base if rng.random() < 0.26 else tints[int(rng.choice(len(tints), p=wts))]
        c.rect(x, y, x + w, y + h, fill=col)
        line = mix(col, INK, 0.30)
        v = rng.random()
        if w * h > 1500 and v < 0.30:           # plough lines
            step = rng.uniform(5.5, 8.5)
            if (w < h) if rng.random() < 0.7 else (w >= h):
                t = y + step
                while t < y + h - 2:
                    c.line([(x + 3, t), (x + w - 3, t)], line, 0.9)
                    t += step
            else:
                t = x + step
                while t < x + w - 2:
                    c.line([(t, y + 3), (t, y + h - 3)], line, 0.9)
                    t += step
        elif w * h > 2400 and v < 0.42:         # orchard dots
            step = rng.uniform(9, 12)
            ny, nx = int((h - 8) / step), int((w - 8) / step)
            for a in range(ny + 1):
                for b in range(nx + 1):
                    c.circle(x + (w - nx * step) / 2 + b * step, y + (h - ny * step) / 2 + a * step, 1.5, fill=line)
        elif w * h > 5000 and v < 0.50:         # a parcel cut into strips
            n = int(rng.integers(3, 7))
            for a in range(1, n):
                if w > h:
                    c.line([(x + w * a / n, y), (x + w * a / n, y + h)], INK, 1.3)
                else:
                    c.line([(x, y + h * a / n), (x + w, y + h * a / n)], INK, 1.3)
    return c.im


def voronoi_cells(pts, lo, hi):
    """Voronoi cell of each point, by clipping a box with the bisectors."""
    cells = []
    for i, p in enumerate(pts):
        poly = rect_poly(lo, lo, hi, hi)
        for j, q in enumerate(pts):
            if i == j or abs(q[0] - p[0]) + abs(q[1] - p[1]) > 900:
                continue
            a, b = q[0] - p[0], q[1] - p[1]
            cc = (q[0] ** 2 + q[1] ** 2 - p[0] ** 2 - p[1] ** 2) / 2.0
            poly = clip_poly(poly, a, b, cc)
            if len(poly) < 3:
                break
        cells.append(poly)
    return cells


def art_districts(seed):
    """Districts as cells; in each, a lattice of building blocks (outlined
    squares, sized by built volume) with a light inside (sized by night
    lights). One value per district, as in the dataset."""
    rng = np.random.default_rng(seed)
    bg = (7, 13, 30)
    c = Flat(bg)

    g = 12
    step = 1900.0 / g
    seeds = [(-150 + (i + 0.5) * step + rng.uniform(-0.36, 0.36) * step,
              -150 + (j + 0.5) * step + rng.uniform(-0.36, 0.36) * step) for j in range(g) for i in range(g)]
    cells = voronoi_cells(seeds, -400.0, 2000.0)
    hot = [(520, 770, 205, 1.00), (1130, 905, 165, 0.95), (1010, 510, 120, 0.70), (280, 1090, 105, 0.55),
           (1420, 620, 95, 0.50), (790, 1130, 90, 0.45), (1340, 230, 125, 0.55), (470, 1460, 135, 0.55),
           (170, 190, 115, 0.40), (1470, 1330, 95, 0.40)]
    lights, volume = [], []
    for x, y in seeds:
        f = sum(a * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * sg * sg)) for cx, cy, sg, a in hot)
        f = min(1.0, f)
        lights.append(min(1.0, max(0.0, f * rng.uniform(0.75, 1.15) + rng.uniform(-0.03, 0.05))))
        volume.append(min(1.0, max(0.0, f ** 0.75 * rng.uniform(0.7, 1.2) + rng.uniform(0.0, 0.10))))

    sa = np.asarray(seeds)
    pitch = 29.0
    glow = Image.new("RGB", (W, W), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    border = mix(bg, SKY, 0.34)
    for cell in cells:
        if len(cell) > 2:
            c.poly(cell, outline=border, width=1.3)
    lo, mid_c, hi_c = (104, 84, 10), YELLOW, (255, 246, 200)
    n = int(1600 / pitch) + 2
    for j in range(n):
        for i in range(n):
            x = (i + 0.5) * pitch - 6
            y = (j + 0.5) * pitch - 6
            k = int(np.argmin((sa[:, 0] - x) ** 2 + (sa[:, 1] - y) ** 2))
            L, V = lights[k], volume[k]
            s = 3.0 + 9.2 * V                      # half side of the block
            a = int(60 + 150 * V)
            c.rect(x - s, y - s, x + s, y + s, outline=mix(bg, SKY, 0.25 + 0.6 * V), width=1.0 + 0.5 * V)
            r = 1.1 + 8.6 * L ** 1.15
            col = mix(lo, mid_c, min(1.0, L / 0.55)) if L < 0.55 else mix(mid_c, hi_c, (L - 0.55) / 0.45)
            if L < 0.08:
                col = mix(bg, lo, 0.45 + L * 5)
            c.circle(x, y, r, fill=col)
            if L > 0.22:
                rr = r * SS * 1.25
                gd.ellipse((x * SS - rr, y * SS - rr, x * SS + rr, y * SS + rr), fill=mix((0, 0, 0), YELLOW, L))
    small = glow.resize((W // 4, W // 4), Image.BILINEAR)
    g1 = small.filter(ImageFilter.GaussianBlur(9)).resize((W, W), Image.BICUBIC)
    g2 = small.filter(ImageFilter.GaussianBlur(30)).resize((W, W), Image.BICUBIC)
    out = ImageChops.screen(c.im, ImageEnhance.Brightness(g1).enhance(0.62))
    out = ImageChops.screen(out, ImageEnhance.Brightness(g2).enhance(0.62))
    return out


def art_drugs(seed):
    """Paired timelines. Every row is an order: the outline is the plan, the
    solid bar what was spent. The upper state keeps to plan; the lower one
    runs early, late, over and under, and the overruns are in peach."""
    rng = np.random.default_rng(seed)
    c = Flat(CREAM)
    pitch = 31.0
    hh, bh = 9.0, 4.6                    # half heights: plan outline, actual bar
    x0, x1 = 70.0, 1530.0

    def rows(y_first, count, tight, colour):
        for i in range(count):
            y = y_first + i * pitch
            plan = []
            x = x0 + rng.uniform(0, 90)
            while x < x1 - 70:
                ln = min(x1 - x, rng.uniform(70, 330))
                plan.append((x, x + ln))
                x += ln + rng.uniform(30, 110)
            for n, (a, b) in enumerate(plan):
                lo = plan[n - 1][1] + 7 if n else x0 - 30
                hi = plan[n + 1][0] - 7 if n + 1 < len(plan) else x1 + 30
                c.rect(a, y - hh, b, y + hh, outline=INK, width=1.4)
                if tight:
                    sa, sb = a + rng.uniform(3, 5), b - abs(rng.normal(0, 7)) - 3
                    c.rect(sa, y - bh, sb, y + bh, fill=colour)
                    continue
                if rng.random() < 0.10:
                    continue                              # planned, never bought
                sa = a + rng.normal(18, 46)
                sb = b + rng.normal(10, 62)
                if rng.random() < 0.22:
                    sb = sa + (sb - sa) * rng.uniform(0.25, 0.6)
                sa, sb = max(lo, sa), min(hi, sb)
                if sb - sa < 8:
                    continue
                ia, ib = max(sa, a + 3), min(sb, b - 3)
                if ib > ia:
                    c.rect(ia, y - bh, ib, y + bh, fill=colour)
                if sa < a - 2:
                    c.rect(sa, y - bh, a - 2.5, y + bh, fill=PEACH)
                if sb > b + 2:
                    c.rect(b + 2.5, y - bh, sb, y + bh, fill=PEACH)

    rows(40.0, 24, True, JADE)
    rows(40.0 + 25 * pitch + 14, 25, False, SAPPHIRE)
    yg = 40.0 + 24 * pitch + (pitch + 14) / 2 - pitch / 2
    c.line([(x0, yg), (x1, yg)], INK, 1.2)
    return c.im


def art_hansalpur(seed):
    """Radial bars: the light gained around the plant, band by band. Four
    rings of thin bars radiate from the plant at the centre; they are long
    and dense close in and fade with distance, and the innermost ring is
    the one highlight."""
    rng = np.random.default_rng(seed)
    c = Flat(MUD)
    cx, cy = 800.0, 800.0

    def profile(n, lobes):
        """A smooth, irregular profile round the circle, between 0 and 1."""
        t = np.arange(n) / n * TAU
        v = np.zeros(n)
        for k in lobes:
            v += rng.uniform(0.5, 1.0) / k * np.sin(k * t + rng.uniform(0, TAU))
        v = (v - v.min()) / (v.max() - v.min())
        return t, v

    # (inner radius, longest bar, number of bars, width, colour, alpha, lobes, jitter)
    rings = [
        # the first three rings end inside 450px of the centre: whole in the 16:9 card
        (58, 92, 84, 5.0, YELLOW, 255, (1, 2, 3, 5), 0.22),
        (178, 118, 132, 3.5, PEACH, 255, (1, 2, 4, 7), 0.30),
        (322, 122, 190, 2.6, CREAM, 215, (1, 3, 5, 9), 0.38),
        (486, 112, 256, 1.8, CREAM, 118, (2, 3, 7, 11), 0.46),
        (646, 84, 322, 1.3, CREAM, 62, (2, 5, 9, 13), 0.55),
    ]
    # more light towards one side, as along a road out of the plant
    lean = rng.uniform(0, TAU)
    for r0, longest, n, wd, col, alpha, lobes, jit in rings:
        t, v = profile(n, lobes)
        for a, h in zip(t, v):
            pull = 0.5 + 0.5 * math.cos(a - lean)
            ln = longest * (0.16 + 0.84 * (0.72 * h + 0.28 * pull)) * (1 - jit * rng.random())
            x0, y0 = cx + r0 * math.cos(a), cy + r0 * math.sin(a)
            x1, y1 = cx + (r0 + ln) * math.cos(a), cy + (r0 + ln) * math.sin(a)
            c.line([(x0, y0), (x1, y1)], fill=col + (alpha,), width=wd)
        # the band's inner edge, as a fine dashed circle
        dashes = int(TAU * r0 / 15)
        for k in range(dashes):
            a0 = k / dashes * TAU
            a1 = a0 + 0.48 * TAU / dashes
            c.line(arc_pts(cx, cy, r0 - 9, math.degrees(a0), math.degrees(a1), step=2.0),
                   fill=CREAM + (70,), width=1.1)
    # the plant
    c.circle(cx, cy, 30, fill=YELLOW)
    c.circle(cx, cy, 41, outline=YELLOW + (150,), width=1.6)
    return c.im


# --------------------------------------------------------------------------
# registry and output
# --------------------------------------------------------------------------
ARTICLES = [
    # (folder under posts/, style, seed, draw function), newest first
    ("2026/12/renewable-energy-capacity-india", "A", 1202, art_renewable),
    ("2026/12/platform-capabilities-demonstration", "B", 1201, codex_platform),
    ("2026/11/let-there-be-light-hansalpur", "A", 1123, art_hansalpur),
    ("2026/11/who-owns-frontier-technologies", "B", 1121, codex_frontier),
    ("2026/11/concentration-in-market-liquidity-of", "A", 1120, art_liquidity),
    ("2026/11/financing-public-parks-indian-cities", "B", 1118, codex_parks),
    ("2026/11/saul-kriger-wilson-origins-of-land", "A", 1111, art_land),
    ("2026/11/how-courts-choose-arbitrators", "B", 1103, codex_arbitrators),
    ("2026/10/a-district-level-dataset-of-building", "A", 1022, art_districts),
    ("2026/10/better-public-procurement-for-it-in", "B", 1021, codex_it_procurement),
    ("2026/10/spending-as-planned-efficiency-of-drug", "A", 1020, art_drugs),
]


def write(master, folder, out=None):
    assert master.size == (N, N)
    card = master.crop(CROP)
    if out is None:
        dst = POSTS / folder
        sq, th = dst / "thumbnail-square.png", dst / "thumbnail.png"
    else:
        out = pathlib.Path(out)
        out.mkdir(parents=True, exist_ok=True)
        name = folder.rsplit("/", 1)[-1]
        sq, th = out / f"{name}-square.png", out / f"{name}.png"
    master.save(sq, optimize=True)
    card.save(th, optimize=True)
    return sq, th


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="draw only the articles whose folder contains this text")
    ap.add_argument("--out", help="write previews to this directory instead of the article folders")
    args = ap.parse_args()
    for folder, style, seed, fn in ARTICLES:
        if args.only and args.only not in folder:
            continue
        master = fn(seed)
        if master.size != (N, N):
            master = finish(master)
        sq, th = write(master, folder, args.out)
        print(f"{style}  {folder}  ->  {sq.name} {sq.stat().st_size // 1024} KB, "
              f"{th.name} {th.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

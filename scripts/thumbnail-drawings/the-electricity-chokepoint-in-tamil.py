"""The electricity chokepoint in Tamil Nadu public finance (2024-02-26)

Shows: Tamil Nadu and its real high-voltage grid, filled from the south like a gauge. The filled part
of its area is the state's debt in 2028 as a share of its economy: black with a complete reform of
electricity, black and yellow without. A stack of twelve coins says the same.
Yellow: what electricity reform would take off the debt: 11.06 points of the state's economy, and three
of the twelve coins.
Finding: "A complete electricity sector reform versus business-as-usual translates into an FY 2028
outcome for the debt/GSDP ratio of 32.47% vs. 43.53%."

True to scale: the black area is 32.47% of the state's area in the picture, and the black and yellow
together 43.53%. The bands say nothing about the places they cover. Rounded: twelve coins to nine stands
for 43.53 to 32.47. The grid is as mapped in OpenStreetMap in December 2026 and may not hold every line;
a few loose scraps are left out and the lines are slightly smoothed.
Sri Lanka is left out, because it is not part of the story. No national border is drawn.

Picture from: power lines of 230 kV and above, OpenStreetMap contributors, through the Overpass API,
ODbL, https://www.openstreetmap.org/copyright; outline of Tamil Nadu from Natural Earth, public domain,
https://www.naturalearthdata.com/; coast from Terrain Tiles on AWS (Mapzen), built mostly from NASA SRTM,
open data, https://registry.opendata.aws/terrain-tiles/
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2024/02/the-electricity-chokepoint-in-tamil"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Tamil Nadu and its high-voltage grid. Power lines: OpenStreetMap contributors. Outline: Natural Earth. "
          "Coast: Mapzen terrain tiles, from NASA SRTM and other open data.")
ALT = ("A map of Tamil Nadu with its high-voltage power lines, filled from the south in black and then a yellow band, "
       "beside a pylon and a stack of twelve coins, the top three yellow.")
WORK = thumblib.CACHE / "the-electricity-chokepoint-in-tamil"
WITH, WITHOUT = .3247, .4353                 # debt to state output in FY 2028, with and without reform


def coin(b, x, y, w, k, h=2.0):
    """One coin seen from the side: a flat band with its corners cut."""
    b.box(x + .4, y, w - .8, h, k); b.box(x, y + .35, w, h - .7, k)


def pylon(b, cx, top, s=1.0, k="m"):
    """A lattice tower, s = 1 is 34 cells tall."""
    X = lambda x: cx + x * s
    Y = lambda y: top + y * s
    L = lambda pts, w=.9: b.line([(X(x), Y(y)) for x, y in pts], w * s, k)
    L([(-1.6, 9), (0, 0), (1.6, 9)])
    L([(-1.6, 9), (-2.2, 18), (-7, 34)], 1.1); L([(1.6, 9), (2.2, 18), (7, 34)], 1.1)
    for y, w in ((5, 6.5), (10.5, 9), (16, 7.5)):
        L([(-w, y + 1.6), (0, y - .6), (w, y + 1.6)], .9)
        L([(-w, y + 1.6), (w, y + 1.6)], .9)
        for q in (-w, w):
            b.box(X(q) - .45 * s, Y(y + 1.6), .9 * s, 2.4 * s, k)
    for (a, c), (d, e) in (((-1.9, 13), (2.2, 18)), ((1.9, 13), (-2.2, 18)), ((-2.2, 18), (4.2, 24.6)), ((2.2, 18), (-4.2, 24.6)),
                           ((-4.2, 24.6), (7, 34)), ((4.2, 24.6), (-7, 34))):
        L([(a, c), (d, e)], .6)
    L([(-4.2, 24.6), (4.2, 24.6)], .7)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p, c = b.p, thumblib.U * thumblib.SS
    W, H = b.w * thumblib.SS, b.h * thumblib.SS
    box = thumblib._window(78.3, 10.85, 640, "square")
    v = thumblib.powerlines(*box, "square", WORK, 230)
    ring = max(thumblib.outline("Tamil Nadu", WORK), key=len)
    if shape == "square":
        t = thumblib.terrain(78.3, 10.85, box[2] - box[0], "square", WORK)
        to, f, thick = v.to, 1.0, (13, 8)
    else:                                    # more of the south around the state
        t = thumblib.terrain(78.75, 10.82, 10.7, "wide", WORK)
        to, f, thick = t.to, .547, (9, 6)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(x * c, y * c) for x, y in (to(*q) for q in ring)], fill=255)
    m = np.asarray(m) > 127
    rows = m.sum(1)[::-1].cumsum() / m.sum()                    # the share of the state south of each row
    lo, hi = (H - int(np.searchsorted(rows, s)) for s in (WITH, WITHOUT))
    land = thumblib.soft((b.fit(t.el) > 1).astype(np.float32), 5) > .5
    base = np.zeros((H, W, 3), np.uint8); base[:] = p["g"]
    base[land] = thumblib.mix(p["g"], p["q"], .75)
    yy = np.arange(H)[:, None] * np.ones((1, W))
    base[m] = p["s"]
    base[m & (yy >= hi)] = p["y"]
    base[m & (yy >= lo)] = p["m"]
    # the real grid, ink on the pale and yellow parts, paper on the black part
    li = Image.new("L", (W, H), 0); d = ImageDraw.Draw(li)
    for kv, q in v.lines:
        q = [to(*z) for z in q]
        if max(max(x for x, _ in q) - min(x for x, _ in q), max(y for _, y in q) - min(y for _, y in q)) < 1.2 * f:
            continue                                            # loose scraps
        keep = [q[0]]
        for z in q[1:-1]:                                       # fewer points, so the line runs smooth
            if math.dist(z, keep[-1]) > .7 * f and math.dist(z, q[-1]) > .5 * f:
                keep.append(z)
        q = [(x * c, y * c) for x, y in keep + [q[-1]]]
        w = thick[0] if kv >= 400 else thick[1]
        d.line(q, fill=255, width=w)
        for x, y in q:
            d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
    li = np.asarray(li) > 127
    base[li & m & (yy < lo)] = p["m"]
    base[li & m & (yy >= lo)] = p["s"]
    ys, xs = np.mgrid[0:H, 0:W] / c                             # Sri Lanka goes: the sea stays plain for the coins
    if shape == "square":
        base[(~m) & (ys > 40) & (xs > 45.5)] = p["g"]
    else:
        lanka = [to(*q) for q in ((79.55, 10.1), (79.55, 9.2), (79.0, 9.05), (79.0, 5.0), (90, 5.0), (90, 10.1))]
        cut = Image.new("L", (W, H), 0)
        ImageDraw.Draw(cut).polygon([(x * c, y * c) for x, y in lanka], fill=255)
        base[(~m) & (np.asarray(cut) > 127)] = p["g"]
    b.ground(base)
    if shape == "square":
        pylon(b, 10.5, 4.5, .5)
        x, foot, step, w, h = 49.5, 58.4, 1.6, 10.5, 1.25
    else:
        pylon(b, 8.6, 6.6, .66)
        x, foot, step, w, h = 46.5, 30.2, 2.35, 14, 1.85
    for i in range(12):
        coin(b, x, foot - i * step, w, "y" if i >= 9 else "m", h)
    return b.image()

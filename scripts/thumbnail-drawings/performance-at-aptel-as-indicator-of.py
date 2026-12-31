"""Assessing regulatory capability in Tamil Nadu electricity regulation: Evidence from appeals
(2024-04-26)

Shows: Tamil Nadu with its real high-voltage grid, a gavel, and 25 orders of the state's electricity
regulator that were taken to appeal.
Yellow: 13 of the 25 orders, the 52% in which the regulator did not hold its ground.
Finding: "We find that TNERC failed to hold its ground in 52% of appeals." The appeals are those
decided between 2013 and 2023.

The 25 sheets are a share, not the number of appeals. The grid is as mapped in OpenStreetMap in
December 2026, not as it was in 2013 to 2023, and it may not hold every line. A few loose scraps of
line are left out and the lines are slightly smoothed.

Picture from: power lines of 230 kV and above, OpenStreetMap contributors, through the Overpass API,
ODbL, https://www.openstreetmap.org/copyright; outline of Tamil Nadu from Natural Earth, public
domain, https://www.naturalearthdata.com/
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2024/04/performance-at-aptel-as-indicator-of"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Tamil Nadu and its high-voltage grid. Power lines: OpenStreetMap contributors. Outline: Natural Earth."
ALT = ("A map of Tamil Nadu with its high-voltage power lines, a gavel, and twenty-five small order sheets, "
       "thirteen of them yellow.")
WORK = thumblib.CACHE / "performance-at-aptel-as-indicator-of"


def gavel(b, cx, cy, s, deg, k="m", band="g"):
    """A gavel about the centre of its head: head 18 x 10, handle 26 long, turned by deg."""
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def r(x, y, w, h, k):
        b.poly([(cx + (u * c - v * n) * s, cy + (u * n + v * c) * s) for u, v in ((x, y), (x + w, y), (x + w, y + h), (x, y + h))], k)
    r(-1.4, 4, 2.8, 25, k); r(-2, 21, 4, 9, k)
    r(-6, -4, 12, 8, k)
    for x in (-9, 6.8):
        r(x, -5, 2.2, 10, k)
    r(-6, -1.6, 12, .9, band); r(-6, .9, 12, .9, band)


def sheet(b, x, y, w, k, ink):
    h = w * 1.25
    b.box(x, y, w, h, k)
    for i, q in enumerate((.6, .4, .6)):
        b.box(x + w * .2, y + h * (.2 + .24 * i), w * q, h * .1, ink)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    if shape == "square":
        zoom, dx, dy, thick = .97, -5.6, .6, (13, 8)
        x0, y0, side, px, py = 40, 38.4, 3.4, 4.5, 5
        hammer = (8.2, 8.6, .5, -45)
    else:
        zoom, dx, dy, thick = .55, 10.7, .1, (9, 6)
        x0, y0, side, px, py = 42.4, 4.8, 3.3, 4.2, 5.5
        hammer = (7.4, 8.2, .6, -45)
    # one window of the Earth for both shapes, 640 km a side; each shape places it on its own board
    v = thumblib.powerlines(*thumblib._window(78.3, 10.85, 640, "square"), "square", WORK, 230)
    T = lambda q: ((lambda x, y: (x * zoom + dx, y * zoom + dy))(*v.to(*q)))
    size, c = (b.w * thumblib.SS, b.h * thumblib.SS), thumblib.U * thumblib.SS
    ring = max(thumblib.outline("Tamil Nadu", WORK), key=len)
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([(x * c, y * c) for x, y in map(T, ring)], fill=255)
    m = np.asarray(m) > 127
    li = Image.new("L", size, 0); d = ImageDraw.Draw(li)
    f = zoom / .97                                              # the smaller map drops the same points
    for kv, q in v.lines:
        q = [T(z) for z in q]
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
    base = np.zeros((size[1], size[0], 3), np.uint8); base[:] = p["g"]
    base[m] = p["s"]
    base[m & (np.asarray(li) > 127)] = p["m"]
    b.ground(base)
    for i in range(25):
        yel = i >= 12
        sheet(b, x0 + (i % 5) * px, y0 + (i // 5) * py, side, "y" if yel else "m", "m" if yel else "g")
    gavel(b, *hammer, "m", "g")
    return b.image()

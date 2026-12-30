"""Thumbnail for "Saul Kriger Wilson: The Origins of Land Finance: a review" (2026-11-11).

Shows: the real city blocks of the planned centre of Futian, Shenzhen, between their real streets.
A quarter of the ground in the blocks is black, the land money that came in.

Yellow: the other three quarters, the land money that was owed and not collected. The article:
"Wilson reports that Shenzhen collected only 25 per cent of contracted land revenue in 1995."
The share is by area of the coloured blocks, not by their number. The blocks are whole, so the
black share comes out near a quarter, not exactly a quarter (blocks() gives the figure).

The real picture: roads, water and parks from OpenStreetMap (ODbL), https://www.openstreetmap.org/copyright

Illustrative: which blocks are black and which yellow. The article gives one share for the whole
city and says nothing about any block or district. The streets are today's, not those of 1995.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/11/saul-kriger-wilson-origins-of-land"
PAPER = "blush"
KIND = "real picture"
CREDIT = "City blocks of Futian, Shenzhen. Map data: OpenStreetMap contributors."
ALT = "A street map of central Shenzhen with its city blocks filled in, about a quarter of their area in black and the rest in yellow."

WORK = tl.CACHE / "saul-kriger-wilson-origins-of-land"
LON, LAT, KM = 114.0537, 22.5415, 4.1             # the square's window
WIDE_KM, WIDE_LAT = 4.7, 22.5402                  # the wide one shows more of the city to each side
ROADS = {"motorway": .9, "trunk": .9, "primary": .8, "secondary": .6, "tertiary": .45}


def window(shape, lat, km):
    v = tl.streets(114.055, 22.54, 9, "square", WORK)
    v.box, v.shape = tl._window(LON, lat, km, shape), shape
    return v


def blocks():
    """The blocks between the roads, found on the square's window at 1600 x 1600: (mask, colour) for each, and the black share."""
    v = window("square", LAT, KM)
    m = Image.new("L", (1600, 1600), 255)
    d = ImageDraw.Draw(m)
    for k, l in v.roads:
        if k in ROADS:
            d.line([tuple(25 * z for z in v.to(*q)) for q in l], fill=0, width=round(25 * ROADS[k]) + 14, joint="curve")
    found, lab = [], 1
    for y in range(200, 1400, 12):
        for x in range(330, 1250, 12):
            if m.getpixel((x, y)) == 255:
                ImageDraw.floodfill(m, (x, y), lab)
                now = np.asarray(m) == lab
                ys, xs = np.nonzero(now)
                if xs.min() > 420 and xs.max() < 1235 and ys.min() > 300 and ys.max() < 1240 and len(xs) > 1500:
                    found.append((ys.mean(), xs.mean(), len(xs), now))
                lab += 1
    total, paid, out = sum(t[2] for t in found), 0, []
    for _, _, area, now in sorted(found, key=lambda t: (round(t[1] / 150) * 7 + round(t[0] / 80) * 3) % 5):
        k = "m" if paid + area <= total * .262 else "y"
        paid += area if k == "m" else 0
        out.append((now, k))
    return out, paid / total


def draw(shape):
    b = tl.Board(shape, PAPER)
    found, _ = blocks()
    v, k = (window(shape, LAT, KM), 1) if shape == "square" else (window(shape, WIDE_LAT, WIDE_KM), KM / WIDE_KM)
    for r in v.parks:
        b.poly([v.to(*q) for q in r], "q")
    for r in v.water:
        b.poly([v.to(*q) for q in r], "s")
    for kind, l in v.roads:
        if kind in ROADS:
            b.line([v.to(*q) for q in l], ROADS[kind] * k, "s")
    base = np.array(b.im)
    # where the square's window falls in this one, in pixels of the double-size drawing
    west, south, east, north = tl._window(LON, LAT, KM, "square")
    (x0, y0), (x1, y1) = ((z * 50 for z in v.to(*q)) for q in ((west, north), (east, south)))
    sx, sy = 1600 / (x1 - x0), 1600 / (y1 - y0)
    for now, colour in found:
        m = Image.fromarray(now).convert("L").transform(b.im.size, Image.AFFINE, (sx, 0, -x0 * sx, 0, sy, -y0 * sy), Image.NEAREST)
        base[np.asarray(m) > 0] = b.p[colour]
    b.ground(base)
    return b.image()

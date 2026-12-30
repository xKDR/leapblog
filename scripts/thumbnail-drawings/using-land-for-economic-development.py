"""Using land for economic development: the main roads of a new city, laid over land pooled from its owners.

Shows     Amaravati, Andhra Pradesh, from a satellite. The Krishna river is black, the farmland quiet, and the new
          city's main roads run across it.
Yellow    The main roads: land the owners gave up, and what makes the rest of it worth more.
Finding   "Land pooling, town-planning and land-readjustment schemes can reorganise plots, reserve land for public
          purposes and return serviced land to owners. They can reduce the state's immediate cash requirement". The
          article names the place: "land-pooling schemes in Amravati, Delhi, Chennai and Guwahati".
Picture   Sentinel-2, Copernicus, 10 December 2026; free to use and change. The wide picture uses a larger part of
          the same picture, 16 km across.
Checked   The traced roads were laid over the satellite picture and over OpenStreetMap: the grid falls on roads
          visible in the picture, and the roads OpenStreetMap also has agree to within about 200 m.
Approximate: the roads were traced by hand, main roads only, and the river bank is partly traced. That each of these
          roads stands on pooled land was not checked against the pooling records. In the wide picture the
          road bridge over the river is left out, as it is not pooled land.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/08/using-land-for-economic-development"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Main road grid of Amaravati, Andhra Pradesh, traced from a satellite picture. "
          "Contains modified Copernicus Sentinel data 2026.")
ALT = "Map of Amaravati from above, with the Krishna river in black and the new city's main road grid in yellow across farmland."
WORK = tl.CACHE / "using-land-for-economic-development"

# Traced on a 900 px copy of the square's part of the picture. at() turns these into the picture's own pixels.
BANK = [(0, 0), (690, 0), (720, 45), (790, 110), (870, 205), (900, 235), (900, 460), (840, 390), (805, 325), (790, 285),
        (740, 228), (650, 200), (610, 175), (600, 152), (520, 138), (400, 148), (330, 140), (240, 135), (180, 110), (90, 68), (0, 58)]
DOWN = ((44, 284, 771), (140, 199, 771), (205, 284, 771), (291, 160, 771), (367, 199, 771), (446, 160, 837), (520, 460, 900),
        (600, 505, 900), (678, 545, 900), (757, 585, 900), (836, 610, 900))
ACROSS = ((199, 140, 446), (284, 0, 446), (363, 0, 446), (441, 0, 446), (521, 0, 600), (600, 0, 600), (678, 0, 900),
          (771, 0, 900), (837, 446, 900))
SLANT = ([(446, 284), (600, 360), (750, 425), (893, 490)],
         [(446, 441), (520, 460), (600, 505), (678, 545), (757, 585), (836, 625)],
         [(690, 315), (628, 440), (600, 505)],
         [(900, 455), (870, 530), (836, 610)])


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    at = lambda x, y: (40 + x * 4 / 3, 200 + y * 4 / 3)
    lines = [[at(x, y0), at(x, y1)] for x, y0, y1 in DOWN] + [[at(x0, y), at(x1, y)] for y, x0, x1 in ACROSS] \
        + [[at(*q) for q in run] for run in SLANT]
    bank = [at(*q) for q in BANK]
    if shape == "square":
        left, top, wide, high = 40, 200, 1200, 1200                 # 12 km across
    else:
        left, top, wide, high = 20, 265, 1580, 1580 * 9 / 16        # 16 km across
        lines = [[(20 if x == 40 else x, y) for x, y in run] for run in lines]
        lines = [[(1260 if (x, round(y)) == (1240, 1104) else x, y) for x, y in run] for run in lines]
        lines += [[at(893, 490), (1310, 925)], [(1310, 925), (1262, 1010), (1260, 1400)]]    # the grid's eastern side
        bank = [(0, 200), (960, 200), (1000, 260), (1093, 347), (1200, 473), (1240, 513), (1400, 600), (1530, 650),
                (1600, 700), (1600, 1005), (1480, 1005), (1400, 985), (1310, 900)] + bank[6:-1] + [(40, 277), (0, 270)]
    size = (b.w * tl.SS, b.h * tl.SS)
    z = size[0] / wide
    im = tl.satellite(80.51, 16.525, 8, WORK, "2025-12-30", "2026-12-30")
    im = im.resize(size, Image.LANCZOS, box=(left, top, left + wide, top + high))
    k = 1 if shape == "square" else .76
    a = np.asarray(im, np.float32) / 255
    base = tl.poster(tl.soft(tl.lum(im), 13 * k), [0.25, 0.46], [tl.mix(p["q"], p["s"], .6), p["q"], p["g"]])
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([((x - left) * z, (y - top) * z) for x, y in bank], fill=255)
    base[(np.asarray(m) > 0) & (tl.soft(np.clip(a[..., 1] - a[..., 0] + .5, 0, 1), 12 * k) > .545)] = p["m"]
    b.ground(tl.clean(base, 13))
    for run in lines:
        b.line([((x - left) * 64 / wide, (y - top) * 64 / wide) for x, y in run], .5, "y")
    return b.image()

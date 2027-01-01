"""Thumbnail for "Rethinking urban land records: A case study of Mumbai" (2018-11-01).

Shows: a real map of Bombay printed in 1895, with a large place pin that carries a question mark.

Yellow: the pin. The finding: "A person looking at a PRC has no way of knowing where the parcel of land is
in fact situated." (PRC: the property record card.)

The real picture: "The Times of India Map of Bombay", 1895, public domain, Wikimedia Commons (scan by
Geographicus).
https://commons.wikimedia.org/wiki/File:1895_Times_of_India_Map_of_Bombay,_India_-_Geographicus_-_Bombay-times-1895.jpg

Illustrative: the pin marks no real plot. The map shows only the island city, while half of the cards
studied are from the suburbs. The land is flattened to one tone and only the dark printing is kept; the
wide picture shows more of the sea and the shore on both sides.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/11/rethinking-urban-land-records-case"
PAPER = "sage"
KIND = "real picture"
CREDIT = "The Times of India map of Bombay, 1895, public domain, via Wikimedia Commons, changed."
ALT = "An old map of Bombay with a large yellow place pin that carries a question mark."

WORK = tl.CACHE / "rethinking-urban-land-records-case"
S = tl.U * tl.SS

MAP = "File:1895 Times of India Map of Bombay, India - Geographicus - Bombay-times-1895.jpg"
QUESTION = ["01110", "10001", "00001", "00110", "00100", "00000", "00100"]

# window of the map (units of a copy 1100 wide), the small land mask and points of it that are water,
# the pin: middle, height of its round head's middle, radius, height of its point, size against the square's
LAYOUT = {"square": ((110, 690, 830, 1410), (800, 800), ((5, 400), (790, 400), (497, 436)), 31.5, 15.5, 9.6, 35, 1),
          "wide": ((-90, 660, 870, 1200), (800, 450), ((5, 5), (5, 225), (5, 445), (795, 5), (795, 225), (795, 445), (539, 352)), 36, 11.6, 7.5, 26.8, .78)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    window, little, water, cx, cy, r, tip, u = LAYOUT[shape]
    k = 4151 / 1100
    im = tl.commons(MAP, WORK, None).convert("RGB")
    im = im.crop(tuple(round(v * k) for v in window)).resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    red = tl.soft(a[..., 0] - a[..., 2], 9)                     # the land is printed in red, the parks in green
    green = tl.soft(a[..., 1] - a[..., 2], 9)
    land = (red > .17) | (green > .2)
    small = Image.fromarray((land * 255).astype(np.uint8)).resize(little, Image.BOX).point(lambda v: 255 if v > 127 else 0)
    small = small.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(13))       # close the holes that ink leaves
    small = small.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))         # and drop the scraps in the sea
    sea = small.convert("L")
    for spot in water:                                          # the sea and the closed dock stay water
        if sea.getpixel(spot) == 0:
            ImageDraw.floodfill(sea, spot, 90)
    small = sea.point(lambda v: 0 if v == 90 else 255)
    land = np.asarray(small.resize(im.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))) > 127
    base = np.where(land[..., None], np.array(b.p["s"]), np.array(b.p["g"])).astype(np.uint8)
    fine = tl.soft(g, 1.5)
    ink = ((fine < .36) | (fine < tl.soft(g, 22) - .13)) & land
    ink = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127
    base[ink] = b.p["m"]
    b.ground(base)
    for grow, c in ((1, "g"), (0, "m"), (-1.2, "y")):
        R, T = r + grow * u, tip + grow * 1.9 * u
        b.dot(cx, cy, R, c)
        sn = R / (T - cy); cs = (1 - sn * sn) ** .5
        b.poly([(cx - R * cs, cy + R * sn), (cx + R * cs, cy + R * sn), (cx, T)], c)
    for j, row in enumerate(QUESTION):
        for i, v in enumerate(row):
            if v == "1":
                b.box(cx - 4.25 * u + i * 1.7 * u, cy - 5.95 * u + j * 1.7 * u, 1.7 * u, 1.7 * u, "m")
    return b.image()

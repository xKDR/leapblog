"""Thumbnail for "Protecting retail investors' interest in the bond market" (2017-02-27).

Shows: an old interest coupon, the slip a bondholder cut from a bond to be paid. The places that say how much
interest the bond pays are covered by yellow squares. Under it is a row of fifteen squares, three of them yellow.

Yellow: the return that is hidden, and the three people of fifteen who found it.

Finding: in a small survey, people were handed the offer document of a bond issue and asked to find the basic
facts in it. For "What is the yield for maximum tenure NCD?" the table gives 20% correct. The article: "Even
locating basic information like yield and tenure is not easy." Twenty per cent of fifteen people is three.

The real picture: coupon of a bond of 1000 guilders of the Batavian Republic at two and a half per cent, 1810,
signed J.N. Bosch, public domain, Wikimedia Commons. Recoloured, and its interest covered by us.
https://commons.wikimedia.org/wiki/File:Coupon_van_een_obligatie_van_f_1000,-_met_interest_van_2,5_%25,_objectnr_16280_cropped.jpg

Illustrative: the survey used an Indian offer document of our own time, not this coupon. On the real coupon the
interest is plain to read.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/02/protecting-retail-investors-interest-in"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Coupon of a bond of 1000 guilders, signed J.N. Bosch, 1810, public domain, via Wikimedia Commons, changed.")
ALT = ("An old printed interest coupon with the amount of interest covered by yellow squares. Under it is a row of fifteen "
       "squares, three yellow and twelve black.")

WORK = tl.CACHE / "protecting-retail-investors-interest-in"
S = tl.U * tl.SS
NAME = "Coupon van een obligatie van f 1000,- met interest van 2,5 %, objectnr 16280 cropped.jpg"
PART = (16, 20, 1266, 672)                                       # the slip inside its torn edge, on a copy 1280 wide


def picture():
    f = next(iter((WORK / "sources").glob("*16280*")), None)
    return Image.open(f).convert("RGB") if f else tl.commons("File:" + NAME, WORK, 1280)


def coupon(b, x, y, w):
    """The coupon, w cells wide, with its interest covered. Returns its height in cells."""
    im = picture()
    q = im.size[0] / 1280
    k = w / (PART[2] - PART[0])
    h = (PART[3] - PART[1]) * k
    size = (round(w * S), round(h * S))
    im = im.crop([round(v * q) for v in PART]).resize(size, Image.LANCZOS)
    g = tl.lum(im)
    g = g / np.maximum(tl.soft(g, .9 * S), .2)                   # the ink against the paper round it: stains go
    g = tl.soft(g, 2)
    p = b.p
    arr = tl.poster(g, (.74, .87), (p["m"], tl.mix(p["m"], p["s"], .5), p["g"]))
    b.box(x + .9, y + .9, w, h, "s")
    b.im.paste(Image.fromarray(arr), (round(x * S), round(y * S)))
    b.frame(x, y, w, h, "m", .35)
    c = w / 54                                                   # the covered places, in squares of c cells
    for u0, v0, u1, v1 in ((822, 92, 1160, 168), (408, 280, 1062, 344)):
        nx, ny = round((u1 - u0) * k / (1.1 * c)), max(2, round((v1 - v0) * k / (1.1 * c)))
        sx, sy = (u1 - u0) * k / nx, (v1 - v0) * k / ny
        for i in range(nx):
            for j in range(ny):
                px, py = x + (u0 - PART[0]) * k + i * sx, y + (v0 - PART[1]) * k + j * sy
                b.box(px, py, sx + .03, sy + .03, "y")
        for i, j in ((-1, 1), (nx, 0), (2, -1), (nx - 3, ny)):   # a few loose squares at the edge
            b.box(x + (u0 - PART[0]) * k + i * sx, y + (v0 - PART[1]) * k + j * sy, sx + .03, sy + .03, "y")
    return h


def people(b, x, y, w, z):
    """Fifteen squares of z cells across w, the first three yellow."""
    for i in range(15):
        b.box(x + i * (w - z) / 14, y, z, z, "y" if i < 3 else "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        h = coupon(b, 4, 13, 55.5)
        people(b, 4, 13 + h + 5.5, 56, 2.6)
    else:
        h = coupon(b, 11, 3.2, 42)
        people(b, 11, 3.2 + h + 3.6, 42.5, 2)
    return b.image()

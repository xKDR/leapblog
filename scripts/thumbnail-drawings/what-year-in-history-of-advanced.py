"""What year in the history of an advanced economy is like India today? (25 August 2021).

Shows   A real Ford Model T, and under it eleven squares, one for each decade from 1915 to 2021.
Yellow  The first decade, where India's car ownership is today.
Finding "In India today, 6% of households have a car. This value was obtained in the US in 1915."
Picture 1910 Ford Model T, photograph by Harry Shipler, 1910, public domain, Wikimedia Commons.
        https://commons.wikimedia.org/wiki/File:1910Ford-T.jpg
Changed Cut out along an outline read by hand and put in flat tones.
Rounded 1915 to 2021 is 106 years, drawn as eleven decades. Cars are one measure of several in the article. The
        photograph is of 1910, five years before the year the article names.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/08/what-year-in-history-of-advanced"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Ford Model T. Photograph by Harry Shipler, 1910, public domain, via Wikimedia Commons, changed."
ALT = "An early Ford car above a row of eleven squares, the first of them yellow."
WORK = tl.CACHE / "what-year-in-history-of-advanced"
S = tl.U * tl.SS


BODY = [(62, 288), (64, 278), (92, 274), (130, 276), (152, 244), (164, 242), (196, 250), (206, 222), (216, 216), (218, 157), (330, 154),
        (338, 172), (364, 170), (384, 184), (440, 180), (458, 182), (476, 170), (482, 152), (500, 140), (646, 138), (648, 152), (624, 178),
        (606, 206), (582, 220), (576, 262), (624, 260), (624, 268), (582, 276), (556, 306), (544, 340), (540, 356), (404, 394), (378, 376), (340, 332), (318, 330),
        (300, 352), (234, 400), (160, 408), (134, 412), (120, 340), (126, 316), (92, 300)]
WHEELS = [(234, 435, 74, 87), (91, 378, 61, 65), (579, 360, 41, 64)]         # centre and half-widths of each tyre


def draw(shape):
    """A Ford Model T of 1910, and the decades from 1915 to today: the first of them is where India is."""
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:1910Ford-T.jpg", WORK, 1280)
    # the photograph's scale and offset in drawing pixels, and the row of squares in cells
    k, x0, y0, row = {"square": (4.55, 12, -100, 50), "wide": (3.6, 12, -400, 30)}[shape]
    keep, tyre = (Image.new("L", (670 * 4, 527 * 4), 0) for _ in range(2))
    ImageDraw.Draw(keep).polygon([(x * 4, y * 4) for x, y in BODY], fill=255)
    for x, y, rx, ry in WHEELS:
        for m in (keep, tyre):
            ImageDraw.Draw(m).ellipse([(x - rx) * 4, (y - ry) * 4, (x + rx) * 4, (y + ry) * 4], fill=255)
    size = (round(670 * k), round(527 * k))
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 3.5)
    art = tl.poster(g, (.2, .38, .62), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["g"]))
    art[(g >= .62) & (np.asarray(tyre.resize(size)) > 127)] = p["q"]
    b.im.paste(Image.fromarray(art), ((b.im.width - size[0]) // 2 + x0, y0), keep.resize(size, Image.LANCZOS))
    for i in range(11):
        b.box((b.cols - 52) / 2 + i * 4.8, row, 4, 4, "y" if i == 0 else "m")
    return b.image()

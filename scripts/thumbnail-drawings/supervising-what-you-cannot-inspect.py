"""Supervising what you cannot inspect: sealed AI halls, and one decision traced back.

Shows: a real AI data centre campus from a satellite. Its eight halls are solid and closed. Below
is a row of ten decisions.

Yellow: one decision, and the line that traces it back to the hall it came from.

Finding: AI cannot be fully inspected, so rules should ask that its outcomes can be observed,
traced to a cause and reversed. From the article: "They cannot be fully inspected even by the
institution deploying them let alone by the regulator", and "the outcomes should be observable,
they should be attributable to causes, and reversible by humans".

Picture from: Sentinel-2 satellite, scene S2B_14SMB_20261227_0_L2A, 27 December 2026. Contains
modified Copernicus Sentinel data 2026, free to use and change. It is the Stargate campus, on the
Lancium Clean Campus at Abilene, Texas: OpenStreetMap places that name on these buildings, and
press reports count eight halls, as the picture does. The halls are drawn over their real
positions, read off the picture by eye.

Illustrative: the article does not name this campus. It stands for AI that banks rent from others.
The ten decisions and the hall picked out are invented; a real decision is traced to a version of
a model, not to a building. Whether every hall was in use on that day was not verified.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/07/supervising-what-you-cannot-inspect"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Stargate data centre campus, Abilene, Texas, on 27 December 2026. Contains modified Copernicus Sentinel data 2026."
ALT = ("A satellite view of a data centre campus with eight closed halls, one of them yellow and joined by a dotted line "
       "to one yellow square in a row of ten.")

WORK = tl.CACHE / "supervising-what-you-cannot-inspect"
CELL = tl.U * tl.SS
# Positions are in units read off a grid laid on the picture: unit (7.5, 11) is the square's top left
# corner, at pixel (189, 249) of the satellite picture, and 44 units are 316 of its pixels.
PX = 316 / 44
HALLS = [(33.4, 21), (37.4, 21), (26.8, 30.5), (30.95, 30.5), (35.05, 30.5), (39.2, 30.5), (15.1, 32.7), (19.75, 32.7)]
HALL = (3.9, 6.1)
OTHERS = ((27.2, 42.1, 2.8, 5.8), (35.5, 40.8, 5.5, 2.8))


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    # k: cells to a unit; (u0, v0): the unit at the top left corner; the row of decisions: top, side, step
    if shape == "square":
        k, u0, v0, y0, s, step = 64 / 44, 7.5, 11, 54, 3.6, 5.4
    else:
        k, u0, v0, y0, s, step = WIDE
    im = tl.satellite(-99.78, 32.50, 4, WORK, "2025-12-30", "2026-12-30")
    left, top_ = 189 + (u0 - 7.5) * PX, 249 + (v0 - 11) * PX
    im = b.cover(im.crop((round(left), round(top_), round(left + b.cols / k * PX), round(top_ + b.rows / k * PX))))
    base = tl.poster(tl.soft(tl.lum(im), 9), [0.24, 0.47], [tl.mix(p["q"], p["s"], 0.6), p["q"], p["g"]])
    at = lambda x, y: ((x - u0) * k, (y - v0) * k)
    w, h = HALL[0] * k, HALL[1] * k
    hall = Image.new("L", b.im.size, 0)
    d = ImageDraw.Draw(hall)
    for q in HALLS:
        x, y = at(*q)
        d.rectangle([x * CELL, y * CELL, (x + w) * CELL, (y + h) * CELL], fill=255)
    base = tl.clean(base, 13).copy()
    base[np.asarray(hall) > 127] = p["m"]                    # sealed: nothing to see
    b.ground(base)
    for x, y, bw, bh in OTHERS:                              # two other buildings
        x, y = at(x, y)
        b.box(x, y, bw * k, bh * k, "s")
    x, y = at(*HALLS[3])                                     # the hall the yellow decision came from
    b.box(x - 0.5, y - 0.5, w + 1, h + 1, "g")
    b.box(x + 0.1, y + 0.1, w - 0.2, h - 0.2, "y")
    n = 10
    long = n * step - (step - s)
    x0 = (b.cols - long) / 2
    b.box(x0 - 1.4, y0 - 1.4, long + 2.8, s + 2.8, "g")
    for i in range(n):
        b.box(x0 + i * step, y0, s, s, "y" if i == 6 else "m")
    xm = x0 + 6 * step + s / 2
    top = y + h + 0.6
    b.box(xm - 0.9, top, 1.8, y0 - top, "g")
    b.path([(xm - 0.5, top + 0.7), (xm - 0.5, y0 - 1.4)], "y", 1, 2)
    return b.image()


# The yellow decision stands straight under the yellow hall.
_k, _step, _s = 1.12, 5.9, 3.8
WIDE = (_k, 30.95 + HALL[0] / 2 - ((64 - (9 * _step + _s)) / 2 + 6 * _step + _s / 2) / _k, 21 - 1.8 / _k, 30.2, _s, _step)

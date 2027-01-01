"""Thumbnail for "Thomas Laubach" (2020-09-03), a remembrance.

Shows: two cups of coffee side by side on a table.

Yellow: one of the two cups, for the friend who is remembered. The article: "He would always find time
for a quick coffee in work hours."

Nothing in it is counted. The cups, the table and the steam are drawn, not copied from any real ones,
and the number of squares in the steam means nothing.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/09/thomas-laubach"
PAPER = "beige"
KIND = "object"
CREDIT = ""
ALT = "Two steaming cups of coffee side by side on a table, one black and one yellow."


def cup(b, cx, top, side, k, s=1):
    """A coffee cup on a saucer, seen from the side, s times its size. side is -1 or 1: where the handle is."""
    w, h = 8.2 * s, 14.0 * s                        # half width at the rim, height
    edge = [(w * (1 - .60 * t ** 3.2), top + h * t) for t in np.linspace(0, 1, 60)]
    hx, hy = cx + side * 8.3 * s, top + 5.2 * s     # handle
    b.dot(hx, hy, 4.3 * s, k)
    b.dot(hx, hy, 2.3 * s, "g")
    b.poly([(cx - x, y) for x, y in edge] + [(cx + x, y) for x, y in edge[::-1]], k)
    b.box(cx - 4.2 * s, top + h - .05, 8.4 * s, 1.0 * s, k)
    b.poly([(cx - 12 * s, top + h + 1.9 * s), (cx + 12 * s, top + h + 1.9 * s), (cx + 8 * s, top + h + 3.9 * s),
            (cx - 8 * s, top + h + 3.9 * s)], k)


def steam(b, cx, y, s=1, rise=1.9):
    """Steam as squares that thin out as they go up."""
    for i in range(10):
        t = (1.25 - i * .085) * s
        for d in (-3.2, 3.2):
            x = cx + d * s + 1.25 * s * math.sin(i * .75)
            b.box(x - t / 2, y - i * rise - t / 2, t, t, "s")


# the middles of the two cups, their rim, their size, the foot of the steam, how far each square of it rises; the table
LAYOUT = {"square": ((18, 46), 32, 1, 29, 1.9, (6, 51.2, 52, 1.1)),
          "wide": ((18.5, 45.5), 16, .87, 13.6, 1.25, (6, 32.6, 52, 1))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    at, top, s, foot, rise, table = LAYOUT[shape]
    for cx, side, k in zip(at, (-1, 1), "my"):
        cup(b, cx, top, side, k, s)
        steam(b, cx, foot, s, rise)
    b.box(*table)
    return b.image()

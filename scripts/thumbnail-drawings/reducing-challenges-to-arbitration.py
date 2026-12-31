"""Reducing challenges to arbitration awards: Lessons from court data (26 October 2023).

Shows   A gavel and ten petitions against arbitral awards. Nine are crossed out and one has a tick.
Yellow  The nine that failed.
Finding "We find that in 74 of the 82 cases (90.2%) involving NHAI, the court refused to interfere with the arbitral
        award." Rounded to nine in ten.
Checked 74 of 82, in the text and in the article's table of who won and lost. NHAI is the National Highways Authority of
        India; the court is the Delhi High Court.
"""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "2023/10/reducing-challenges-to-arbitration"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A judge's gavel with ten petitions, nine of them yellow and crossed out and one of them black with a tick."
# sheets: left edge, top, width, height, gaps, size of a mark's squares    gavel: x, y, size    block: x, y, width, height
LAYOUT = {"square": ((4.5, 32, 9, 12, 2.5, 3, 1), (27, 12, 1.0), (14.5, 24, 17, 2.5)),
          "wide": ((21.5, 5, 7, 11.5, 1.5, 3, .8), (8.2, 13, .66), (2.5, 28.5, 15, 2.5))}


def gavel(b, cx, cy, s, deg):
    """A gavel: cx, cy is the middle of the head; the handle runs down and to the right."""
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    at = lambda u, v: (cx + s * (u * c - v * n), cy + s * (u * n + v * c))
    rect = lambda u0, v0, u1, v1, k: b.poly([at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)], k)
    for u0, v0, u1, v1, k in ((-1.1, 3, 1.1, 19, "m"), (-1.7, 14, 1.7, 21, "m"), (-6, -3.6, 6, 3.6, "m"), (-4.6, -3.7, -3.8, 3.7, "g"),
                              (3.8, -3.7, 4.6, 3.7, "g"), (-7, -4.5, -4.6, 4.5, "m"), (4.6, -4.5, 7, 4.5, "m")):
        rect(u0, v0, u1, v1, k)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (x0, y0, w, h, gx, gy, u), (cx, cy, size), block = LAYOUT[shape]
    gavel(b, cx, cy, size, -50)
    b.box(*block)
    for i in range(10):
        x, y = x0 + i % 5 * (w + gx), y0 + i // 5 * (h + gy)
        mx, my, good = x + w / 2, y + h / 2, i == 9
        b.box(x, y, w, h, "m" if good else "y")
        if good:
            for p, q in ((-2.5, 0), (-1.5, 1), (-.5, 2), (.5, 1), (1.5, 0), (2.5, -1)):
                b.box(mx + (p - .5) * u, my + (q - 1) * u, u, 1.5 * u, "g")
        else:
            for d in range(-2, 3):
                b.box(mx + (d - .5) * u, my + (d - .5) * u, u, u, "m")
                b.box(mx + (d - .5) * u, my - (d + .5) * u, u, u, "m")
    return b.image()

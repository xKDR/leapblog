"""Thumbnail for "The five paths of disinvestment in India" (2020-07-07).

Shows: a share in a state company, with a factory on it, moves from one pocket to the other of the same pair.
The dotted outline is where it was.

Yellow: the share certificate, which has only changed pockets. The article: 21.8% of the money came from sales
of one state company to another "that led to no change in government ownership", 5.19% came from
buybacks "that led to an increase (or no change) in government equity", and purchases by LIC, a state insurer,
"accounted for 12.49% of the total proceeds which also imply no change in government ownership".

Illustrative: nothing in the picture is a count. It shows the finding and not the five methods in the title. The
certificate is invented and copies no real one.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/07/disinvestment-of-cpses-in-last-6-years"
PAPER = "beige"
KIND = "object"
CREDIT = ""
ALT = "Two pockets side by side, with a dotted arrow showing that a yellow share certificate has moved from one to the other."


def factory(b, x, y, bays, k, hole, bay, body, u):
    """A factory with a saw-tooth roof in steps. Its foot is at y; u scales it."""
    bx = lambda p, q, w, h, c: b.box(x + p * u, y + q * u, w * u, h * u, c)
    bx(0, -body, bays * bay, body, k)
    for i in range(bays):
        for j in range(bay - 2):
            bx(i * bay, -body - j - 1, bay - j - 1, 1.02, k)
        bx(i * bay + bay / 2 - 1.5, -body + 2.5, 3, 3, hole)


def stitch(b, pts, t, gap, k):
    """Small squares at equal steps along a line."""
    d = [0]
    for p, q in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(p, q))
    n = round(d[-1] / gap)
    for j in range(n + 1):
        a = j * d[-1] / n
        i = max(m for m in range(len(d) - 1) if d[m] <= a + 1e-9)
        f = (a - d[i]) / (d[i + 1] - d[i])
        x, y = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
        b.box(x - t / 2, y - t / 2, t, t, k)


def pocket(b, x, y, w, h, hem, foot):
    """A patch pocket seen flat: a hem, a pointed foot, a line of stitches."""
    b.poly([(x, y), (x + w, y), (x + w, y + h - foot), (x + w / 2, y + h), (x, y + h - foot)], "m")
    b.box(x, y + hem, w, .6, "g")
    i = 1.4
    low = foot + 1
    stitch(b, [(x + i, y + hem + 2.4), (x + i, y + h - low), (x + w / 2, y + h - 1.7), (x + w - i, y + h - low), (x + w - i, y + hem + 2.4)], .45, 1.5, "s")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "wide":
        w, h, y, xl, xr, cw, top = 22, 17.5, 16.8, 7.5, 34.5, 16, 6.2
        hem, foot, arc, rise, tip, n = 3.4, 4.5, 4.4, 2.8, 5, 3
    else:
        w, h, y, xl, xr, cw, top = 23, 29, 29.5, 7, 34, 17, 12.5
        hem, foot, arc, rise, tip, n = 4.6, 6, 10.2, 5.4, 11, 4
    x = xl + (w - cw) / 2                                    # where the certificate was
    stitch(b, [(x + .4, y - .9), (x + .4, top + .4), (x + cw - .4, top + .4), (x + cw - .4, y - .9)], .8, 1.9, "m")
    x = xr + (w - cw) / 2                                    # where it is
    b.box(x, top, cw, y - top + 1, "y")
    if shape == "wide":
        b.frame(x + 1, top + 1, cw - 2, 15, "m", .45)
        b.box(x + 4.5, top + 2.5, cw - 9, .9, "m")
        factory(b, x + cw / 2 - 4.2, y - 1.2, 3, "m", "y", 7, 6, .4)
    else:
        b.frame(x + 1.2, top + 1.2, cw - 2.4, 30, "m", .45)
        b.box(x + 4.5, top + 3.4, cw - 9, 1, "m")
        factory(b, x + cw / 2 - 5.25, y - 2.4, 3, "m", "y", 7, 6, .5)
    pocket(b, xl, y, w, h, hem, foot)
    pocket(b, xr, y, w, h, hem, foot)
    a, z = xl + w / 2, xr + w / 2
    stitch(b, [(a + (z - a) * t, arc - rise * math.sin(math.pi * t)) for t in np.linspace(0, .8 if shape == "square" else .84, 60)], .9, 2, "m")
    for i in range(n):                                       # the arrow head
        b.box(z - .5 - i, tip - (i + 1), 1 + 2 * i, 1, "m")
    return b.image()

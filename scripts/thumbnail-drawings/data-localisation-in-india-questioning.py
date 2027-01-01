"""Data localisation in India: Questioning the means and ends (22 February 2019).

Shows   Servers on one side of a wall and the globe on the other. The data sets out in dots and stops at the wall.
Yellow  The wall: a rule that stops data from crossing the border.
Finding "The costs of introducing broad and sweeping data localisation norms are likely to outweigh its benefits,
        from a rights-based perspective as well as an economic one."
Limits  A drawn idea. It shows a full ban on sending data out, which is the strictest form; some rules in the article
        only ask for a copy to be kept in India. It does not show the cost.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/02/data-localisation-in-india-questioning"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "Server racks send rows of dots that stop at a yellow brick wall, with a globe on the other side."

# ground line and its ends; size of a part against the square; left of servers, wall and globe; the dots; courses of wall
LAYOUT = {"square": (49.5, 4, 60, 1.0, 5, 26.7, 49, 20.9, 2, 3, 9),
          "wide": (32, 3, 61, .76, 5, 30.2, 51.5, 18.6, 3.6, 3, 9)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    base, l, r, k, sx, wx, gx, dx, step, dots, courses = LAYOUT[shape]
    top = base - 29 * k
    for i in range(5):                                    # the rack
        y = top + i * 6 * k
        b.box(sx, y, 15 * k, 5 * k, "m")
        b.box(sx + 1.5 * k, y + 2 * k, 1.1 * k, 1.1 * k, "g"); b.box(sx + 3.5 * k, y + 2 * k, 1.1 * k, 1.1 * k, "g")
        b.box(sx + 6.5 * k, y + 2 * k, 7 * k, 1.1 * k, "g")
    for i in range(courses):                              # the wall, in courses
        y = base - courses * 4 * k + i * 4 * k
        for a, c in (((0, 4.8), (5.2, 4.8)) if i % 2 == 0 else ((0, 2.2), (2.6, 4.8), (7.8, 2.2))):
            b.box(wx + a * k, y + .2 * k, c * k, 3.6 * k, "y")
    cy, R, w = base - 14.5 * k, 10.5 * k, .55 * max(k, .9)
    b.dot(gx, cy, R, "m")
    for f in (.0, .48):
        for s in (-1, 1):
            b.line([(gx + s * f * R * math.cos(t), cy + R * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 60)], w, "g")
    for f in (-.5, 0, .5):
        h = R * math.sqrt(1 - f * f)
        b.line([(gx - h, cy + f * R), (gx + h, cy + f * R)], w, "g")
    for d in (26, 20, 14, 8):
        for i in range(dots):
            b.box(dx + i * step, base - d * k, 1 if k == 1 else .9, 1 if k == 1 else .9, "m")
    b.box(l, base, r - l, 1, "m")
    return b.image()

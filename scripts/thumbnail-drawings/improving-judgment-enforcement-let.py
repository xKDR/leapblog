"""Improving judgment enforcement: Let judgment creditors file insolvency resolution applications (26 October 2023).

Shows   A gavel, for the judgment, on the left, and a stack of coins, for the money, on the right. The long
        dotted way round between them is enforcement in the civil courts. The straight arrow is the way the
        article proposes.
Yellow  The arrow: the short way from judgment to money, through insolvency proceedings.
Finding "In India, once a dispute is initiated, it takes 1,445 days till enforcement"; the article proposes
        "Allowing creditors to initiate insolvency resolution applications".
Illustrative  The lengths of the two ways and the number of coins.
"""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "2023/10/improving-judgment-enforcement-let"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A long dotted path winds from a judge's gavel to a stack of coins, while a short yellow arrow goes straight from one to the other."


def gavel(b, cx, cy, s, deg):
    """A judge's gavel: cx, cy is the middle of the head; the handle runs down and to the right."""
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def rect(u0, v0, u1, v1, k="m"):
        b.poly([(cx + s * (u * c - v * n), cy + s * (u * n + v * c)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], k)
    rect(-1.1, 3, 1.1, 19)
    rect(-1.7, 14, 1.7, 21)
    rect(-6, -3.6, 6, 3.6)
    rect(-4.6, -3.7, -3.8, 3.7, "g")
    rect(3.8, -3.7, 4.6, 3.7, "g")
    rect(-7, -4.5, -4.6, 4.5)
    rect(4.6, -4.5, 7, 4.5)


def coin(b, x, y, w=14, h=3):
    """One coin seen from the side, corners cut by half a cell."""
    b.box(x + .5, y, w - 1, h)
    b.box(x, y + .5, w, h - 1)
    b.box(x + 2, y + h / 2 - .25, w - 4, .5, "g")


# base   top of the table and its two ends   gavel  left edge of the picture's gavel and block
# coins  their left edge                     way    the long way's corners      arrow  left end, top of the shaft
LAYOUT = {"square": ((56, 3, 58), 4, 46, [(10, 32), (10, 6), (19, 6), (19, 28), (28, 28), (28, 6), (37, 6), (37, 28), (46, 28), (46, 6),
                                          (53, 6), (53, 32)], (24, 44, 12)),
          "wide": ((32, 2, 60), 3, 47, [(9, 8), (9, 2), (19, 2), (19, 14), (27, 14), (27, 2), (35, 2), (35, 14), (43, 14), (43, 2),
                                        (54, 2), (54, 8)], (23, 22, 13))}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (base, left, width), gx, cx, way, (ax, ay, shaft) = LAYOUT[shape]
    b.box(left, base, width, 1.5)
    gavel(b, gx + 7, base - 15, .78, -40)
    b.box(gx, base - 3, 13, 3)
    for j in range(5):
        coin(b, cx, base - 3.4 * (j + 1))
    b.path(way, "m", 1, 2)                                 # the long way
    x, y = way[-1]
    for i in range(3):
        b.box(x - 2 + i, y + 1 + i, 5 - 2 * i, 1)
    b.box(ax, ay, shaft, 4, "y")                           # the straight way
    for i in range(7):
        b.box(ax + shaft + i, ay - 5 + i, 1.05, 14 - 2 * i, "y")
    return b.image()

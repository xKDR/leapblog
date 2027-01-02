"""Thumbnail for "An analysis of Puttaswamy: The Supreme Court's privacy verdict" (2017-09-20).

Shows: A window at home with its shutters closed and, above them, a half round light of nine panes.

Yellow: five of the nine panes, lit: the majority of the nine judges who share a test for when privacy may
be overridden. The article: "a majority of the judges in this decision have agreed that the European
standard of proportionality shall be applied to test privacy infringements in the future"

Illustrative or chosen: The count is the article's: two of the judgments represent "the views of five
judges", out of nine. Which panes are lit means nothing. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/09/an-analysis-of-puttaswamy-supreme"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A window with closed shutters under a half round light of nine panes, five of them yellow."


def arc(cx, cy, r, a, z, n=40):
    return [(cx - r * np.cos(t), cy - r * np.sin(t)) for t in np.linspace(a, z, n)]


def leaf(b, x, y, w, h, n):
    """One closed shutter: a black frame in two panels, with slats."""
    b.box(x, y, w, h)
    t = 1.5
    half = (h - 3 * t) / 2
    for top in (y + t, y + 2 * t + half):
        step = half / n
        for i in range(n):
            b.box(x + t, top + (i + .18) * step, w - 2 * t, step * .64, "s")


def draw(shape):
    b = tl.Board(shape, PAPER)
    cx, spring, sill, R, n = (32, 26, 55, 19.5, 6) if shape == "square" else (32, 15, 31.5, 12, 4)
    frame, gap = 1.7, .34
    b.dot(cx, spring, R + frame); b.box(cx - R - frame, spring, 2 * (R + frame), sill - spring)
    for i in range(9):                                               # nine panes, one for each judge
        a, z = np.pi * i / 9, np.pi * (i + 1) / 9
        g = .035
        b.poly([(cx, spring)] + arc(cx, spring, R, a, z), "m")
        b.poly(arc(cx, spring, R - .9, a + g, z - g) + arc(cx, spring, R * .3, a + g * 2.4, z - g * 2.4)[::-1], "y" if i < 5 else "s")
    b.poly(arc(cx, spring, R * .22, 0, np.pi), "s")
    b.box(cx - R, spring - .8, 2 * R, 1.8)
    w = R - gap / 2
    b.box(cx - R, spring + 1, 2 * R, sill - spring - 1, "s")
    for x in (cx - R, cx + gap / 2):
        leaf(b, x, spring + 1.3, w, sill - spring - 1.3, n)
    for s in (-1, 1):                                                # the two knobs
        b.box(cx + s * 1.1 - .5, spring + (sill - spring) * .53, 1, 1, "g")
    b.box(cx - R - 4, sill, 2 * R + 8, 2.6)
    return b.image()

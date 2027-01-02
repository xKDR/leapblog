"""Thumbnail for "Runs on real estate companies?" (2016-11-16).

Shows: five blocks of flats falling like dominoes. The first has come down on the second, and the push has
reached the fourth. Only the last still stands.

Yellow: the first block, the builder that is told to pay its buyers back.

Finding: when a court orders a builder to refund some buyers, the others have a reason to run too, and
the next project loses its money. The article: "The Court is effectively paying some customers at the
expense of others, and encouraging runs on real estate companies."

Illustrative: five blocks and their windows are not counts from the article. All is drawn here and no
picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/runs-on-real-estate-companies"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "Five blocks of flats falling like dominoes. The first, in yellow, pushes the others over, and only the last still stands."

# left edge of the first block's foot, ground line, width and height of a block, space between feet, rows of windows
LAYOUT = {"square": dict(ground=49.5, w=6.6, h=32, gap=4.9, rows=7),
          "wide": dict(ground=30.4, w=5.4, h=22.5, gap=4.8, rows=6)}
N = 5


def corner(px, w, turn, u, v):
    """A point of a block that leans on its right foot px: u from its left side, v above the ground."""
    c, s = np.cos(turn), np.sin(turn)
    x = u - w
    return px + x * c + v * s, -x * s + v * c


def lean(w, h, gap, clear):
    """The lean of each block, first to last: the top right corner of each rests on the side of the next."""
    turns = [0.0]
    for _ in range(N - 1):
        nxt, lo, hi = turns[0], 0.0, 1.5
        foot = w + gap                                                    # the next block's right foot, from this one's
        for _ in range(60):
            t = (lo + hi) / 2
            x, y = corner(0, w, t, w, h)
            c, s = np.cos(nxt), np.sin(nxt)                                # where that corner is on the next block
            u = (x - foot) * c - y * s + w
            lo, hi = (t, hi) if u < -clear else (lo, t)
        turns.insert(0, lo)
    return turns


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    w, h, gap, g, rows = at["w"], at["h"], at["gap"], at["ground"], at["rows"]
    turns = lean(w, h, gap, .35)
    feet = [w + i * (w + gap) for i in range(N)]
    xs = [corner(p, w, t, u, v)[0] for p, t in zip(feet, turns) for u in (0, w) for v in (0, h)]
    dx = b.cols / 2 - (min(xs) + max(xs)) / 2                              # centred on the paper
    for i, (p, t) in enumerate(zip(feet, turns)):
        at_ = lambda u, v: (lambda q: (q[0] + dx, g - q[1]))(corner(p, w, t, u, v))
        quad = lambda u, v, a, c, k: b.poly([at_(u, v), at_(u + a, v), at_(u + a, v + c), at_(u, v + c)], k)
        quad(0, 0, w, h, "m" if i else "y")
        quad(w * .2, h - .05, w * .34, w * .24, "m" if i else "y")          # the water tank on the roof
        size = w * .25
        side = (w - 2 * size) / 3
        step = (h - side) / rows
        for r in range(rows):
            for c in range(2):
                quad(side + c * (size + side), h - side - size * 1.25 - r * step, size, size * 1.25, "g" if i else "m")
    left, right = min(xs) + dx - 1.5, max(xs) + dx + 1.5
    b.box(left, g, right - left, .9)
    return b.image()

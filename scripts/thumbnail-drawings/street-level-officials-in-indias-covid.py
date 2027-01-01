"""Thumbnail for "Street-level officials in India's Covid-19 response" (2020-04-06).

Shows: a khaki police cap and a face mask, with no face between them. The square stacks them; the wide
picture lays them side by side.

Yellow: the mask, which says Covid-19.

Finding: what the lockdown means for a person depends on the officer they meet. The article: "every police
officer who encounters a potential detractor on the street gets to make some important choices".

Drawn by us; no real picture. Illustrative: the cap is a generic peaked cap and is not the pattern of any
Indian police force, and it has a plain square for a badge. The article is about health workers and local
officials too; the picture shows only the police.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/04/street-level-officials-in-indias-covid"
PAPER = "beige"
KIND = "object"
CREDIT = ""
ALT = "A khaki police cap and a yellow face mask, with no face between them."

# where each part goes: scale, then how far it moves, in cells
LAYOUT = {"square": ((1, 0, 0), (1, 0, 0)),
          "wide": ((.64, -4.3, 6.7), (.64, 26.4, -11.73))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    smooth = lambda *q: [tuple(t) for t in tl.drawing_tools().smooth(q)]
    s = dx = dy = None

    def use(part):
        nonlocal s, dx, dy
        s, dx, dy = LAYOUT[shape][part]

    P = lambda pts: [(x * s + dx, y * s + dy) for x, y in pts]
    box = lambda x, y, w, h, k: b.box(x * s + dx, y * s + dy, w * s, h * s, k)
    poly = lambda pts, k: b.poly(P(pts), k)
    dot = lambda x, y, r, k: b.dot(x * s + dx, y * s + dy, r * s, k)

    use(0)                                                                # the cap
    poly(smooth((20.5, 19.6), (15.4, 16), (11.4, 11.8), (13.6, 9), (22, 6.4), (32, 5.5), (42, 6.4),
                (50.4, 9), (52.6, 11.8), (48.6, 16), (43.5, 19.6)), "s")
    box(20.5, 18.8, 23, 5, "m")
    poly([(20.5, 23.7)] + smooth((17.6, 27), (24, 29.1), (32, 29.8), (40, 29.1), (46.4, 27)) + [(43.5, 23.7)], "m")
    box(21.5, 24, 21, .6, "s")
    box(29.5, 11, 5, 5, "m"); box(30.8, 12.3, 2.4, 2.4, "g")

    use(1)                                                                # the mask
    for side in (-1, 1):                                                  # the loops
        loop = smooth((32 + side * 14, 39.6), (32 + side * 20, 39.4), (32 + side * 22, 45), (32 + side * 19.4, 50.6), (32 + side * 11.6, 52.4))
        for (x, y), (x2, y2) in zip(loop, loop[1:]):
            for t in np.linspace(0, 1, 8):
                dot(x + (x2 - x) * t, y + (y2 - y) * t, .5, "m")
    edge = lambda o: (smooth((17 - o, 38 - o), (24, 36.2 - o), (32, 35.4 - o), (40, 36.2 - o), (47 + o, 38 - o))
                      + smooth((47 + o, 38 - o), (46.6 + o, 46), (44 + o * .7, 53.6 + o * .7))
                      + smooth((44 + o * .7, 53.6 + o * .7), (38, 56.6 + o), (32, 57.5 + o), (26, 56.6 + o), (20 - o * .7, 53.6 + o * .7))
                      + smooth((20 - o * .7, 53.6 + o * .7), (17.4 - o, 46), (17 - o, 38 - o)))
    poly(edge(.5), "m"); poly(edge(-.5), "y")
    for y, w in ((41.6, 24), (46.2, 23), (50.8, 20)):                     # the folds
        box(32 - w / 2, y, w, .9, "m")
    return b.image()

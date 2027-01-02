"""Thumbnail for "Trumping black money" (2016-11-14).

Shows: a hand of banknotes, held like playing cards, with the ace of spades played on top of them.

Yellow: six of the seven notes, the share of the country's cash that the decision took away.

Finding: the move took most of the cash from everybody, and will do little to black money. The article: "The
government has suddenly decided to squeeze out 86 percent of currency in circulation and 55 percent of liquid
money. Costs are being imposed on innocent people, and those with black money might lose just a portion of their
unaccounted wealth."

Six notes in seven are 86 per cent, the article's own figure. All is drawn here and no picture was fetched. The
notes copy no real one.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/trumping-black-money"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "Seven banknotes held like a hand of playing cards, six of them yellow, with the ace of spades on top."

LAYOUT = {"square": dict(at=(32, 45.6), k=.86), "wide": dict(at=(32, 27.1), k=.62)}   # where the hand is held, and its scale
NOTES, STEP = 7, 15.5


def spade(b, x, y, r, k="m"):
    """A spade of height about 2.6 r, centred on x, y."""
    t = np.linspace(0, 1, 40)[:, None]
    bez = lambda a, c, d, e: (1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * c + 3 * t ** 2 * (1 - t) * d + t ** 3 * e
    P = lambda u, v: np.array([x + u * r, y + v * r])
    half = np.vstack([bez(P(0, -1.3), P(.25, -.75), P(1.12, -.3), P(1.12, .32)), bez(P(1.12, .32), P(1.12, 1.0), P(.28, 1.05), P(0, .45))])
    other = half[::-1].copy()
    other[:, 0] = 2 * x - other[:, 0]
    b.poly([tuple(q) for q in np.vstack([half, other])], k)
    stem = np.vstack([bez(P(0, .3), P(.06, .8), P(.18, 1.1), P(.5, 1.3)), bez(P(-.5, 1.3), P(-.18, 1.1), P(-.06, .8), P(0, .3))])
    b.poly([tuple(q) for q in stem], k)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    (px, py), k = at["at"], at["k"]
    for i in range(NOTES):                                                 # the notes, left to right, turned about the hand
        a = np.radians((i - (NOTES - 1) / 2) * STEP)
        q = lambda u, v: (px + k * (u * np.cos(a) + v * np.sin(a)), py + k * (u * np.sin(a) - v * np.cos(a)))
        quad = lambda u0, v0, u1, v1, c: b.poly([q(u0, v0), q(u1, v0), q(u1, v1), q(u0, v1)], c)
        quad(-7.5, 8, 7.5, 38.5, "m")
        quad(-6.9, 8.6, 6.9, 37.9, "y" if i < NOTES - 1 else "q")
        quad(-5.5, 10, 5.5, 36.5, "m"); quad(-4.7, 10.8, 4.7, 35.7, "y" if i < NOTES - 1 else "q")
        b.dot(*q(0, 23.2), 3.1 * k, "m")
        for v in (32, 14.4):
            quad(-1.1, v - 1.1, 1.1, v + 1.1, "m")
    w, h = 24, 33.5                                                        # the ace
    x, y = px - w / 2 * k, py - 23 * k
    b.box(x - .9 * k, y - .9 * k, (w + 1.8) * k, (h + 1.8) * k, "m")
    b.box(x, y, w * k, h * k, "g")
    spade(b, px, y + h / 2 * k, 7.0 * k)
    for s in (-1, 1):                                                      # the small signs in the corners, the lower one upside down
        cx, cy, u = px + s * (w / 2 - 3) * k, y + (h / 2 + s * (h / 2 - 3.6)) * k, .62 * k
        for j, row in enumerate(("...#...", "..###..", ".#####.", "#######", "#######", "##.#.##", "...#...", "..###..")):
            for i, ch in enumerate(row):
                if ch == "#":
                    b.box(cx - s * (i - 3) * -u - u / 2, cy + s * -1 * (j - 3.5) * u - u / 2, u * 1.03, u * 1.03, "m")
    return b.image()

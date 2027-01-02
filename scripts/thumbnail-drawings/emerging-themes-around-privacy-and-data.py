"""Emerging themes around privacy and data protection (12 April 2017).

Shows   An open laptop with a strip of tape stuck over its camera. On the screen is a page of personal details,
        drawn as blocks, with a padlock on it.
Yellow  The tape, the small thing people do for themselves when nothing else protects their privacy.
Finding India has no general law on privacy, so the protection people get is patchy. The article: "in the absence
        of a horizontal law, they will lead to the development of certain pockets of protection in certain
        sectors, while many other facets of private data will remain unprotected". It asks for privacy to be
        "the default setting, embedded into design of technologies and services".
Illustrative: taped cameras are not in the article. All is drawn here, and no picture was fetched. A good
photograph of a taped laptop camera exists on Wikimedia Commons, but its licence (share alike) does not suit.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2017/04/emerging-themes-around-privacy-and-data"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "An open laptop with a strip of yellow tape stuck over its camera. On the screen are personal details under a padlock."

# lid: x, y, width, height; rim: the frame round the screen, top and sides; tape: width, height; foot: how far the base sticks out
LAYOUT = {"square": dict(lid=(9, 13, 46, 34.5), rim=(6, 2), tape=(17, 6.2), foot=4.4, deep=3.4),
          "wide": dict(lid=(14.5, 4.4, 35, 23.4), rim=(4.4, 1.5), tape=(13, 4.6), foot=4.4, deep=2.6)}


def tape(b, cx, cy, w, h, turn):
    """A strip of tape with torn ends."""
    t = np.radians(turn)
    n = 5
    right = [(w / 2 - (.7 if i % 2 else 0), -h / 2 + h * i / n) for i in range(n + 1)]
    left = [(-w / 2 + (.7 if i % 2 else 0), h / 2 - h * i / n) for i in range(n + 1)]
    b.poly([(cx + x * np.cos(t) - y * np.sin(t), cy + x * np.sin(t) + y * np.cos(t)) for x, y in right + left], "y")


def padlock(b, cx, cy, k):
    """A padlock, its body centred on cx, cy."""
    b.dot(cx, cy - 4 * k, 3.2 * k); b.dot(cx, cy - 4 * k, 2 * k, "g")
    b.box(cx - 3.2 * k, cy - 4 * k, 1.2 * k, 3 * k); b.box(cx + 2 * k, cy - 4 * k, 1.2 * k, 3 * k)
    b.box(cx - 2 * k, cy - 4 * k, 4 * k, 2 * k, "g")
    b.box(cx - 4.6 * k, cy - 2.6 * k, 9.2 * k, 7.4 * k)
    b.dot(cx, cy + .3 * k, 1.15 * k, "g"); b.box(cx - .5 * k, cy + .5 * k, k, 2.3 * k, "g")


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    x, y, w, h = at["lid"]
    top, rim = at["rim"]
    b.box(x + 1, y, w - 2, h); b.box(x, y + 1, w, h - 1)
    sx, sy, sw, sh = x + rim, y + top, w - 2 * rim, h - top - rim
    b.box(sx, sy, sw, sh, "g")
    # the page on the screen: lines of details either side of the padlock
    k = sh / 26.5
    rows = 5
    step = (sh - 4 * k) / rows
    for i in range(rows):
        v = sy + 2 * k + (i + .5) * step - .8 * k
        for side, parts in ((sx + 2.4 * k, ((7, 3.5), (4.5, 6), (8, 2.5), (5.5, 5), (3.5, 6.5))), (sx + sw / 2 + 7.2 * k, ((4, 6), (8, 2.5), (5, 5), (6.5, 4), (7.5, 3)))):
            room = sw / 2 - 9.6 * k
            p, q = parts[i]
            a = (room - 1.2 * k) * p / (p + q)
            b.box(side, v, a, 1.6 * k, "s"); b.box(side + a + 1.2 * k, v, room - a - 1.2 * k, 1.6 * k, "q")
    padlock(b, sx + sw / 2, sy + sh / 2 + 1.1 * k, 1.35 * k)
    # the base
    f, d = at["foot"], at["deep"]
    b.box(x - f, y + h + .5, w + 2 * f, d * .62); b.box(x - f + 1, y + h + .5, w + 2 * f - 2, d)
    b.box(x + w / 2 - 4, y + h + .5, 8, d * .34, "s")
    tape(b, x + w / 2, y + top / 2, *at["tape"], -7)
    return b.image()

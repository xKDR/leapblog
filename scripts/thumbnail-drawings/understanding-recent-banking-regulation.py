"""Understanding the recent Banking Regulation (Amendment) Ordinance, 2017 (8 May 2017).

Shows   A row of five railway levers in their frame, seen straight on. Three stand upright and two have been pulled.
Yellow  The two pulled levers, for the two powers that the Ordinance gives the Reserve Bank.
Finding The Ordinance lets the Reserve Bank tell banks what to do about their bad loans, when it already had wide
        powers to direct them. The article: "The Ordinance adds two new sections to BRA", sections 35AA and 35AB,
        and "the BRA already gives RBI expansive powers to issue directions to banks".
Illustrative: the levers stand for the regulator's powers and are not in the article. The three black levers are
not a count of its older powers. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2017/05/understanding-recent-banking-regulation"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "A row of five railway levers. Three are black and stand upright. The last two are yellow and have been pulled over to the right."

# first: x of the first lever; step: from one to the next; base: top of the frame; tall: length of a lever; lean: of the
# pulled ones, in degrees; k: thickness; frame: left, width and height
LAYOUT = {"square": dict(first=11.6, step=8.3, base=48, tall=38.5, lean=20, k=1.4, frame=(5, 54, 6)),
          "wide": dict(first=12.8, step=8, base=27.2, tall=23.4, lean=27, k=1.1, frame=(6, 52, 3.8))}


def lever(b, x, y, tall, turn, k, lit):
    """A lever that turns about x, y: a broad shaft, a thinner round grip, and the catch beside the grip."""
    a = np.radians(turn)
    at = lambda u, v: (x + u * np.cos(a) + v * np.sin(a), y + u * np.sin(a) - v * np.cos(a))
    grip, neck = tall * .27, tall * .73
    parts = lambda e, c: (b.poly([at(-1.45 * k + e, 0), at(1.45 * k - e, 0), at(1.15 * k - e, neck - e), at(-1.15 * k + e, neck - e)], c),
                          b.line([at(0, neck - 1), at(0, tall - .8 * k)], 1.9 * k - 2 * e, c), b.dot(*at(0, tall - .8 * k), .85 * k - e + .25 * k, c))
    b.line([at(-1.2 * k, neck - grip * .55), at(-2.35 * k, neck + .4), at(-2.2 * k, tall - grip * .3)], .7 * k)
    parts(0, "m")
    if lit:
        parts(.45, "y")


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    x, w, h = at["frame"]
    base, k = at["base"], at["k"]
    for i in range(5):
        px = at["first"] + i * at["step"]
        b.dot(px, base, 2.5 * k, "s")
        lever(b, px, base + .5, at["tall"], at["lean"] if i > 2 else 0, k, i > 2)
    b.box(x, base, w, h)
    b.box(x + 1, base + h * .42, w - 2, h * .2, "s")
    for fx in (x + 3, x + w - 8):
        b.box(fx, base + h, 5, h * .45)
    return b.image()

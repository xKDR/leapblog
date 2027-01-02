"""Building blocks of Jio's predatory pricing analysis (27 April 2017).

Shows   A mobile phone standing on three toy building blocks. The blocks carry the three parts of a modern
        tariff plan: voice (a telephone receiver), data (rising signal bars) and content (a play sign).
Yellow  The data block, the one the case is likely to turn on.
Finding Before asking whether Jio's price is predatory, the Competition Commission must decide whether data is
        a market of its own, because that is where Jio is large. The article: "Modern day tariff plans,
        including that of Jio, comprise of three main components - voice, data and access to content - all
        bundled into one product", and "the first step for CCI would be to determine whether there is a market
        for data services that is distinct from the broader cellular services market?" Jio holds "about
        one-third of the country's broadband subscriber base and about 85 percent of the market in terms of
        mobile data traffic".
Illustrative: everything is drawn here, and no picture was fetched. The phone is no particular model.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2017/04/building-blocks-of-jios-predatory"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A mobile phone standing on three toy building blocks marked with a telephone receiver, signal bars and a play "
       "sign. The middle block, with the signal bars, is yellow.")

# x, y: top left of the first block's face; side: its width; deep: how far it goes back; phone: width, height
LAYOUT = {"square": dict(x=6.5, y=41, side=16, deep=3.6, phone=(17, 31.5)),
          "wide": dict(x=11.5, y=20.6, side=12.9, deep=3, phone=(10.4, 17.2))}


def block(b, x, y, n, deep, face):
    """A toy block seen from the front, a little from above and from the right."""
    b.poly([(x, y), (x + deep, y - deep), (x + n + deep, y - deep), (x + n + deep, y + n - deep), (x + n, y + n), (x, y + n)], "m")
    e = n * .035
    b.poly([(x + e * 2, y - e), (x + deep + e * .4, y - deep + e), (x + n + deep - e * 2.2, y - deep + e), (x + n - e * .6, y - e)], "s")
    b.box(x + e, y + e, n - 2 * e, n - 2 * e, face)
    b.frame(x + n * .13, y + n * .13, n * .74, n * .74, "m", n * .035)


def receiver(b, cx, cy, k):
    """A telephone receiver, lying at an angle: a bowed handle with a cup at each end."""
    t = np.radians(-45)
    turn = lambda p: (cx + k * ((p[0]) * np.cos(t) - (p[1] - .6) * np.sin(t)), cy + k * (p[0] * np.sin(t) + (p[1] - .6) * np.cos(t)))
    u = np.linspace(np.pi, 2 * np.pi, 40)
    b.poly([turn(p) for p in [(5.2 * np.cos(a), .4 + 3.2 * np.sin(a)) for a in u] + [(3 * np.cos(a), .4 + 1.3 * np.sin(a)) for a in u[::-1]]])
    for s in (-1, 1):
        b.poly([turn(p) for p in ((s * 5.5, -.2), (s * 5.5, 2.4), (s * 2.3, 2.4), (s * 2.3, -.2))])


def bars(b, cx, cy, k):
    for i, h in enumerate((2, 4, 6, 8)):
        b.box(cx + k * (-4.3 + i * 2.3), cy + k * (4 - h), 1.7 * k, h * k)


def play(b, cx, cy, k):
    b.poly([(cx - 3 * k, cy - 4.2 * k), (cx + 4.4 * k, cy), (cx - 3 * k, cy + 4.2 * k)])


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    x, y, n, deep = at["x"], at["y"], at["side"], at["deep"]
    w, h = at["phone"]
    for i, (sign, face) in enumerate(((receiver, "g"), (bars, "y"), (play, "g"))):
        block(b, x + i * n, y, n, deep, face)
        sign(b, x + (i + .5) * n, y + n / 2, n * .058)
    # the phone stands on the middle of the blocks' tops
    px, py, t = x + 1.5 * n + deep / 2 - w / 2, y - deep / 2 - h, w * .075
    b.box(px + t, py, w - 2 * t, h); b.box(px, py + t, w, h - 2 * t)
    b.box(px + t, py + 2.6 * t, w - 2 * t, h - 6.2 * t, "g")
    b.box(px + w / 2 - 1.6 * t, py + 1.1 * t, 3.2 * t, .55 * t, "s")
    b.dot(px + w / 2, py + h - 1.85 * t, .95 * t, "s")
    # what is on its screen: the same three parts, joined in one plan
    u = (w - 2 * t) / 9
    sx, sy, sh = px + t, py + 2.6 * t, h - 6.2 * t
    for i, c in enumerate("mym"):
        b.box(sx + u * 1.5, sy + sh * (.17 + .25 * i), u * 6, sh * .16, c)
    return b.image()

"""Retreat from private infrastructure projects (13 April 2017).

Shows   The two sides of the Forth Bridge in October 1887, half built, with open water between them. The span
        that is missing is dotted in. Below is a row of 25 squares, one for each Rs. 1 trillion of
        private projects under construction in 2011. Five are yellow.
Yellow  The missing span and the five squares that were gone by 2017: what private builders no longer
        have in hand.
Finding Private companies have pulled back from building infrastructure and the government has taken over. The
        article: "In 2011, both private and government projects were at roughly Rs.25 trillion. From there, the
        private projects have dropped to Rs.20 trillion while the government has gone on to Rs.38 trillion."
The real picture: "Forth Bridge - Part of Inchgarvie and Queensferry works, showing the span to be bridged",
        photograph by Philip Phillips, 17 October 1887, public domain, Wikimedia Commons.
        https://commons.wikimedia.org/wiki/File:Forth_Bridge_-_Part_of_Inchgarvie_and_Queensferry_works,_showing_the_span_to_be_bridged.jpg
        Recoloured. The sky, the hills and the sea are made flat, and the two sides are brought closer together.
Illustrative: the dotted span is drawn and is not the shape of the finished bridge. The bridge is in Scotland,
it was finished in 1890, and it is not in the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/04/retreat-from-private-infrastructure"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("The Forth Bridge under construction, photograph by Philip Phillips, 1887, public domain, via Wikimedia Commons, "
          "changed.")
ALT = ("Two halves of a great steel bridge under construction, with open water between them and the missing span dotted in "
       "yellow. Below, a row of 25 squares, the last five of them yellow.")

WORK = tl.CACHE / "retreat-from-private-infrastructure"
NAME = "File:Forth Bridge - Part of Inchgarvie and Queensferry works, showing the span to be bridged.jpg"
S = tl.U * tl.SS
LEFT, RIGHT, WATER = (111, 700, 432, 1070), (1568, 505, 1868, 1086), 1074     # on the copy 1920 wide

# k: cells for one pixel of the photograph; water: the waterline; row: first square, top, step, side
LAYOUT = {"square": dict(k=.066, water=44, dot=(1.3, 2.25), row=(5.15, 52.4, 2.17, 1.62)),
          "wide": dict(k=.043, water=26.2, dot=(1.1, 1.95), row=(5.15, 30, 2.17, 1.62))}


def side(b, part, x, water, k):
    """One half of the bridge, cut out of the sky, with its left edge at x."""
    im = tl.commons(NAME, WORK, 1920).crop(part)
    size = (round(im.size[0] * k * S), round(im.size[1] * k * S))
    im = im.resize(size, Image.LANCZOS)
    g = tl.soft(tl.lum(im), 2)
    if part is LEFT:                                              # the village beyond the bridge
        u, v = (round((n - m) * k * S) for n, m in ((372, LEFT[0]), (1030, LEFT[1])))
        g[v:, u:] = 1
    at = (round(x * S), round((water - (WATER - part[1]) * k) * S))
    for cut, c in ((.50, "s"), (.37, "m")):
        b.im.paste(b.p[c], at, Image.fromarray(((g < cut) * 255).astype(np.uint8)))


def dotted(b, pts, t, gap):
    """Square dots, evenly spaced along a line."""
    pts = np.asarray(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    n = max(round(d[-1] / gap), 1)
    for v in np.linspace(0, d[-1], n + 1):
        x, y = np.interp(v, d, pts[:, 0]), np.interp(v, d, pts[:, 1])
        b.box(x - t / 2, y - t / 2, t, t, "y")


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    k, water = at["k"], at["water"]
    xr = b.cols - (RIGHT[2] - RIGHT[0]) * k
    side(b, LEFT, 0, water, k)
    side(b, RIGHT, xr, water, k)
    b.box(0, water, b.cols, b.rows - water, "s")
    b.box(0, water - .15, b.cols, .45)
    left = lambda x, y: ((x - LEFT[0]) * k, water - (WATER - y) * k)
    right = lambda x, y: (xr + (x - RIGHT[0]) * k, water - (WATER - y) * k)
    bow = lambda p, q, dip: [(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + dip * 4 * u * (1 - u)) for u in np.linspace(0, 1, 60)]
    a, c = left(358, 752), right(1622, 845)                       # top chord
    e, f = left(446, 986), right(1560, 966)                       # bottom chord
    top, low = bow(a, c, 1.2), bow(e, f, -4.5 if shape == "square" else -3.4)
    dotted(b, top, *at["dot"]); dotted(b, low, *at["dot"])
    x, y, step, n = at["row"]
    for i in range(25):
        b.box(x + i * step, y, n, n, "m" if i < 20 else "y")
    return b.image()

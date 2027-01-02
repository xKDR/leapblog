"""Thumbnail for "Early trends in election results and financial trading" (2016-11-10).

Shows: a real television set of 1960 on counting day. On its screen two parties' seats cross back and forth all
morning, and only after noon, the dotted line, do they settle far apart. The winner gets a tick.

Yellow: the party that wins in the end.

Finding: the first results shown on television often mislead, and traders should not act on them. The article:
"This article is a plea to participants in financial markets to use early trends more carefully. Wait till
noon before believing what you are seeing."

The numbers: Uttar Pradesh, 2012. At 10 in the morning television gave the two parties 180 and 100 seats, and
in the end they had 225 and 50. Those two moments are drawn to scale; the swings before and between them are
illustrative.

The real picture: "Predicta television, Philco, Philadelphia PA, 1960", Museum für Angewandte Kunst Köln,
photograph by Daderot, 2015, CC0, Wikimedia Commons. Cut out and recoloured; the screen is drawn and the maker's
name is painted out. The set is American and stands for television in general.
https://commons.wikimedia.org/wiki/File:Predicta_television,_Philco,_Philadelphia_PA,_1960,_plastic,_sheet_steel,_glass,_wood_-_Museum_f%C3%BCr_Angewandte_Kunst_K%C3%B6ln_-_Cologne,_Germany_-_DSC09668.jpg
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/early-trends-in-election-results-and"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A Philco Predicta television set of 1960, Museum für Angewandte Kunst Köln. Photograph by Daderot, 2015, CC0, via Wikimedia "
          "Commons, changed.")
ALT = ("An old television set. On its screen a yellow line and a pale line cross several times, then settle far apart after a dotted "
       "line, and the yellow one ends in a tick.")

WORK = tl.CACHE / "early-trends-in-election-results-and"
S = tl.U * tl.SS
# outlines on the picture 960 wide: the head, its glass, the cabinet, the front of the cabinet
HEAD = [(138, 250), (152, 165), (200, 112), (300, 84), (440, 72), (580, 84), (690, 124), (738, 180), (748, 260), (742, 370), (716, 455),
        (655, 510), (560, 543), (430, 556), (300, 540), (215, 500), (166, 430), (146, 340)]
GLASS = [(187, 262), (199, 195), (238, 158), (330, 139), (450, 132), (575, 142), (662, 172), (697, 225), (705, 300), (697, 400), (668, 468),
         (600, 508), (450, 527), (310, 512), (240, 474), (206, 385)]
TOP = [(186, 477), (792, 477), (889, 617), (116, 622)]
FRONT = [(116, 622), (889, 617), (848, 790), (147, 799)]
LAYOUT = {"square": dict(k=63, x=.6, y=5.0), "wide": dict(k=38.6, x=12.2, y=1.0)}
# hours after the count began at 8, and the two parties' seats
HOURS = (0, .7, 1.35, 2, 2.9, 4.1, 5, 7)
WIN, LOSE = (75, 165, 70, 180, 95, 215, 225, 225), (140, 60, 165, 100, 150, 62, 50, 50)


def picture():
    """The photograph, from the cache when it is there: a redraw then needs no network."""
    kept = next((WORK / "sources").glob("commons-predicta-television*"), None)
    return Image.open(kept).convert("RGB") if kept else tl.commons(
        "File:Predicta television, Philco, Philadelphia PA, 1960, plastic, sheet steel, glass, wood - Museum für Angewandte Kunst Köln"
        " - Cologne, Germany - DSC09668.jpg", WORK, 1920)


def closed(pts, n=14):
    """A smooth closed curve through the points."""
    q = np.array(pts[-1:] + pts + pts[:2], float)
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    return [tuple(v) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])
            for v in .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)]


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p, k = b.p, at["k"] / 960
    X, Y = lambda u: at["x"] + u * k, lambda v: at["y"] + v * k
    put = lambda pts: [(X(u), Y(v)) for u, v in pts]
    # the photograph, inside the outline of the set
    im = picture()
    size = round(960 * k * S), round(960 * k * S * im.size[1] / im.size[0])
    im = im.resize(size, Image.LANCZOS)
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    for pts in (closed(HEAD), TOP, FRONT):
        d.polygon([(u * k * S, v * k * S) for u, v in pts], fill=255)
    g = tl.soft(tl.lum(im), 4)
    tone = tl.poster(g, (.20, .34, .60), (p["m"], tl.mix(p["m"], p["s"], .45), p["s"], p["q"]))
    b.im.paste(Image.fromarray(tl.clean(tone, 7)), (round(at["x"] * S), round(at["y"] * S)), mask)
    # aerial, rim and glass
    b.line(put([(774, 508), (832, 182)]), 7 * k, "m"); b.dot(X(832), Y(182), 8 * k, "m")
    b.poly(put(closed(HEAD)), "m")
    grow = lambda f: [(448 + (u - 448) * f, 328 + (v - 328) * f) for u, v in closed(HEAD)]
    b.poly(put(grow(.965)), "s")
    b.poly(put(closed(GLASS)), "m")
    # the count
    x0, x1, base, top = 236, 618, 462, 196
    U = lambda h: x0 + (x1 - x0) * h / HOURS[-1]
    V = lambda s: base - (base - top) * s / 240
    for i in range(15):                                                    # noon
        b.box(X(U(4) - 3.5), Y(178 + i * 21), 7 * k, 7 * k, "s")
    for seats, c, w in ((LOSE, "q", 11), (WIN, "y", 15)):
        b.line(put([(U(h), V(s)) for h, s in zip(HOURS, seats)]), w * k, c)
        b.dot(X(U(0)), Y(V(seats[0])), w * .5 * k, c)
    b.dot(X(U(7)), Y(V(50)), 11 * k, "q")
    cx, cy, u = X(U(7) + 24), Y(V(225)), 6.4 * k                           # the tick, in pixels
    b.dot(cx, cy, 36 * k, "y")
    for i, j in ((-3, .4), (-2, 1.4), (-1, 2.4), (0, 1.4), (1, .4), (2, -.6), (3, -1.6)):
        b.box(cx + (i - .5) * u, cy + (j - 1.6) * u, u * 1.02, u * 2, "m")
    return b.image()

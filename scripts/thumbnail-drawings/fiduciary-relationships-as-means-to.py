"""Thumbnail for "Fiduciary relationships as a means to protect privacy: Examining the use of the fiduciary concept in the
draft Personal Data Protection Bill, 2019" (2020-01-13).

Shows: two clasped hands from an old iron plate. One arm reaches out of a phone. On the phone's screen a shield is
only a dotted outline, and below the arm are the lines of data that a person hands over.

Yellow: the phone's screen: the data firm that we are asked to trust. The article: the Bill categorises "data
processing entities as \"data fiduciaries\" and individuals as \"data principals\"", and the authors find that such
firms need not, in general, act in our interest.

The real picture: clasped hands from an iron fire mark of the Mutual Fire Insurance Company of Germantown,
Philadelphia, after 1843. Unknown maker, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Fire_mark_for_Mutual_Fire_Insurance_Company_of_Germantown_and_Vicinity_in_Philadelphia,_Pennsylvania.jpg

Illustrative: the hands are American and cast in iron, and have nothing to do with India or with data. The phone,
the shield and the data are drawn. In the wide picture the plain left sleeve is drawn longer, by repeating its first
column of tones, so that the arm still comes in from the edge.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/01/fiduciary-relationships-as-means-to"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Clasped hands, from an iron fire mark of the Mutual Fire Insurance Company of Germantown, Philadelphia, after 1843. Unknown maker, public domain, via Wikimedia Commons, changed."
ALT = "Two clasped hands, one arm reaching out of a phone whose yellow screen carries a shield that is only a dotted outline."

WORK = tl.CACHE / "fiduciary-relationships-as-means-to"

MARK = "File:Fire mark for Mutual Fire Insurance Company of Germantown and Vicinity in Philadelphia, Pennsylvania.jpg"

# the two clasped hands on the iron plate, traced on a copy 2464 pixels wide
HANDS = [(380, 437), (550, 428), (715, 424), (738, 436), (760, 464), (880, 468), (1003, 463), (1030, 470), (1100, 448), (1170, 434), (1280, 428),
         (1420, 430), (1560, 438), (1650, 446), (1700, 432), (1740, 428), (2050, 428), (2070, 600), (2118, 906), (1960, 912), (1740, 908),
         (1700, 902), (1684, 880), (1722, 826), (1690, 822), (1630, 808), (1612, 826), (1555, 830), (1530, 848), (1440, 850), (1420, 868),
         (1320, 872), (1300, 892), (1240, 896), (1186, 872), (1180, 900), (1150, 917), (1105, 912), (1078, 882), (1040, 890), (1000, 880),
         (975, 852), (930, 852), (890, 826), (850, 828), (800, 818), (782, 796), (768, 800), (735, 862), (690, 916), (520, 922), (330, 914), (362, 670)]

CUTS = (.2, .29, .4)

def shield_pts(cx, top, w, h):
    """Outline of a shield: a top edge that rises to a small peak, and two curved sides that meet in a point."""
    def bow(p, q, r, n=24):
        return [tuple((1 - t) ** 2 * u + 2 * (1 - t) * t * v + t * t * o for u, v, o in zip(p, q, r)) for t in (i / n for i in range(n + 1))]
    half = bow((0, 0), (.2, .075), (.5, .075)) + bow((.5, .42), (.49, .8), (0, 1))
    r = [(cx + x * w, top + y * h) for x, y in half]
    return r + [(2 * cx - x, y) for x, y in reversed(r[1:-1])]

def dotted(b, pts, size, gap, k="m", close=True):
    pts = pts + pts[:1] if close else pts
    total = sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))
    n = round(total / gap)
    step, due, run = total / n, 0, 0
    for p, q in zip(pts, pts[1:]):
        d = math.dist(p, q)
        while d and due <= run + d + 1e-9 and n:
            t = (due - run) / d
            b.box(p[0] + (q[0] - p[0]) * t - size / 2, p[1] + (q[1] - p[1]) * t - size / 2, size, size, k)
            due += step; n -= 1
        run += d

# the scale of the whole group against the square, and the phone's top left corner
LAYOUT = {"square": (1, (36, 5)), "wide": (.63, (32, 1))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, S = b.p, tl.U * tl.SS
    k, (x, y) = LAYOUT[shape]
    X, Y = lambda u: x + u * k, lambda v: y + v * k          # cells of the square, measured from the phone's corner
    B = lambda u, v, w, h, c="m": b.box(X(u), Y(v), w * k, h * k, c)
    w, h = 23, 54                                               # the phone
    B(1, 0, w - 2, h); B(0, 1, w, h - 2)
    B(1.8, 4, w - 3.6, h - 9.6, "y")
    B(w / 2 - 3, 1.6, 6, .8, "s"); B(w / 2 - 1.5, h - 3.9, 3, 2, "s")
    dotted(b, shield_pts(X(w / 2), Y(6), 10.4 * k, 12 * k), .75 * k, 1.52 * k)
    for i in range(3):                                          # what a person hands over: lines of data
        for j in range(5 if i < 2 else 3):
            B(w / 2 - 5.9 + j * 2.5, 39.8 + i * 2.6, 1.5, 1.2)

    im = tl.commons(MARK, WORK)
    x0, y0, x1, y1 = 420, 400, 2045, 940
    f = im.size[0] / 2464
    wide = 57.2 * k * S
    q = wide / (x1 - x0)
    im = im.crop([round(v * f) for v in (x0, y0, x1, y1)]).resize((round(wide), round((y1 - y0) * q)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 8 * k)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([((u - x0) * q, (v - y0) * q) for u, v in HANDS], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(9 * k)).point(lambda v: 255 if v > 127 else 0)
    size = 13 if k == 1 else 9
    art = Image.fromarray(tl.clean(tl.poster(g, CUTS, (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), size))
    top = round(Y(28.2) * S - art.height / 2)
    left = round((X(-36) if k != 1 else 0) * S)             # where the photograph's own arm begins
    if left > 0:                                             # the sleeve, carried on to the edge
        cut = round(12 * S * k / 50)
        arm = lambda a: a.crop((cut, 0, cut + 1, a.height)).resize((left + cut, a.height), Image.NEAREST)
        long_art = Image.new("RGB", (left + art.width, art.height))
        long_mask = Image.new("L", long_art.size, 0)
        long_art.paste(art, (left, 0)); long_mask.paste(m, (left, 0))
        long_art.paste(arm(art), (0, 0)); long_mask.paste(arm(m), (0, 0))
        art, m, left = long_art, long_mask, 0
    rim = m.filter(ImageFilter.MaxFilter(13 if k == 1 else 9))  # a thin dark edge, so that the pale iron stands off the paper
    b.im.paste(p["m"], (left, top), rim)
    b.im.paste(art, (left, top), m)
    return b.image()

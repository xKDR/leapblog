"""Thumbnail for "A gap has opened up between the performance of listed and unlisted companies" (2020-01-10).

Shows: an old works with two tall chimneys, and the article's two lines of operating profit. They run together and
then part in 2012. In the square the lines are over the works; in the wide picture they are beside it.

Yellow: the gap since 2012. Unlisted companies are the upper line. The article: "The two lines look the same till
2012." And: "But from 2012 on, the two groups have diverged substantially."

The figures: read by eye off Figure 4 of the article (operating profit, log scale), March 1998 to March 2018, both
set to 1 in 2012. The drawing's scale is a plain one, not a log scale.

The real picture: the Revere Sugar Refinery, Boston, engraving by John A. Lowell and Co., published 1876, public
domain, Wikimedia Commons. Smoke, sky and yard are cut away.
https://commons.wikimedia.org/wiki/File:LOSSING(1876)_p179_REVERE_SUGAR_REFINERY,_BOSTON,_MA.jpg

Illustrative: the works is in Boston, not in India, and stands for companies in general.
"""
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/01/a-gap-has-opened-up-between-performance"
PAPER = "beige"
KIND = "real picture"
CREDIT = "The Revere Sugar Refinery, Boston. Engraving by John A. Lowell and Co., published in 1876, public domain, via Wikimedia Commons, changed."
ALT = "An old factory and two lines of profit that run together and then part, with the gap between them in yellow."

WORK = tl.CACHE / "a-gap-has-opened-up-between-performance"

WORKS = "File:LOSSING(1876) p179 REVERE SUGAR REFINERY, BOSTON, MA.jpg"

# operating profit, read off Figure 4 of the article, March 1998 to March 2018
UNLISTED = [332, 354, 395, 437, 655, 673, 899, 988, 1214, 1481, 1639, 1690, 1971, 2173, 2320, 2936, 3438, 3689, 4500, 4930, 5460]
LISTED = [383, 385, 444, 513, 496, 596, 693, 915, 1069, 1407, 1729, 1846, 2085, 2363, 2542, 2729, 2948, 2976, 2930, 3160, 3210]
Y12 = 14                                                    # the place of 2012 in both lists

# the works without its smoke, its sky and its yard, traced on the picture 2159 pixels wide
WORKS_EDGE = [(946, 768), (966, 688), (1030, 687), (1030, 668), (1040, 668), (1040, 687), (1140, 685), (1152, 702), (1250, 702), (1256, 462), (1252, 446),
              (1298, 446), (1295, 462), (1303, 680), (1345, 668), (1345, 654), (1372, 654), (1374, 664), (1386, 520), (1378, 506), (1424, 506), (1418, 520),
              (1424, 640), (1512, 654), (1514, 540), (1510, 525), (1538, 525), (1538, 566), (1560, 552), (1582, 562), (1594, 606), (1592, 752), (1648, 802),
              (1648, 1008), (946, 1008)]

# the works: width, middle and foot; the ground line: left, width; the lines: left, width, height of 1, cells to 1
LAYOUT = {"square": (35, 37, 58, (5, 54), (5.6, 52.8, 38.5, 13.7)),
          "wide": (27, 18, 32, (4, 56), (33, 26, 30, 11.6))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, S = b.p, tl.U * tl.SS
    W, middle, base, (gx, gw), (lx, lw, one, rise) = LAYOUT[shape]
    im = tl.commons(WORKS, WORK)
    k = im.size[0] / 2159
    x0, y0, x1, y1 = 940, 440, 1654, 988
    q = W * S / (x1 - x0)
    im = im.crop([round(v * k) for v in (x0, y0, x1, y1)]).resize((W * S, round((y1 - y0) * q)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 5 * W / 35)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([((u - x0) * q, (v - y0) * q) for u, v in WORKS_EDGE], fill=255)
    art = tl.clean(tl.poster(g, (.46, .58, .7), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"])), 9 if W == 35 else 7)
    b.im.paste(Image.fromarray(art), (round((middle - W / 2) * S), round(base * S) - art.shape[0]), m)
    b.box(gx, base, gw, 1, "m")

    X = lambda i: lx + i * lw / 20
    Y = lambda v: one - v * rise
    up = [(X(i), Y(v / UNLISTED[Y12])) for i, v in enumerate(UNLISTED)]
    low = [(X(i), Y(v / LISTED[Y12])) for i, v in enumerate(LISTED)]
    b.poly(up[Y12:] + low[:Y12 - 1:-1], "y")
    b.line(up, 1, "m"); b.line(low, 1, "m")
    x, a, z = X(20), up[-1][1], low[-1][1]                      # the gap, measured at the end
    n = 6 if shape == "square" else 5
    for i in range(1, n + 1):
        b.box(x - .5, a + 2.9 + (z - a - 4.9) * (i - 1) / (n - 1) - .5, 1, 1, "m")
    return b.image()

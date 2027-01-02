"""Watching markets work: The dramatic events of 8 November 2016 (4 December 2016).

Shows   Two real bolts of lightning in a black sky, striking together on the middle one of seven candlesticks.
        The struck one reaches far below its neighbours.
Yellow  The two bolts and the candlestick they hit. The bolts are the two pieces of news: the end of the 500 and
        1,000 rupee notes, and the election of Donald Trump.
Finding "On November 9th, 2016, Indian financial markets were asked to digest two major events." Of the
        share index: "On 9th morning, Nifty opened sharply down, reflecting both elements of news. By the
        time Nifty trading stopped, Nifty had remarkably come back to 8,432."
The real picture: "Lightning (3762199212)", two bolts at night, by John Fowler of Placitas, New Mexico,
2009 (the page does not say where), CC BY 2.0, Wikimedia Commons. The sky is made flat black. The left bolt is mirrored, the right one is
turned, and the two are brought together so that both strike one day.
https://commons.wikimedia.org/wiki/File:Lightning_(3762199212).jpg
Illustrative: the candlesticks are not drawn from the price data. They follow the course the article tells:
a slight rise, a sharp fall at the opening on the 9th with most of it won back by the close, and a lower
market by the end of the week.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/12/watching-markets-work-dramatic-events"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Two bolts of lightning. Photograph by John Fowler, 2009, CC BY 2.0, via Wikimedia Commons, changed.")
ALT = ("Two yellow bolts of lightning in a black sky strike the same candlestick of a share chart, which is "
       "yellow and reaches far below its neighbours.")

WORK = tl.CACHE / "watching-markets-work-dramatic-events"
S = tl.U * tl.SS
NAME = "File:Lightning (3762199212).jpg"
# each bolt on a copy 1280 wide: its box, then the point it strikes
LEFT = (30, 366, 440, 986), (58, 926)
RIGHT = (650, 606, 840, 1088), (762, 1076)
# the days: lowest and highest price, then the edges of the body (illustrative, in cells above the base line)
DAYS = ((9.6, 17.4, 11, 15.6), (11, 18.6, 12.6, 17), (11.8, 19.4, 13.4, 18), (.4, 16.4, 2, 13.6), (9.6, 17.6, 11.2, 16), (7.4, 15.4, 9, 13.8), (4.2, 12.4, 5.8, 10.8))


def bolt(b, which, x, y, k, flip=False, turn=0):
    """One bolt cut out of the photograph and laid down so that it strikes x, y; k cells for 100 of its pixels."""
    (x0, y0, x1, y1), (fx, fy) = which
    im = tl.commons(NAME, WORK, 1280).crop((x0, y0, x1, y1))
    g = tl.lum(im)
    g = tl.soft(np.clip((g - tl.soft(g, 22)) * 2.2, 0, 1), 1)            # the bolt without the glow of the cloud round it
    g = Image.fromarray(((g > .2) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    foot = max(((u, v) for u in range(g.size[0]) for v in range(g.size[1]) if g.getpixel((u, v))),
               key=lambda q: -abs(q[0] - fx + x0) - abs(q[1] - fy + y0))
    ImageDraw.floodfill(g, foot, 120)                                    # keep what hangs together with its foot
    g = g.point(lambda v: 255 if v == 120 else 0)
    n = 1400                                                             # a field with the foot of the bolt in its middle
    f = Image.new("L", (n, n), 0)
    f.paste(g, (n // 2 - (fx - x0), n // 2 - (fy - y0)))
    if flip:
        f = f.transpose(Image.FLIP_LEFT_RIGHT)
    f = f.rotate(turn, Image.BICUBIC)
    m = round(n * k / 100 * S)
    f = f.resize((m, m), Image.LANCZOS).filter(ImageFilter.GaussianBlur(7))
    f = f.crop((0, 0, m, m // 2 + round(.2 * S)))
    b.im.paste(b.p["y"], (round(x * S - m / 2), round(y * S - m / 2)), f.point(lambda v: 255 if v > 105 else 0))


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        dark, base, scale, step, w, k = 37, 59, 1, 7.6, 3.6, 7.2
    else:
        dark, base, scale, step, w, k = 19, 33.6, .66, 7.6, 3.2, 3.8
    b.box(0, 0, b.cols, dark)
    for i, (lo, hi, c, o) in enumerate(DAYS):
        x, ink = 32 + (i - 3) * step, "y" if i == 3 else "m"
        b.box(x - .45, base - hi * scale, .9, (hi - lo) * scale, ink)
        b.box(x - w / 2, base - o * scale, w, (o - c) * scale, ink)
    b.box(31.55, dark - .5, .9, base - 15 * scale - dark + .5, "y")
    bolt(b, LEFT, 31.9, dark, k, flip=True)
    bolt(b, RIGHT, 32.1, dark, k * 1.25, turn=-18)
    return b.image()

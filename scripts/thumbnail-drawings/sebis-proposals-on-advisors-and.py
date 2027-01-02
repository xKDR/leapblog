"""SEBI's proposals on advisors and distributors (22 November 2016).

Shows   Two speech bubbles that overlap. The black one holds a small share chart: a seller describing
        the fund he sells. The pale one has a tick in it: an adviser recommending one. A dotted line, the rule SEBI
        proposed, tries to run between them.
Yellow  The overlap, where describing a product already sounds like recommending it, so that no clean line
        can be drawn.
Finding Keeping sellers of funds from giving advice is hard, because the two run into each other: "one can
        think of several situations with descriptions of the product can be construed as product
        recommendation."
Illustrative: the bubbles, the chart and the tick are signs, not things in the article. The size of the
overlap measures nothing. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/11/sebis-proposals-on-advisors-and"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("Two overlapping speech bubbles, a black one holding a small share chart and a pale one holding a tick, with their overlap "
       "in yellow and a dotted line running down through it.")

S = thumblib.U * thumblib.SS


def bubble(b, x, y, w, h, tail, r=3.5):
    """The outline of a speech bubble as a mask: a box with round corners and a tail from its lower edge."""
    m = Image.new("L", b.im.size, 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], r * S, fill=255)
    d.polygon([(u * S, v * S) for u, v in tail], fill=255)
    return np.asarray(m) > 127


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        one, two = (5, 9, 33, 30), (26, 17, 33, 30)
        tails = [(10, 38), (19, 38), (10, 48)], [(45, 46), (54, 46), (54, 56)]
        mid, top, end = 32, 4, 59
        chart, tick = (9.6, 31.5, 1), [(41.9, 32.6), (46.4, 37.1), (54.6, 26.9)]
        tw = 2.8
    else:
        one, two = (6, 3, 31, 21), (27, 7, 31, 21)
        tails = [(11, 23), (18, 23), (11, 30)], [(46, 27), (53, 27), (53, 34)]
        mid, top, end = 32, 1, 35
        chart, tick = (10.4, 19, .78), [(41.9, 18), (45.9, 22), (53.1, 13)]
        tw = 2.4
    a, c = bubble(b, *one, tails[0]), bubble(b, *two, tails[1])
    im = np.array(b.im)
    im[a], im[c], im[a & c] = b.p["m"], b.p["s"], b.p["y"]
    b.ground(im)
    x, y, k = chart
    for i, (low, high, lo, hi) in enumerate(((0, 9, 2, 7), (3, 13, 5, 10.4), (6.4, 17, 8.6, 15))):   # what is being sold
        u = x + i * 4.9
        b.box(u + .95, y - high * k, .7, (high - low) * k, "g"); b.box(u, y - hi * k, 2.6, (hi - lo) * k, "g")
    b.line(tick, tw)                                                     # what is being recommended
    v = top
    while v < end - .4:                                                  # the line that is meant to part them, pale on the black
        y, x = round((v + .5) * S), round(mid * S)
        b.box(mid - .5, v, 1, 1, "g" if a[y, x] and not c[y, x] else "m")
        v += 2
    return b.image()

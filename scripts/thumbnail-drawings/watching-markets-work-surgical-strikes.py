"""Thumbnail for "Watching markets work: The `surgical strikes' of 29 September 2016" (2016-11-09).

Shows: a wall clock at a quarter past twelve, and below it share prices as candlesticks. A dotted line drops from
the clock to the moment when the prices fall. The pale dotted line is the level before the news.

Yellow: the one long candlestick, the fall when the news came out.

Finding: the market did not know beforehand, and it fell as soon as the news was given at 12:15. The article:
"There is no hint that news had leaked, ahead of time. Nifty and the near month futures fell sharply the moment
this news came out."

The time on the clock is the article's. The candlesticks are illustrative: they follow the story (steady, a sharp
fall, then calm) and not the real prices. That prices stayed below the old level is not checked. All is drawn here and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/watching-markets-work-surgical-strikes"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "A clock at a quarter past twelve. A dotted line runs from it to a long yellow candlestick, where share prices fall at once."

# each candlestick: top and bottom of the wick, top and bottom of the body, in cells below the top of the chart
BEFORE = [(2.2, 8.6, 3.8, 7.0), (1.2, 7.4, 2.6, 5.4), (2.4, 8.2, 3.6, 6.6), (.6, 6.6, 2.0, 5.0)]
FALL = (0, 24.6, 1.8, 22.6)
AFTER = [(18.4, 25.4, 20.6, 23.8), (17.4, 23.6, 18.8, 22.0), (18.6, 24.4, 19.8, 23.0), (17.0, 22.8, 18.4, 21.4)]
# clock: centre and radius; chart: top, scale; candles: middle, distance, width of a body
LAYOUT = {"square": dict(clock=(32, 17.4, 12.4), top=33.2, k=.98, step=6.3, body=3.7),
          "wide": dict(clock=(32, 10.3, 8), top=20.5, k=.51, step=4.8, body=2.1)}


def clock(b, x, y, r):
    b.dot(x, y, r, "m"); b.dot(x, y, r * .87, "s"); b.dot(x, y, r * .81, "g")
    for i in range(12):                                                    # square marks, longer at the quarters
        a = np.radians(i * 30)
        c, s = np.cos(a), np.sin(a)
        if i == 0:                                                         # the minute hand covers this one
            continue
        q = lambda u, v: (x + r * (u * c - v * s), y + r * (u * s + v * c))
        h, n = (.035, .52) if i % 3 == 0 else (.028, .62)
        b.poly([q(n, -h), q(.72, -h), q(.72, h), q(n, h)], "m")
    for deg, long, w in ((7.5, .40, .105), (90, .71, .075)):                # 12:15: the hour hand is a little past twelve
        a = np.radians(deg)
        u = np.array([np.sin(a), -np.cos(a)])
        b.line([tuple(np.array([x, y]) - u * r * .12), tuple(np.array([x, y]) + u * r * long)], r * w, "m")
    b.dot(x, y, r * .1, "m")


def candle(b, x, top, k, body, c, v):
    b.box(x - body * .1, top + v[0] * k, body * .2, (v[1] - v[0]) * k, c)
    b.box(x - body / 2, top + v[2] * k, body, (v[3] - v[2]) * k, c)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    (x, y, r), top, k, step, body = at["clock"], at["top"], at["k"], at["step"], at["body"]
    mid, d = x, .065 * r                                                   # the clock stands above the moment of the fall
    for i in range(2):
        b.box(mid - d / 2, y + r + d * (.95 + i * 1.8), d, d, "m")
    old = top + 4.9 * k                                                    # the level before the news
    u = mid + step * .62 + .4
    while u < mid + len(AFTER) * step + body / 2:
        b.box(u, old - d / 2, d, d, "s")
        u += d * 1.9
    for i, v in enumerate(BEFORE):
        candle(b, mid - (len(BEFORE) - i) * step, top, k, body, "m", v)
    for i, v in enumerate(AFTER):
        candle(b, mid + (i + 1) * step, top, k, body, "m", v)
    candle(b, mid, top, k, body * 1.25, "y", FALL)
    clock(b, x, y, r)
    return b.image()

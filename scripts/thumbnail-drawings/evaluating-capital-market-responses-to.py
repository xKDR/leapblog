"""Evaluating capital market responses to cybersecurity incidents in Indian listed companies (10 January 2024).

Shows   The article's own line of average cumulative abnormal returns for 48 incidents, from 45 days before the news to
        45 days after. An open padlock stands over the dotted line, which is the day of the news.
Yellow  What is lost after the news, measured from that day.
Finding "The average decrease in the first month after the event was 3.48%. At its lowest, the CAR was -8.06%."
Checked The line against the article's first figure (01-event-study-results-for-all-48-incidents.png) by eye. The article
        prints no table, so only the lowest point, -8.06, is an exact number.
Illustrative  The line is drawn in fifty steps. The article's wide confidence band is left out. The line was already
        falling before the news, as in the article's figure.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
import thumblib

FOLDER = "2024/01/evaluating-capital-market-responses-to"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A black line of share price returns falling in steps, with an open padlock over the day a cyber attack became news and the loss after that day filled in yellow."
# day from the news, cumulative abnormal return in per cent
CAR = ((-45, 0), (-42, 0), (-38, 1.7), (-34, 2.4), (-32, 1.6), (-29, 2.5), (-25, 0), (-20, 0), (-17, .6), (-13, -1), (-9, -.6),
       (-5, -2.4), (0, -1.3), (5, -3.3), (9, -2.8), (15, -2.5), (17, -3.6), (22, -4), (25, -4.9), (33, -5.1),
       (34.5, -4.6), (38, -5.4), (41, -5.7), (43, -8), (45, -8.06))
# left edge of the line, width of a step, height of zero, cells for one per cent, thickness of the line
# axis: left, top, foot, width    dotted line: x, from, to    padlock: left, top, unit
LAYOUT = {"square": ((8, 1, 28, 2.9, 2), (5, 6, 57.5, 55), (32.5, 26, 56), (27, 5, 1)),
          "wide": ((5.5, 1.13, 16, 1.65, 1.8), (2.5, 2, 32.5, 59.5), (33.25, 15, 31.5), (29.25, 1.25, .75))}


def padlock(b, x, y, u):
    """An open padlock, 12 by 17 units of u: the shackle is lifted and its right leg is short."""
    for i, j, w, h, k in ((3, 0, 6, 2, "m"), (2, 1, 2, 7, "m"), (8, 1, 2, 4, "m"), (0, 8, 12, 9, "m"),
                          (5, 10.5, 2, 2, "g"), (5.5, 12, 1, 2.5, "g")):
        b.box(x + i * u, y + j * u, w * u, h * u, k)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (x0, step, zero, k, thick), (ax, top, foot, long), (dx, d0, d1), lock = LAYOUT[shape]
    b.box(ax, top, 1.5, foot + 1.5 - top)
    b.box(ax, foot, long, 1.5)
    n = 50
    y = [round(zero - k * np.interp(-45 + 90 * (i + .5) / n, *zip(*CAR))) for i in range(n)]
    news = y[n // 2]
    for i in range(n // 2, n):                            # what is lost since the news
        b.box(x0 + i * step, news, step, max(0, y[i] - news) + thick - .1, "y")
    for i in range(n):
        a, c = sorted((y[i], y[i - 1] if i else y[i]))
        b.box(x0 + i * step, a, step, c - a + thick, "m")
    b.path([(dx, d0), (dx, d1)], "m", 1, 2)
    padlock(b, *lock)
    return b.image()

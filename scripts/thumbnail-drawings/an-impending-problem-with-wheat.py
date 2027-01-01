"""Thumbnail for "An impending problem with wheat inventories of the government" (2021-04-15).

Shows: six ears of wheat, each as tall as the government's stock at the end of a year: 8.1 million tonnes
in March 2017, then 13.7, 17.5, 24.3, 27.3, and 35.3 in March 2022. The dotted line is at 8 million.

Yellow: the last ear, the stock expected in March 2022. The article: "this yields a projection of closing
stock, on 31/March/2022, of 35 million MT", while "a buffer stock of 5 million MT to 8 million MT would
suffice". The six figures are in the article's table.

The heights are to scale. The last one is an estimate, and the picture does not say so. The number of
grains on an ear means nothing. The article's table opens 2020-21 with 24.7, though 2019-20 closes with
24.3; the picture uses the closing figure.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/04/an-impending-problem-with-wheat"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "Six ears of wheat, each taller than the one before, the last and tallest in yellow, far above a low dotted line."

STOCKS = (8.1, 13.7, 17.5, 24.3, 27.3, 35.3)            # million tonnes at the end of March, 2017 to 2022
NEEDED = 8.1                                             # the line: the 8 million tonnes of March 2017, the most a buffer needs


def ear(b, cx, foot, tiers, k, stem, s):
    """An ear of wheat: a stalk with pairs of grains, one tier after another, and a grain on top. s is its size."""
    step = 2.5 * s
    b.box(cx - .25 * s, foot - stem - tiers * step, .5 * s, stem + tiers * step, k)

    def grain(x, y, lean):
        pts = [(-np.sin(np.pi * t) * .95, -3.9 * t) for t in np.linspace(0, 1, 30)]
        pts += [(np.sin(np.pi * t) * .95, -3.9 * t) for t in np.linspace(1, 0, 30)]
        a = np.radians(lean)
        b.poly([(x + s * (u * np.cos(a) - v * np.sin(a)), y + s * (u * np.sin(a) + v * np.cos(a))) for u, v in pts], k)
    for i in range(tiers):
        y = foot - stem - i * step
        grain(cx - .55 * s, y, -33); grain(cx + .55 * s, y, 33)
    grain(cx, foot - stem - tiers * step + .5 * s, 0)


# the ground: its left, width, top and thickness; height of the last ear; size of an ear; first ear; distance between ears;
# the dots of the line, from each ear, and their size
LAYOUT = {"square": ((4, 56, 1.1), 57.5, 50.5, 1, 9, 9.2, (3.87, 5.33), .7),
          "wide": ((3, 58, 1), 32.6, 29.6, .7, 7.5, 9.8, (3.44, 4.9, 6.36), .64)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    (left, width, thick), foot, tall, s, first, pitch, dots, t = LAYOUT[shape]
    k = tall / STOCKS[-1]                                # cells to a million tonnes
    b.box(left, foot, width, thick, "m")
    for i in range(6):                                   # the line of 8 million tonnes, seen between the ears
        for dx in dots:
            if i < 5 or dx < 4:
                b.box(first + i * pitch + dx - t / 2, foot - NEEDED * k - t / 2, t, t, "m")
    for i, stock in enumerate(STOCKS):
        full = stock * k                                 # height of the whole plant
        tiers = max(2, round((full - (4 + 3.4) * s) / (2.5 * s))) if i else 2
        ear(b, first + i * pitch, foot, tiers, "y" if i == 5 else "m", full - 3.4 * s - tiers * 2.5 * s, s)
    return b.image()

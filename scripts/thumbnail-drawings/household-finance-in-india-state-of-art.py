"""Household finance in India: The state of the art, 2016 (16 October 2016).

Shows   An Indian kitchen spice box (masala dabba) seen from above, with its seven bowls. Four are full of
        what families keep their savings in: gold bars, a house, bank notes and coins. The three for shares,
        insurance and a pension hold only a faint dotted ring. In the wide picture the lid lies beside it.
Yellow  Gold, houses and cash, which families use in place of financial products.
Finding Many households stay out of formal finance and use other things in its place: "investment (using real
        estate or gold instead of financial products)".
Illustrative: the spice box stands for the household and is not in the article. The article gives no shares
        by product, so which bowls are full follows its words and not a count. All is drawn here, and no
        picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/10/household-finance-in-india-state-of-art"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A round Indian spice box seen from above. Four of its bowls are yellow and hold gold bars, a house, bank notes "
       "and coins. The other three, for shares, insurance and a pension, are empty dotted rings.")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    k = 1 if shape == "square" else .535
    cx, cy = (32, 32) if shape == "square" else (19.2, 18)
    at = lambda a, d: (cx + d * k * np.cos(np.radians(a)), cy + d * k * np.sin(np.radians(a)))
    Box = lambda x, y, w, h, c="m": b.box(x, y, w * k, h * k, c)
    if shape == "wide":                                                  # the lid
        x = 48.6
        b.dot(x, cy, 12.4); b.dot(x, cy, 11.8, "s"); b.dot(x, cy, 9.9); b.dot(x, cy, 9.6, "q")
        b.dot(x, cy, 2.9); b.dot(x, cy, 2.3, "s")
    b.dot(cx, cy, 26.6 * k); b.dot(cx, cy, 25.5 * k, "s"); b.dot(cx, cy, 24.2 * k); b.dot(cx, cy, 23.7 * k, "q")
    spots = [(cx, cy)] + [at(-90 + 60 * i, 15.8) for i in range(6)]
    for i, (x, y) in enumerate(spots):
        full = i == 0 or i % 2
        b.dot(x, y, 7.3 * k); b.dot(x, y, 6.55 * k, "y" if full else "g")
        if not full:
            b.ring(x, y, 5.3 * k, 22, .3 * k, "s")
    for dx, dy in ((-2.75, 1.9), (2.75, 1.9), (0, -1.5)):                # gold bars
        x, y = cx + dx * k, cy + dy * k
        b.poly([(x - 1.65 * k, y - 1.4 * k), (x + 1.65 * k, y - 1.4 * k), (x + 2.5 * k, y + 1.4 * k), (x - 2.5 * k, y + 1.4 * k)])
    x, y = spots[1]                                                      # a house
    b.poly([(x - 4.4 * k, y - .1 * k), (x, y - 4.1 * k), (x + 4.4 * k, y - .1 * k)])
    Box(x - 3.2 * k, y - .2 * k, 6.4, 3.9); Box(x - .8 * k, y + 1.3 * k, 1.6, 2.4, "y")
    x, y = spots[3]                                                      # bank notes
    for j in range(3):
        u, v = x + (-4.5 + j * .8) * k, y + (-3.4 + j * 1.5) * k
        Box(u - .4 * k, v - .4 * k, 8.2, 4.6, "y"); Box(u, v, 7.4, 3.8); Box(u + .5 * k, v + .5 * k, 6.4, 2.8, "y")
    b.dot(u + 3.7 * k, v + 1.9 * k, .85 * k)
    x, y = spots[5]                                                      # coins
    for dx, n in ((-2.4, 3), (2.4, 4)):
        for j in range(n):
            Box(x + (dx - 1.9) * k, y + (2.3 - j * 1.75) * k, 3.8, 1.25)
    x, y = spots[2]                                                      # shares
    for dx, top, h, lo, hi in ((-2.3, .1, 2, -1, 3), (0, -1.1, 2.2, -2.3, 2), (2.3, -2.2, 2, -3.2, .8)):
        Box(x + (dx - .2) * k, y + lo * k, .4, hi - lo, "m"); Box(x + (dx - .7) * k, y + top * k, 1.4, h, "m")
    x, y = spots[4]                                                      # insurance
    R = 3.2
    b.poly([(x + R * k * np.cos(t), y + .1 * k - R * k * np.sin(t)) for t in np.linspace(0, np.pi, 40)])
    for i in range(3):
        b.dot(x + (i - 1) * 2 * R / 3 * k, y + .2 * k, R / 3 * k, "g")
    Box(x - .22 * k, y - 3.7 * k, .44, 6.6); Box(x - 1.3 * k, y + 2.5 * k, 1.5, .44); Box(x - 1.3 * k, y + 1.9 * k, .44, .9)
    x, y = spots[6]                                                      # a pension: a year's calendar
    Box(x - 2.8 * k, y - 2.5 * k, 5.6, 5.2); Box(x - 2.3 * k, y - .9 * k, 4.6, 3.1, "g")
    for dx in (-1.5, 1.1):
        Box(x + dx * k, y - 3.2 * k, .5, 1.2)
    for i in range(3):
        for j in range(2):
            Box(x + (-1.75 + i * 1.35) * k, y + (-.35 + j * 1.25) * k, .8, .8)
    return b.image()

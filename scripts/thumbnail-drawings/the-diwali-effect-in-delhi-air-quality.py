"""The Diwali effect in Delhi air quality (28 October 2016).

Shows   A clay lamp (diya) at night with a firework bursting above it, in a sky full of specks of dust. The
        sky holds 340 grey specks, and the firework is made of 135 sparks: one each for a microgram of fine
        dust (PM2.5) in a cubic metre of air.
Yellow  The flame and the 135 sparks: what Diwali adds to air that is already bad.
Finding "The average particulate matter is 99 µg/m3 higher when we consider a two day Diwali, and 135 µg/m3
        when we consider a three day Diwali period", on top of a monthly average of "around 340".
Illustrative: 135 is the figure for one place, Anand Vihar; the other four places in the article gained less.
        The pattern of the specks is random. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/10/the-diwali-effect-in-delhi-air-quality"
PAPER = "black"
KIND = "drawn idea"
CREDIT = ""
ALT = "A clay lamp with a yellow flame at night, and above it a firework of yellow sparks in a sky full of grey specks of dust."

RAYS, ALONG, HAZE = 15, 9, 340                                           # 15 x 9 = 135 sparks


def smooth(pts, k=16):
    p = np.asarray(pts, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, k, endpoint=False)[:, None]
    return np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
                      for a, b, c, d in zip(q, q[1:], q[2:], q[3:])] + [p[-1:]])


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        bx, by, r0, r1, lx, ly, k, gap = 32, 21.2, 3.6, 16.8, 32, 51.6, 1, 1.75
    else:
        bx, by, r0, r1, lx, ly, k, gap = 44.2, 17.4, 3.2, 13.6, 16, 22, .84, 1.28
    to = lambda pts: [(lx + x * k, ly + y * k) for x, y in pts]
    sparks = []
    for i in range(RAYS):
        a = -np.pi / 2 + 2 * np.pi * i / RAYS
        for j in range(ALONG):
            d = r0 + (r1 - r0) * j / (ALONG - 1)
            sparks.append((bx + d * np.cos(a), by + d * np.sin(a) + (d / r1) ** 2 * .9, .24 + .4 * (j / (ALONG - 1)) ** 1.1))
    s = 1 if shape == "square" else .82
    rng, haze = np.random.default_rng(28), []
    while len(haze) < HAZE:                                              # the dust that is there already
        x, y = rng.uniform(1, b.cols - 1), rng.uniform(1, b.rows - 1)
        if abs(x - lx) < 15.5 * k and -12.5 * k < y - ly < 9 * k:
            continue
        if all((x - u) ** 2 + (y - v) ** 2 > gap ** 2 for u, v in haze) and all((x - u) ** 2 + (y - v) ** 2 > (gap * .8) ** 2 for u, v, _ in sparks):
            haze.append((x, y))
    for x, y in haze:
        b.dot(x, y, rng.choice([.2, .28, .36]) * s, "s")
    for x, y, r in sparks:
        b.dot(x, y, r * s * 1.15, "y")
    # the lamp: a shallow clay boat with raised ends, the wick in its middle
    under = smooth([(-14, -4.4), (-11.6, .6), (-6.6, 4.4), (0, 5.6), (6.6, 4.4), (11.6, .6), (14, -4.4)])
    brim = smooth([(14, -4.4), (8, -1.6), (0, -.6), (-8, -1.6), (-14, -4.4)])
    b.poly(to([*under, *brim]), "m")
    b.poly(to([(-4.6, 4.2), (4.6, 4.2), (5.6, 7.4), (-5.6, 7.4)]), "m")
    b.poly(to([*smooth([(-10.9, -.9), (-5, .9), (0, 1.3), (5, .9), (10.9, -.9)]), *smooth([(10.2, .3), (5, 2), (0, 2.4), (-5, 2), (-10.2, .3)])]), "g")
    flame = smooth([(0, -11.6), (1.7, -8.4), (3.3, -5.6), (2.9, -2.6), (0, -1.1), (-2.9, -2.6), (-3.3, -5.6), (-1.7, -8.4), (0, -11.6)])
    b.poly(to(flame), "y")
    inner = smooth([(0, -6.9), (1.1, -4.8), (1.1, -3.1), (0, -2.3), (-1.1, -3.1), (-1.1, -4.8), (0, -6.9)])
    b.poly(to(inner), "m")
    return b.image()

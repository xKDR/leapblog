"""Thumbnail for "Direct participation in the Indian equity market: First estimates of some basic facts" (2016-11-11).

Shows: a big woven egg basket with two eggs in it. The dotted outlines are the eggs that are not there. Each
egg carries a candlestick, the sign for a share.

Yellow: the two eggs, the few shares that a typical small investor owns.

Finding: the few Indians who own shares directly own very few different ones. The article: "Around 29% of
accounts hold just one known public equity ISIN, and more than 50% of accounts hold less than three known
public equity ISINs. This suggests a high degree of underdiversification."

Two eggs are right for "less than three". The number of dotted eggs is illustrative. All is drawn here and no
picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/direct-participation-in-indian-equity"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "A big woven basket with only two yellow eggs in it, each marked with a share price candlestick. Dotted outlines show the eggs that are missing."

# scale k, centre x, height of the rim
LAYOUT = {"square": dict(k=.98, cx=32, rim=37.1), "wide": dict(k=.61, cx=32, rim=21.2)}
EGG = (4.1, 5.5)
LOW, HIGH = (-13.8, -4.6, 4.6, 13.8), (-9.2, 0, 9.2)                     # where the eggs lie, in two layers


def egg(cx, cy, k, n=90):
    """An egg, narrower at the top."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    y = -np.cos(t)
    return [(cx + k * EGG[0] * np.sin(a) * (1 + .13 * v), cy + k * EGG[1] * v) for a, v in zip(t, y)]


def dotted(b, pts, k, gap=1.35, r=.3):
    """Square dots at even steps round a closed outline."""
    p = np.array(pts + pts[:1])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = round(d[-1] / (gap * k))
    for s in np.arange(n) * d[-1] / n:
        x, y = np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])
        b.box(x - r * k, y - r * k, 2 * r * k, 2 * r * k, "m")


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    k, cx, rim = at["k"], at["cx"], at["rim"]
    X = lambda u: cx + u * k
    Y = lambda v: rim + v * k
    half = lambda v: 22 - 5.5 * (v / 19) ** 1.5                            # the basket narrows towards its foot
    t = np.linspace(np.pi, 2 * np.pi, 90)                                  # the handle
    arch = lambda rx, ry: [(X(rx * np.cos(a)), Y(ry * np.sin(a))) for a in t]
    b.poly(arch(22, 30.4) + arch(19.6, 28)[::-1], "m")
    for u in HIGH:
        dotted(b, egg(X(u), Y(-16.6), k), k)
    for u in LOW:
        pts = egg(X(u), Y(-5.2), k)
        if abs(u) > 6:
            dotted(b, pts, k)
            continue
        b.poly(pts, "y")
        b.box(X(u - .3), Y(-9), .6 * k, 6.6 * k, "m"); b.box(X(u - 1.15), Y(-7.5), 2.3 * k, 3.6 * k, "m")
    # the weave: stakes in the middle shade, and long canes passing in front of every other stake
    side = np.linspace(0, 19, 30)
    b.poly([(X(-half(v)), Y(v)) for v in side] + [(X(half(v)), Y(v)) for v in side[::-1]], "s")
    rows, n, tall = 5, 7, 19 / 5
    for r in range(rows):
        v0, v1 = r * tall + .3, (r + 1) * tall - .1
        for c in range(-1, n + 1):
            f0, f1 = (c + (r % 2) * .5) / n * 2 - 1 + .025, (c + 1 + (r % 2) * .5) / n * 2 - 1 - .025
            f0, f1 = max(f0, -1), min(f1, 1)
            if f1 - f0 > .03:
                b.poly([(X(f0 * half(v0)), Y(v0)), (X(f1 * half(v0)), Y(v0)), (X(f1 * half(v1)), Y(v1)), (X(f0 * half(v1)), Y(v1))], "m")
    b.box(X(-23.2), Y(-1.2), 46.4 * k, 2.6 * k, "m")
    b.box(X(-17.4), Y(18.7), 34.8 * k, 1.7 * k, "m")
    return b.image()

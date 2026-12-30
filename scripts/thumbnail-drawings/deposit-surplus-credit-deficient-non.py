"""Is Kerala really credit-deficient? (2026-10-08)

Shows: the real hills, coast and outline of Kerala, with ten squares down the state and, in the
open sea, a stack of ten coins. Three of the squares arrive on dotted arcs from across the sea.
Yellow: three squares in ten and three coins in ten, the deposits of non-residents.
Finding: about three rupees in every ten deposited in Kerala's banks come from non-residents. The
article's table gives a non-resident share of 30.94 per cent for June 2026, and the text says that
"between 30 and 34 per cent throughout this panel consists of non-resident deposits".

Picture from: Mapzen terrain tiles on AWS (NASA SRTM and other open data) and the Natural Earth
outline of Kerala (public domain). No outer boundary of India is drawn.

Illustrative: where the squares sit and where the arcs begin. They do not mark towns or cities. The
arcs come from the west because the article says the savings were earned in the Gulf. The coin stack
was added at the editor's request.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/10/deposit-surplus-credit-deficient-non"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Terrain: Mapzen terrain tiles, from NASA SRTM and other open data. Outline of Kerala: Natural Earth."
ALT = ("A relief map of Kerala with ten squares down the state, three of them yellow and arriving on dotted arcs "
       "from across the sea, beside a stack of ten coins with three in yellow.")
WORK = thumblib.CACHE / "deposit-surplus-credit-deficient-non"


def coins(b, cx, foot, rx, thick, n=10, yellow=3):
    """A stack of n coins standing on `foot`, the top ones yellow. Clean, because a coin needs its curve."""
    ry, gap, s = rx * 0.2, 0.24, thumblib.U * thumblib.SS
    oval = lambda y, k: b.d.ellipse([(cx - rx) * s, (y - ry) * s, (cx + rx) * s, (y + ry) * s], fill=b.col(k))
    for i in range(n):
        low = foot - ry - i * thick
        k = "y" if i >= n - yellow else "m"
        if i:
            oval(low, "g")                                 # the line between this coin and the one below
        oval(low - gap, k)
        b.box(cx - rx, low - thick, 2 * rx, thick - gap, k)
        oval(low - thick, k)
    oval(low - thick, "g")
    oval(low - thick - gap, k)                             # the face of the top coin


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p, mix, square = b.p, thumblib.mix, shape == "square"
    t = thumblib.terrain(76.1 if square else 74.9, 10.45, 5 if square else 9.2, shape, WORK)
    inside = b.fit(t.mask(thumblib.outline("Kerala", WORK)).astype(np.float32)) > 0.5
    el = b.fit(t.el)
    land = el > 2
    base = np.zeros(el.shape + (3,), np.uint8)
    base[:] = p["g"]
    base[land] = p["q"]
    base[land & (el > 700)] = mix(p["q"], p["s"], 0.45)
    base[land & (el > 1500)] = mix(p["q"], p["s"], 0.8)
    kerala = inside & land
    base[kerala] = p["s"]
    for height, dark in ((120, 0.28), (700, 0.55), (1500, 0.8)):
        base[kerala & (el > height)] = mix(p["s"], p["m"], dark)
    b.ground(base)

    # ten squares, evenly spaced from north to south, each in the middle of the state at its height
    cell = thumblib.U * thumblib.SS
    ys, xs = np.nonzero(kerala)
    size, rim = (3, 0.4) if square else (1.8, 0.3)
    spots = []
    for r in np.linspace(ys.min() / cell + size + 0.2, ys.max() / cell - size - 1.2, 10):
        band = (ys > (r - 1) * cell) & (ys < (r + 1) * cell)
        spots.append((round(np.median(xs[band]) / cell - size / 2, 1), round(r - size / 2, 1)))
    yellow = (2, 5, 8)
    for i, west in zip(yellow, (2.5, 8.5, 14.5)):              # west: where the arc comes in, in the wide shape
        x, y = spots[i]
        if square:
            b.curve((-2, y - 9 + i * 0.6), (x - 14, y - 9), (x - 1.2, y + size / 2), "y", 0.8, 1.5)
        else:
            b.curve((-1, west), (x - 14, west), (x - 1.2, y + size / 2), "y", 0.6, 1.3)
    for i, (x, y) in enumerate(spots):
        b.box(x - rim, y - rim, size + 2 * rim, size + 2 * rim, "g")
        b.box(x, y, size, size, "y" if i in yellow else "m")

    if square:
        coins(b, 14, 61, 6, 1.2)
    else:
        coins(b, 11, 33.5, 5.6, 1.16)
    return b.image()

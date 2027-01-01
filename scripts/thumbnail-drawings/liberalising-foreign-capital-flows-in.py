"""Thumbnail for "Liberalising foreign capital flows in government debt: No time for incrementalism" (2020-04-23).

Shows   Teen Darwaza, the three-arched gate of Ahmedabad, with foreign money lined up at each arch. One arch is
        closed by a bar, for the route with a cap. One has a grille, for the route that locks money in for three
        years. One is open.
Yellow  The open arch and its money: the Fully Accessible Route, with no limit.
Finding "With the introduction of the FAR, there are now three routes under which FPIs may access the government
        debt market", each with its own conditions; the authors argue for "a single, well defined one".
Picture "Teen Darwaza 1880s", photograph attributed to Charles Lickfold, 1880s, public domain, Wikimedia Commons.
        https://commons.wikimedia.org/wiki/File:Teen_Darwaza_1880s.jpg
Illustrative  The gate stands for three ways in; Ahmedabad is not in the article. The people in front of the gate
        are painted out, a house that hides its right end is replaced by the left end turned round, and the
        battlements are redrawn. The number of notes means nothing.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/04/liberalising-foreign-capital-flows-in"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Teen Darwaza, Ahmedabad. Photograph attributed to Charles Lickfold, 1880s, public domain, via Wikimedia Commons, changed."
ALT = "An old three-arched gate with money at each arch: one barred, one with a grille, and the middle one open in yellow."

WORK = tl.CACHE / "liberalising-foreign-capital-flows-in"

ARCHES = [(88, 161, 288, 241, 125), (235, 349, 294, 239.5, 290), (425, 513, 306, 247, 469)]   # left, right, spring, top, x of the top


def arch(l, r, spring, top, c, foot):
    """A pointed arch as an outline, in pixels of the photograph."""
    q = np.linspace(0, math.radians(72), 30)
    u, v = (1 - np.cos(q)) / (1 - math.cos(q[-1])), np.sin(q) / math.sin(q[-1])
    one = [(l + (c - l) * a, spring - (spring - top) * b) for a, b in zip(u, v)]
    two = [(r - (r - c) * a, spring - (spring - top) * b) for a, b in zip(u, v)]
    return [(l, foot)] + one + two[::-1] + [(r, foot)]


def gate(b, x0, y0, k):
    """Teen Darwaza cut out of the photograph, in flat tones: px 48 to 549 of it, foot at y0; k cells to a pixel."""
    im = np.asarray(tl.commons("File:Teen Darwaza 1880s.jpg", WORK, None), np.float32).copy()
    # the people who stand in front of the stone: the stone just above them is laid over them
    for l, r, top, move in ((216, 238, 368, 44), (412, 428, 372, 46)):
        im[top:top + move, l:r] = im[top - move:top, l:r]
    im[238:412, 519:549] = im[234:408, 48:78][:, ::-1]        # a house hides the right end: the left end, turned round
    im = Image.fromarray(im.astype(np.uint8))
    big = 50 * k
    at = lambda pts: [((x0 + (x - 48) * k) * 50, (y0 + (y - 408) * k) * 50) for x, y in pts]
    g = tl.lum(im.resize((round(700 * big), round(534 * big)), Image.LANCZOS))
    g = (tl.soft(g, 4) - tl.soft(g, 130)) * 1.25 + .62 + (tl.soft(g, 130) - .55) * .35
    out = tl.clean(tl.poster(g, (.40, .53, .645), (b.p["m"], tl.mix(b.p["m"], b.p["s"], .6), b.p["s"], b.p["q"])), 9)
    m = Image.new("L", b.im.size, 0)
    d = ImageDraw.Draw(m)
    slope = lambda x: 152.5 + (x - 28) * .0155
    d.polygon(at([(48, slope(48) + 9), (549, slope(549) + 9), (549, 408), (48, 408)]), fill=255)
    step = 501 / 46
    for i in range(46):                                      # the battlements, evenly
        x = 48 + i * step
        y = slope(x)
        d.polygon(at([(x + .8, y + 10), (x + .8, y + 3), (x + step / 2, y), (x + step - .8, y + 3), (x + step - .8, y + 10)]), fill=255)
    lay = Image.new("RGB", b.im.size)
    lay.paste(Image.fromarray(out), (round((x0 - 48 * k) * 50), round((y0 - 408 * k) * 50)))
    b.im.paste(lay, (0, 0), m)
    b.d = ImageDraw.Draw(b.im)
    return lambda pts: [(x / 50, y / 50) for x, y in at(pts)]


def note(b, cx, y, w, h, k, side=.31):
    """A banknote."""
    b.box(cx - w / 2, y, w, h, "m")
    b.box(cx - w / 2 + .55, y + .55, w - 1.1, h - 1.1, k)
    b.dot(cx, y + h / 2, h * .21, "m")
    for s in (-1, 1):
        b.box(cx + s * w * side - .3, y + h / 2 - .3, .6, .6, "m")


K0 = 54 / 501                                                # cells to a pixel of the photograph in the square
# the gate's left, foot and scale; the top of the first note, their width, height and step down
LAYOUT = {"square": (5, 38.5, K0, 42.6, 8.6, 3.9, 4.9), "wide": (64 / 2 - 501 * .103 / 2, 29, .103, 31.7, 7, 3, 0)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    x0, foot, k, ny, nw, nh, step = LAYOUT[shape]
    z = k / K0
    at = gate(b, x0, foot, k)
    for a, c in zip(ARCHES, "mym"):
        b.poly(at(arch(*a, 408)), c)
    X = lambda x: at([(x, 0)])[0][0]
    Y = (lambda y: y) if shape == "square" else (lambda y: foot - (38.5 - y) * z)   # a height in the square's cells
    l, r = X(425), X(513)                                    # right: a grille
    n, t = 4, .75 * z
    for i in range(1, n + 1):
        x = l + (r - l) * i / (n + 1)
        top = Y(23.1) if i in (1, 4) else Y(21.9)
        b.box(x - t / 2, top + .6 * z, t, foot - top - .6 * z, "g")
    for y in (25.6, 29.9, 34.2):
        b.box(l, Y(y), r - l, t, "g")
    l, r = X(88) - 2.6 * z, X(161) + 2.6 * z                 # left: a striped bar across the way
    b.box(l - z, Y(28.6), r - l + 2 * z, 5.8 * z, "g")
    b.box(l - .5 * z, Y(29.1), r - l + z, 4.8 * z, "m")
    b.box(l, Y(29.6), r - l, 3.8 * z, "g")
    w = (r - l) / 7
    for i in (1, 3, 5):
        b.poly([(l + i * w + .9 * z, Y(29.6)), (l + (i + 1) * w + .9 * z, Y(29.6)),
                (l + (i + 1) * w - .9 * z, Y(33.4)), (l + i * w - .9 * z, Y(33.4))], "m")
    b.box(x0, foot, 501 * k, 1.3 * z, "m")
    for cx, c in ((X(124.5), "g"), (X(292), "y"), (X(469), "g")):
        for j in range(3):
            if shape == "square":
                note(b, cx, ny + j * step, nw, nh, c)
            else:                                            # wide: the three side by side under their arch
                note(b, cx + (j - 1) * 5.2, ny, 4.8, nh, c, .27)
    return b.image()

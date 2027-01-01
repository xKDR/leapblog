"""Thumbnail for "RBI vs. Covid-19: Understanding the announcements of March 27" (2020-04-07).

Shows: an old steam fire engine throws a jet of coins at the virus, and the jet falls short.

Yellow: the coins, the money that the Reserve Bank of India put into the banks.

Finding: money is not what stops banks from lending; they cannot judge the risk. The article: "In these
circumstances, giving them liquidity, exhorting them, coming up with any number of subsidy schemes, will
not work."

The real picture: Amoskeag double plunger steam fire engine, class II, from a print of the Amoskeag
Manufacturing Company, 1874, public domain, Wikimedia Commons. The ground shading and lettering are cut
away; the hose, nozzle, coins and virus are drawn.
https://commons.wikimedia.org/wiki/File:Amoskeag_Double_Plunger_Steam_Fire_Engine,_Class_II,_1874.jpg

Illustrative: the engine is American and stands for any emergency response. The number of coins is not a
figure. The virus is a sign for Covid-19, not a drawing from a microscope.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/04/rbi-vs-covid-19-understanding"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Amoskeag steam fire engine, from a print of the Amoskeag Manufacturing Company, 1874, public domain, via Wikimedia Commons, changed."
ALT = "An old steam fire engine throws a jet of yellow coins towards a virus, and the jet falls short."

WORK = tl.CACHE / "rbi-vs-covid-19-understanding"
VIRUS = 12                                                                # spikes

# the engine only, in pixels of the 760-wide copy: the ground shading and the lettering go white
ENGINE = [(78, 312), (185, 308), (168, 262), (176, 222), (228, 226), (232, 165), (262, 160), (262, 104), (278, 104), (280, 152), (300, 146),
          (310, 96), (328, 96), (328, 200), (346, 190), (344, 120), (360, 104), (360, 78), (368, 46), (390, 46), (398, 82), (398, 108),
          (420, 140), (446, 128), (466, 100), (460, 52), (535, 52), (532, 118), (560, 120), (584, 134), (584, 198), (620, 192), (660, 220),
          (682, 280), (678, 330), (650, 380), (620, 400), (594, 405), (570, 398), (545, 378), (530, 366), (505, 384), (475, 388), (446, 376), (424, 350), (398, 340), (388, 362),
          (374, 392), (352, 412), (328, 425), (305, 428), (280, 424), (255, 408), (242, 392), (226, 408), (206, 412), (178, 396), (150, 362), (138, 340), (78, 328)]

# drawing pixels to a pixel of the engine's copy; its left edge and foot in drawing pixels (None: centred);
# the virus; the hose's points; the nozzle's mouth and heading; the jet's three points, its coins and their size
LAYOUT = {"square": (4.1, None, 250, (50, 15, 6.2), [(24.5, 41), (20, 41.5), (14, 41), (10, 37), (9.6, 32), (11.2, 27.5)],
                     (11, 28), (.34, -.94), ((13.9, 19.6), (19.5, 1), (38, 20)), 8, 1.9),
          "wide": (2.9, 500, 90, (52.6, 13.5, 6.2), [(22.4, 21.4), (19.2, 21.75), (14.9, 21.4), (12.1, 19), (11.8, 16.5), (12.9, 13.9)],
                   (12.8, 14.2), (.38, -.925), ((16.2, 5.9), (28, -2), (39.6, 13)), 8, 1.75)}


def virus(b, x, y, r, k="m", hole="g"):
    for i in range(VIRUS):
        a = math.tau * (i + .5) / VIRUS
        c, s = math.cos(a), math.sin(a)
        b.line([(x + r * .9 * c, y + r * .9 * s), (x + r * 1.3 * c, y + r * 1.3 * s)], r * .11, k)
        b.dot(x + r * 1.36 * c, y + r * 1.36 * s, r * .13, k)
    b.dot(x, y, r, k)
    for u, v, t in ((-.35, -.35, .2), (.35, -.2, .15), (.05, .38, .2), (-.45, .3, .1), (.1, -.62, .1)):
        b.dot(x + u * r, y + v * r, t * r, hole)


def engine(k):
    """The fire engine at k times its size, as darkness from 0 to 1."""
    im = tl.commons("File:Amoskeag Double Plunger Steam Fire Engine, Class II, 1874.jpg", WORK, 1920).convert("L")
    keep = Image.new("L", im.size, 0)
    ImageDraw.Draw(keep).polygon(ENGINE, fill=255)
    im = Image.composite(im, Image.new("L", im.size, 255), keep).crop((76, 44, 686, 438))
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(k * .55))
    return np.clip((.56 - np.asarray(im, np.float32) / 255) / .2, 0, 1)[..., None]


def draw(shape):
    b = tl.Board(shape, PAPER)
    k, left, foot, (vx, vy, vr), hose, (nx, ny), u, (p0, p1, p2), coins, cr = LAYOUT[shape]
    ink = engine(k)
    W, H = b.im.size
    x0, y0 = (W - ink.shape[1]) // 2 if left is None else left, H - ink.shape[0] - foot
    arr = np.asarray(b.im).copy()
    part = arr[y0:y0 + ink.shape[0], x0:x0 + ink.shape[1]]
    part[:] = (part * (1 - ink) + np.array(b.p["m"]) * ink).astype(np.uint8)
    b.ground(arr)
    virus(b, vx, vy, vr)
    hose = [tuple(q) for q in tl.drawing_tools().smooth(hose)]
    for r, c in ((1.15, "g"), (.75, "m")):
        for (x, y), (x2, y2) in zip(hose, hose[1:]):
            for t in np.linspace(0, 1, 8):
                b.dot(x + (x2 - x) * t, y + (y2 - y) * t, r, c)
    v = (-u[1], u[0])                                                     # the nozzle
    at = lambda l, w: (nx + l * u[0] + w * v[0], ny + l * u[1] + w * v[1])
    b.poly([at(0, -1.5), at(0, 1.5), at(1.4, 1.5), at(6, .75), at(6, -.75), at(1.4, -1.5)], "m")
    arc = [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],     # the jet: even steps along the arc
            (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, 600)]
    run = np.r_[0, np.cumsum([math.dist(*q) for q in zip(arc, arc[1:])])]
    for i in range(coins):
        x, y = arc[int(np.argmin(abs(run - run[-1] * i / (coins - 1))))]
        b.dot(x, y, cr, "m"); b.dot(x, y, cr - .4, "y"); b.box(x - .4, y - .4, .8, .8, "m")
    return b.image()

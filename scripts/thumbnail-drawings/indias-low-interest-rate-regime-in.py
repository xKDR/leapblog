"""Thumbnail for "India's low interest rate regime in litigation" (2020-03-11).

Shows: a real hourglass beside two stacks of coins. The short stack is the interest a court awards, the
tall one what borrowing would have cost.

Yellow: the sand, which is time, and the six coins that the losing side keeps by waiting. The article:
"Every year that a losing defendant is able to delay the eventual judgment, she makes a notional profit.
This profit is the difference between the rate at which the party can borrow from the market and the
rate awarded by the court at the end of the litigation."

The real picture: an hourglass, photograph by John Morgan, 2008, CC BY 2.0, Wikimedia Commons. Cut out
along outlines read off by hand, put in flat tones, its sand and neck drawn again.
https://commons.wikimedia.org/wiki/File:Hourglass_with_sand.jpg

Illustrative: the article gives no rates in numbers, so the four and ten coins measure nothing. Nothing
in the picture shows a court.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/03/indias-low-interest-rate-regime-in"
PAPER = "beige"
KIND = "real picture"
CREDIT = "An hourglass. Photograph by John Morgan, 2008, CC BY 2.0, via Wikimedia Commons, changed."
ALT = "An hourglass with yellow sand beside a short stack of four coins and a tall stack of ten, the top six in yellow."

WORK = tl.CACHE / "indias-low-interest-rate-regime-in"

LEFT = [(345, 350), (312, 400), (291, 490), (305, 590), (340, 680), (385, 780), (435, 860), (474, 930), (480, 1010), (460, 1090),
        (410, 1190), (360, 1290), (325, 1370), (309, 1450), (322, 1540), (365, 1612), (420, 1605), (458, 1565)]
RIGHT = [(990, 350), (1025, 410), (1042, 490), (1025, 590), (990, 660), (940, 760), (880, 850), (836, 930), (836, 1020), (860, 1090),
         (910, 1180), (960, 1280), (1008, 1370), (1027, 1450), (1010, 1530), (955, 1592), (890, 1570), (858, 1525)]
UP, DOWN = (615, 683, 238), (626, 1243, 224)                 # the two bulbs: centre and radius, in pixels of the copy 1280 wide


def spline(pts, k=12):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for u in np.linspace(0, 1, k, endpoint=False):
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * u + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * u * u
                                   + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * u ** 3) for i in (0, 1)))
    return out + [pts[-1]]


def hourglass(p):
    """The hourglass cut out of its photograph, in flat tones, with its sand in yellow."""
    im = tl.commons("File:Hourglass with sand.jpg", WORK, 1280)
    g = tl.soft(tl.lum(im), 3)
    w, h = im.size
    new = lambda: Image.new("L", (w, h), 0)
    def thick(d, pts, t):
        pts = spline(pts)
        for x, y in pts:
            d.ellipse([x - t, y - t, x + t, y + t], fill=255)
    metal = new(); d = ImageDraw.Draw(metal)
    for arm in (LEFT, RIGHT):
        thick(d, arm, 23)
    thick(d, [(345, 352), (410, 358), (450, 392), (440, 425)], 21); thick(d, [(990, 352), (915, 358), (870, 390), (880, 415)], 21)
    for x, y, r in ((376, 234, 36), (533, 210, 30), (942, 221, 34)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    d.ellipse([208, 234, 1024, 300], fill=255); d.rounded_rectangle([208, 264, 1024, 334], 30, fill=255)
    d.polygon([(532, 330), (694, 330), (694, 402), (724, 450), (508, 450), (532, 402)], fill=255)
    d.ellipse([246, 1462, 1008, 1712], fill=255)
    d.rectangle([540, 1490, 694, 1590], fill=255)
    glass = new(); d = ImageDraw.Draw(glass)
    for x, y, r in (UP, DOWN):
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    for (cx, cy, r), side in ((UP, 1), (DOWN, -1)):          # the neck, meeting each bulb at a tangent
        ends = []
        for px, turn in ((600, 1), (646, -1)):
            far, at = math.dist((px, 968), (cx, cy)), math.atan2(968 - cy, px - cx)
            a = at + side * turn * math.acos(r / far)
            ends += [(px, 968), (cx + r * math.cos(a), cy + r * math.sin(a))]
        d.polygon([ends[0], ends[1], (cx, cy), ends[3], ends[2]], fill=255)
    inner = glass.filter(ImageFilter.MinFilter(15))
    M, G, I = (np.asarray(x) > 127 for x in (metal, glass, inner))
    out = np.zeros((h, w, 3), np.uint8); out[:] = p["g"]
    tone = tl.poster(g, (.3, .52, .74), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"]))
    out[M] = tone[M]
    out[G] = p["m"]
    shine = tl.poster(g, (.8,), (p["q"], p["g"]))
    out[I] = shine[I]
    tone[1455:1600, 536:698] = p["m"]           # the collar under the glass
    out[M & ~G] = tone[M & ~G]
    sand = new(); d = ImageDraw.Draw(sand)
    d.polygon(spline([(360, 590), (420, 560), (490, 549), (570, 556), (660, 588), (760, 645), (860, 730)]) + [(860, 760), (800, 900), (700, 960), (630, 985), (610, 985), (520, 960), (400, 900)], fill=255)
    S = (np.asarray(sand) > 127) & I
    out[S] = p["y"]
    X = np.arange(w)[None, :]; Y = np.arange(h)[:, None]
    pile = I & (Y > 1330 + np.abs(X - 626) ** 1.35 * .055) & (Y > 1100)
    out[pile] = p["y"]
    out = tl.clean(out, 7)
    d2 = Image.fromarray(out); dd = ImageDraw.Draw(d2)
    for i in range(7):                                       # the sand that falls
        y = 1010 + i * 46
        dd.rectangle([616, y, 636, y + 20], fill=p["y"])
    return d2, Image.fromarray(((M | G) * 255).astype(np.uint8))


# the hourglass: left, top and height in drawing pixels; the coins: left of each stack, their foot, and how wide a coin is to its height
LAYOUT = {"square": (310, 300, 2600, (37, 48.6), 58, 1, 3.25),
          "wide": (350, 100, 1600, (28.5, 44.5), 34, 1.4, 3.2)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    left, top, h, xs, foot, e, pitch = LAYOUT[shape]
    art, m = hourglass(b.p)
    box = (200, 165, 1075, 1722)
    art, m = art.crop(box), m.crop(box)
    size = (round(h * art.width / art.height), h)
    b.im.paste(art.resize(size, Image.LANCZOS), (left, top), m.resize(size, Image.LANCZOS))
    def stack(x, n, low):
        for i in range(n):
            y = foot - (i + 1) * pitch
            face, slot = ("m", "s") if i < low else ("y", "m")
            b.box(x + .6 * e, y, 8.8 * e, 2.55, face); b.box(x, y + .5, 10 * e, 1.55, face)
            for j in range(4):
                b.box(x + 1.7 * e + j * 1.95 * e, y + .85, .8 * e, .85, slot)
    stack(xs[0], 4, 4); stack(xs[1], 10, 4)
    return b.image()

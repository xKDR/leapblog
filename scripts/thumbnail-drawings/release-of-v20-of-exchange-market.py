"""Thumbnail for "Release of v2.0 of the exchange market pressure dataset associated with PFM 2017" (2020-04-06).

Shows: a real coin under pressure. A large arrow pushes it, a stepped block holds it, and a dotted arc
marks where it stood before: it has moved only a little. In the square the push comes from above; in the
wide picture from the left.

Yellow: the arrow, the whole pressure on the currency, which the small movement does not show.

Finding: exchange market pressure is the total pressure on the exchange rate. The article: "some part of
which is visible as the change in the exchange rate, and the remainder is resisted by currency trading of
the central bank". The new release covers 135 countries.

The real picture: a one dollar (yuan) coin of China, 1914, reverse. Photograph by Justine Philip, Museums
Victoria, public domain, Wikimedia Commons. The white around the coin is cut away.
https://commons.wikimedia.org/wiki/File:Yuan_Shikai_Dollar_Year_3_Reverse.jpg

Illustrative: the coin is not money of today; China is one of the 135 countries. The sizes of the arrow,
the movement and the block measure nothing.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/04/release-of-v20-of-exchange-market"
PAPER = "beige"
KIND = "real picture"
CREDIT = "One dollar coin of China, 1914. Photograph by Justine Philip, Museums Victoria, public domain, via Wikimedia Commons, changed."
ALT = "An old silver coin of China pushed by a large yellow arrow against a stepped block, moved a little from where it stood."

WORK = tl.CACHE / "release-of-v20-of-exchange-market"


def real_coin(b, x, y, r):
    """The silver dollar of China, 1914, in flat tones, r cells in radius."""
    im = tl.commons("File:Yuan Shikai Dollar Year 3 Reverse.jpg", WORK, 1920).resize((1920, 1908), Image.LANCZOS)
    cx, cy, half = 958, 957, 850                                          # the coin in the picture
    n = round(2 * r * 50)
    im = tl.crop(im, cx, cy, half).resize((n, n), Image.LANCZOS)
    g = tl.lum(im)
    yy, xx = np.mgrid[:n, :n]
    g[(xx - n / 2) ** 2 + (yy - n / 2) ** 2 > (n * .485) ** 2] = .5          # the white around it would darken the rim
    even = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(n * .06)), np.float32) / 255
    g = tl.soft(np.clip(.5 + (tl.soft(g, 2.5) - even) * 1.6, 0, 1), 2)     # the light evened out, so the relief shows
    p = b.p
    out = tl.clean(tl.poster(g, (.33, .43, .60), (p["m"], tl.mix(p["m"], p["s"], .6), p["s"], p["q"])), 9)
    m = Image.new("L", (n * 2, n * 2), 0)
    ImageDraw.Draw(m).ellipse([8, 8, 2 * n - 8, 2 * n - 8], fill=255)
    b.im.paste(Image.fromarray(out), (round((x - r) * 50), round((y - r) * 50)), m.resize((n, n), Image.LANCZOS))


def draw(shape):
    b = tl.Board(shape, PAPER)
    wide = shape == "wide"
    # the coin's centre and radius
    x, y, r = (34.65, 18, 14.6) if wide else (32, 36.6, 15.5)
    if wide:                                                              # the same drawing turned a quarter: down is right
        P = lambda u, v: (x + (v - 36.6) * s, y - (u - 32) * s)
        s = r / 15.5
    else:
        P = lambda u, v: (u, v)
        s = 1

    def box(u, v, w, h, k):
        (a, c), (d, e) = P(u, v), P(u + w, v + h)
        b.box(min(a, d), min(c, e), abs(d - a), abs(e - c), k)

    for i in range(-6, 7):                                                # where it stood before
        a = math.radians(-90 + i * 9.8)
        if abs(i) > 1:
            b.dot(*P(32 + 15.5 * math.cos(a), 36.6 - 2.9 + 15.5 * math.sin(a)), .38 * s, "m")
    b.dot(x, y, r + .7 * s, "g"); b.dot(x, y, r, "m")
    real_coin(b, x, y, r - .8 * s)
    for k, o in (("g", .8), ("y", 0)):
        box(32 - 5 - o, 3.5 - o, 10 + 2 * o, 10.1 + o, k)
        b.poly([P(32 - 9.8 - 2.2 * o, 13.5 - o), P(32 + 9.8 + 2.2 * o, 13.5 - o), P(32, 20.2 + .6 * o)], k)
    for i in range(4):                                                    # the block that holds it
        box(32 - 7 - i * 3.4, 52.9 + i * 1.9, 14 + i * 6.8, 2, "m")
    return b.image()

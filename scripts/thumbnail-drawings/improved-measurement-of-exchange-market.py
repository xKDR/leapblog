"""Improved measurement of Exchange Market Pressure (EMP) (27 May 2017).

Shows   An engineer's vice from an old handbook, screwed tight on a coin. The coin does not move, and a row
        of squares runs level on both sides of it: the exchange rate that seems to stand still.
Yellow  The coin, a currency under pressure that its price does not show.
Finding A steady exchange rate can hide a currency under strain, because the central bank is trading to hold
        it: "There was a lot of pressure on the currency to appreciate. What we see, as zero or small
        negative returns, understates the true story." The new measure estimates that unseen pressure.
The real picture: "Fitter's vice (Parkinson's Perfect)", an engraving in Rankin Kennedy, The Book of the
Motor Car, 1912, public domain, Wikimedia Commons. Recoloured, with the maker's name painted over.
https://commons.wikimedia.org/wiki/File:Fitter%27s_vice_(Parkinson%27s_Perfect).jpg
Illustrative: the coin is drawn, is no real country's coin, and the vice stands for pressure. The level
row is a sign for a fixed rate and not data from the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/05/improved-measurement-of-exchange-market"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A fitter's vice. Engraving from The Book of the Motor Car by Rankin Kennedy, 1912, public domain, via Wikimedia Commons, changed.")
ALT = "An old engraving of a heavy iron vice, its jaws closed on a yellow coin."

WORK = tl.CACHE / "improved-measurement-of-exchange-market"
S = tl.U * tl.SS
NAME = [(152, 132), (216, 132), (216, 190), (152, 190)]                   # where the maker's name was, on the engraving
FRONT = [(100, 30), (222, 30), (222, 84), (196, 88), (168, 110), (100, 130)]  # the near jaw, which covers the coin's edge

# the wooden bench under it is taken off the engraving (UNDER) and drawn again as one flat shape (BENCH)
UNDER = [(112, 247), (164, 243), (177, 259), (213, 276), (256, 288), (330, 290.5), (386, 283), (412, 262), (442, 254),
         (492, 252), (505, 240), (505, 208), (560, 200), (560, 367), (112, 367)]
BENCH = [(118, 240), (232, 352), (556, 258), (470, 190), (200, 190)]

# vice: left, top and width of the engraving (559 wide); coin: centre on the engraving and radius in cells;
# rate: the two runs of squares, from and to
LAYOUT = {"square": dict(vice=(4.4, 20.6, 55.4), coin=(233, 8, 9.2), rate=((4.5, 16.5), (40.5, 60.5))), "wide": dict(vice=(14.5, 10.2, 34.6), coin=(233, 8, 5.9), rate=((4, 20.5), (37, 60)))}


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p = b.p
    left, top, wide = at["vice"]
    im = tl.commons("File:Fitter's vice (Parkinson's Perfect).jpg", WORK, None)
    k = wide * S / im.size[0]                                             # engraving pixels to picture pixels
    ImageDraw.Draw(im).polygon(NAME, fill=(20, 20, 20))
    size = (round(im.size[0] * k), round(im.size[1] * k))
    big = im.convert("L").resize(size, Image.LANCZOS)
    g = tl.soft(np.asarray(big, np.float32) / 255, k * .42)
    tone = tl.poster(g, (.42, .66), (p["m"], p["s"], p["q"]))
    solid = Image.fromarray(((g < .8) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
    hole = Image.new("L", (size[0] + 2, size[1] + 2), 0)
    hole.paste(solid, (1, 1))
    ImageDraw.floodfill(hole, (0, 0), 90)
    mask = Image.fromarray(((np.asarray(hole)[1:-1, 1:-1] != 90) * 255).astype(np.uint8))
    ImageDraw.Draw(mask).polygon([(x * k, y * k) for x, y in UNDER], fill=0)
    tone = Image.fromarray(tone)
    corner = (round(left * S), round(top * S))
    b.poly([(left + x * k / S, top + y * k / S) for x, y in BENCH], "s")
    b.im.paste(tone, corner, mask)
    cx, cy, r = left + at["coin"][0] * k / S, top + at["coin"][1] * k / S, at["coin"][2]
    b.dot(cx, cy, r + .55, "m"); b.dot(cx, cy, r, "y")
    b.dot(cx, cy, r * .6, "m"); b.dot(cx, cy, r * .6 - .5, "y")
    for t in np.radians(np.arange(0, 360, 15)):                           # the beads round the rim
        b.box(cx + r * .8 * np.cos(t) - .35, cy + r * .8 * np.sin(t) - .35, .7, .7)
    for a, z in at["rate"]:                                               # the rate, level on both sides
        n = round((z - a) / 2.2)
        for i in range(n):
            b.box(a + (z - a - 1) * i / (n - 1), cy - .5, 1, 1)
    near = Image.new("L", size, 0)
    ImageDraw.Draw(near).polygon([(x * k, y * k) for x, y in FRONT], fill=255)
    near = Image.fromarray(np.minimum(np.asarray(near), np.asarray(mask)))
    b.im.paste(tone, corner, near)
    return b.image()

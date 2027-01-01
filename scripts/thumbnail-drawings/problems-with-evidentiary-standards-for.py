"""Thumbnail for "Problems with evidentiary standards for proving securities fraud in India" (2019-08-23).

Shows: a real magnifying glass held over a chart of market prices. The prices under the glass look as
ordinary as those outside it.

Yellow: the four price bars under the glass, for the four days of the trades: "on four days of the year
2007, namely, on March 21, March 22, March 23 and March 30". The article finds that "the synchronised
trades did not manipulate" the Nifty index, the option premium or the volumes.

The real picture: a magnifying glass by Louis Comfort Tiffany, Tiffany Studios, about 1905, The
Metropolitan Museum of Art, CC0, Wikimedia Commons. Its outline is traced by hand and it is turned.
https://commons.wikimedia.org/wiki/File:Magnifying_Glass_MET_255262.jpg

Illustrative: the bars are a sign for prices. Their heights are not the article's figures, and the three
black bars do not stand for three particular days."""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/08/problems-with-evidentiary-standards-for"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A magnifying glass by Louis Comfort Tiffany, Tiffany Studios, about 1905. The Metropolitan Museum of Art, CC0, via Wikimedia Commons, changed."
ALT = "A magnifying glass held over four yellow price bars, with three black ones outside it."

WORK = tl.CACHE / "problems-with-evidentiary-standards-for"

def candle(b, x, base, c, w, k, t=.7, z=1.0):
    hi, lo, top, bot = (v * z for v in c)
    b.box(x + w / 2 - t / 2, base - hi, t, hi - lo, k)
    b.box(x, base - top, w, top - bot, k)

def glass(p):
    """The magnifying glass in flat tones, upright, with its mask and the lens's centre and outer radius."""
    im = tl.commons("File:Magnifying Glass MET 255262.jpg", WORK, 1280).crop((200, 80, 1080, 1780))
    # its shape: the rim, the neck and the handle, traced in the crop's own pixels
    m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
    cx, cy, ro, ri = 436.5, 437, 369, 341
    d.polygon([(428, 795), (500, 795), (497, 838), (503, 852), (488, 880), (501, 905), (522, 916), (512, 992), (520, 1090), (545, 1240),
               (590, 1450), (600, 1520), (588, 1590), (550, 1640), (500, 1665), (450, 1665), (405, 1632), (378, 1585), (370, 1500),
               (385, 1340), (405, 1130), (424, 995), (407, 918), (430, 903), (442, 880), (428, 856), (430, 838)], fill=255)
    d.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=255)
    d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=0)
    g = tl.soft(tl.lum(im), 1.2)
    art = tl.clean(tl.poster(g, (.54, .78, .92), (p["m"], tl.mix(p["m"], p["s"], .35), p["s"], p["q"])), 5)
    return Image.fromarray(art), m, (cx, cy, ro)

# lens radius and centre; the turn; the black bars: first x, step, base, width, wick, height
LAYOUT = {"square": (16.1, 20.2, 21, 45, 39.6, 6.6, 27.3, 4, .8, 1.15),
          "wide": (12.3, 17.5, 15.6, 69, 39.5, 7, 23, 4.2, .85, 1.15)}


def draw(shape):
    """The glass and the prices, laid out for one shape."""
    b = tl.Board(shape, PAPER)
    S = tl.U * tl.SS
    R, X, Y, angle, ox, step, base, cw, wick, z = LAYOUT[shape]
    art, m, (cx, cy, ro) = glass(b.p)
    k = R * S / ro
    size = (round(art.size[0] * k), round(art.size[1] * k))
    big = Image.new("RGB", (2 * max(b.im.size),) * 2)
    bm = Image.new("L", big.size, 0)
    at = (round(big.size[0] / 2 - cx * k), round(big.size[1] / 2 - cy * k))
    big.paste(art.resize(size, Image.LANCZOS), at)
    bm.paste(m.resize(size, Image.LANCZOS), at)
    big, bm = big.rotate(angle, Image.BICUBIC), bm.rotate(angle, Image.BICUBIC)
    # the prices outside the glass, then those under it, larger
    for i, c in enumerate([(13, 4, 11, 6.5), (15.5, 6.5, 13, 9), (12.5, 4.5, 11, 7)]):
        candle(b, ox + i * step, base, c, cw, "m", wick, z)
    off = (round(big.size[0] / 2 - X * S), round(big.size[1] / 2 - Y * S))
    box = (off[0], off[1], off[0] + b.im.size[0], off[1] + b.im.size[1])
    b.dot(X, Y, R + .6, "g")
    b.dot(X, Y, R - .5, "q")
    n = R / 16.1
    for i, c in enumerate([(12, 3.2, 10, 5.5), (14.4, 5.8, 12.4, 8.2), (12.6, 4, 10.6, 6.3), (15.2, 6.4, 13.2, 8.8)]):
        candle(b, X + (-11.8 + i * 6.2) * n, Y + 13.9 * n, c, 4.9 * n, "y", 1 * n, 1.5 * n)
    b.im.paste(big.crop(box), (0, 0), bm.crop(box))
    return b.image()

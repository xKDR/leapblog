"""Thumbnail for "Indian corporations have weak earnings growth" (2017-08-12).

Shows: A real engraved balloon in the sky at the end of a climbing row of candlesticks, over a flat row of
bars.

Yellow: the eleven bars, company earnings from 2006 to 2016, which end no higher than they began. The
article: "In truth, earnings growth by Indian firms has been stalled for a decade."

The real picture: Blanchard's Balloon, engraving in Wonderful Balloon Ascents by Fulgence Marion, 1870.
public domain, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Wonderful_Balloon_Ascents,_1870_-_Blanchard%27s_Balloon.jpg

Illustrative or chosen: The bars use three figures: the index of earnings at 996 in 2010 and 784 in late
2016, and a value of 817 for 2006 worked back from the growth rate of -0.41 per cent a year. The years
between are straight lines. The candlesticks are illustrative. The balloon stands for high valuations and is
not in the article. Its wings are left out.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/08/indian-corporations-have-weak-earnings"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Blanchard's balloon of 1784. Engraving from Wonderful Balloon Ascents by Fulgence Marion, 1870, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "An old balloon high in the sky beside climbing black candlesticks, over a flat row of eleven yellow bars."
WORK = tl.CACHE / "indian-corporations-have-weak-earnings"
S = tl.U * tl.SS
EARNINGS = np.interp(range(2006, 2017), (2006, 2010, 2016), (817, 996, 784))

# Outline of the balloon and its basket on the engraving, 960 wide: the sky behind is left out.
BALLOON = ([(487 + 250 * np.cos(t), 361 + 250 * np.sin(t)) for t in np.linspace(np.pi * .99, np.pi * 2.01, 60)]
           + [(736, 380), (722, 440), (690, 515), (650, 590), (632, 640), (677, 676), (560, 745), (556, 850), (590, 874), (560, 896), (557, 955), (545, 969),
              (440, 969), (428, 955), (428, 896), (394, 872), (430, 856), (430, 745), (314, 678), (370, 642), (320, 560), (275, 480), (245, 410)])


def balloon(b, x, y, h):
    """The engraved balloon, h cells tall, its top left corner at x, y."""
    im = tl.commons("File:Wonderful Balloon Ascents, 1870 - Blanchard's Balloon.jpg", WORK, 960)
    k = 3
    box = (232, 108, 742, 972)
    im = im.crop(box)
    big = im.resize((im.size[0] * k, im.size[1] * k), Image.LANCZOS)
    mask = Image.new("L", big.size, 0)
    ImageDraw.Draw(mask).polygon([((p - box[0]) * k, (q - box[1]) * k) for p, q in BALLOON], fill=255)
    g = tl.lum(big)
    tone, line = tl.soft(g, 14), tl.soft(g, 1.6)
    p = b.p
    art = tl.poster(tone, (.50, .70), (tl.mix(p["m"], p["s"], .35), p["s"], p["q"]))
    art[line < .44] = p["m"]
    size = (round(h * S * big.size[0] / big.size[1]), round(h * S))
    b.im.paste(Image.fromarray(art).resize(size, Image.LANCZOS), (round(x * S), round(y * S)), mask.resize(size, Image.LANCZOS))


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        x0, base, w, gap, tall, bx, by, bh = 6, 57.2, 3.6, 1.24, 11, 35.4, 4.4, 38
        candles, cw = ((7.6, 38, 5), (12.4, 35, 6), (17.2, 36, 4), (22, 30, 6.5), (26.8, 25, 6), (31.6, 18, 7)), 2.4
    else:
        x0, base, w, gap, tall, bx, by, bh = 6, 32, 3.6, 1.24, 6.2, 44, 2.2, 21.4
        candles, cw = ((8, 19.5, 3.6), (13.6, 18, 4), (19.2, 18.6, 3), (24.8, 15, 4.4), (30.4, 12, 4), (36, 7.6, 4.8)), 2
    for i, v in enumerate(EARNINGS):
        h = v / 996 * tall
        b.box(x0 + i * (w + gap), base - h, w, h, "y")
    b.box(4, base, 56, 1)
    for x, y, h in candles:                                          # the share price, climbing
        b.box(x - .25, y - 1.8, .5, h + 3.6)
        b.box(x - cw / 2, y, cw, h)
    balloon(b, bx, by, bh)
    return b.image()

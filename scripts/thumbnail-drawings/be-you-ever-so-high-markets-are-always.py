"""Be you ever so high, the markets are always above you (10 April 2025).

Shows   The United States Capitol, in an architect's drawing of 1834, with a candlestick chart climbing above it.
Yellow  The rising candles. They stand for the yield on the 10-year US Treasury.
Finding When political checks fail, financial markets still push back on governments: "The 10 year US Treasury went
        up from 3.9% to 4.5%", after the tariffs of 2 April 2025.
Picture "United States Capitol, Washington, D.C. East front elevation, rendering", Alexander Jackson Davis, 1834,
        Library of Congress, public domain, Wikimedia Commons:
        https://commons.wikimedia.org/wiki/File:United_States_Capitol,_Washington,_D.C._East_front_elevation,_rendering_LCCN2002711965.jpg
Changed It is recoloured, cut out from its sheet, and the tiny figures on the steps are painted out.
Illustrative  The shape of the chart: eight candles, six up and two down, not the daily yields. It is a bond yield,
        though it looks like a share price. The Capitol had a lower dome in 1834 than it has now.
The positions below were set on the copy 3840 pixels wide; a smaller copy is enlarged to that.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/04/be-you-ever-so-high-markets-are-always"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("The United States Capitol, Washington, D.C., east front elevation, drawn by Alexander Jackson Davis, 1834. "
          "Library of Congress, public domain, via Wikimedia Commons, changed.")
ALT = ("An 1834 drawing of the United States Capitol with a candlestick chart above it: the yellow candles climb "
       "from left to right, high over the dome.")
WORK = tl.CACHE / "be-you-ever-so-high-markets-are-always"
S = tl.U * tl.SS
NAME = "File:United States Capitol, Washington, D.C. East front elevation, rendering LCCN2002711965.jpg"

# the outline of the building, and the figures on the steps with how far away their patch is taken from,
# all read off a copy 1200 pixels wide
EDGE = [(213, 686), (213, 546), (205, 532), (211, 517), (240, 516), (232, 497), (246, 497), (262, 489), (298, 484),
        (298, 466), (338, 466), (338, 484), (376, 491), (380, 497), (392, 497), (392, 515), (480, 515), (480, 458),
        (498, 452), (500, 428), (512, 396), (535, 370), (562, 357), (562, 339), (635, 339), (635, 357), (664, 370),
        (688, 398), (698, 428), (700, 452), (712, 458), (726, 485), (726, 515), (804, 515), (806, 497), (822, 497),
        (862, 484), (862, 466), (901, 466), (901, 484), (938, 490), (950, 497), (952, 515), (987, 515), (993, 530),
        (986, 546), (986, 686)]
FIGURES = (((598, 640, 612, 664), -42), ((612, 640, 626, 664), -28), ((626, 640, 640, 664), -14), ((508, 666, 534, 686), -40))

# high, low, open, close of each candle, in rows from the top; a rise is yellow
# building: left edge, width, ground line       candles: first x, step, width
LAYOUT = {
    "square": ((4, 56, 57), (2, 60, 1.5), (4.5, 7.3, 4),
               ((22.5, 31, 29, 24.5), (20.5, 28.5, 25, 22), (21, 29.5, 22.5, 27.5), (17.5, 29, 27, 19.5),
                (13.5, 21, 19, 15.5), (14.5, 23.5, 16, 21), (10, 22.5, 20.5, 12), (3.5, 14, 12, 5.5))),
    "wide": ((24, 37, 33), (2, 60, 1.2), (3.5, 7.7, 3.6),
             ((20, 28, 26.5, 21.5), (17, 24.5, 22, 18.5), (17.5, 25, 19, 23.5), (11, 20.5, 19, 12.5),
              (7.5, 13.5, 12, 9), (7, 13.5, 8.5, 12), (4, 14, 12.5, 5.5), (1.5, 9, 7.5, 3))),
}


def capitol(p):
    im = tl.commons(NAME, WORK, 1920)
    if im.size[0] < 3840:
        im = im.resize((3840, 2586), Image.LANCZOS)
    k = im.size[0] / 1200
    for box, dx in FIGURES:
        x0, y0, x1, y1 = (round(v * k) for v in box)
        im.paste(im.crop((x0 - round(dx * k), y0, x1 - round(dx * k), y1)), (x0, y0))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in EDGE], fill=255)
    art = tl.ramp(tl.lum(im), ((0.12, p["m"]), (0.38, tl.mix(p["s"], p["m"], 0.55)), (0.6, p["s"]), (0.77, p["g"])))
    art[np.asarray(m) < 128] = p["g"]
    return Image.fromarray(art).crop([round(v * k) for v in (200, 336, 996, 686)])


def draw(shape):
    b = tl.Board(shape, PAPER)
    (left, width, ground), (gx, gw, gh), (x0, step, w), bars = LAYOUT[shape]
    art = capitol(b.p)
    h = round(width * S * art.size[1] / art.size[0])
    b.im.paste(art.resize((round(width * S), h), Image.LANCZOS), (left * S, ground * S - h))
    b.box(gx, ground, gw, gh)
    for i, (hi, lo, start, end) in enumerate(bars):
        x, k = x0 + i * step, "y" if end < start else "m"
        b.box(x + w / 2 - .5, hi, 1, lo - hi, k)
        b.box(x, min(start, end), w, abs(start - end), k)
    return b.image()

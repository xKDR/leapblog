"""Balancing power and accountability: An evaluation of SEBI's adjudication of insider trading (2 April 2025).

Shows   A judge's gavel on its block, from a found picture, with a drawn candlestick chart behind it.
Yellow  The lower half of the gavel's head, for the half of appealed cases in which SEBI's order did not hold in full.
Finding Of 183 appeals, "97 (53%) were allowed, partly allowed, or remanded, while 86 (47%) were dismissed. This
        suggests that once appealed there is a 50% chance that the SEBI order will not hold in appeal."
Picture "3D Judges Gavel", computer image by Chris Potter, 2012, CC BY 2.0, Wikimedia Commons:
        https://commons.wikimedia.org/wiki/File:3D_Judges_Gavel.jpg
Changed It is recoloured in flat tones, cut out from its white ground, and half of its head is made yellow.
Illustrative  The gavel is a computer image, not a photograph, and is a sign for a ruling: it is not something SEBI
        or the tribunal is known to use. The chart is no real share price. The yellow is about half, not 53 per cent
        measured.
The positions below were set on the full-size original, 3000 pixels wide; a smaller copy is enlarged to that.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/04/balancing-power-and-accountability"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A judge's gavel. Computer image by Chris Potter, 2012, CC BY 2.0, via Wikimedia Commons, changed."
ALT = "A judge's gavel resting on its block, the lower half of its head in yellow, with a candlestick chart behind it."
WORK = tl.CACHE / "balancing-power-and-accountability"
S = tl.U * tl.SS                                    # one cell, in drawing pixels

# gavel: left, top, width        candles: first x, step, width, wick, then rows (high, low, top, bottom)
LAYOUT = {"square": ((3, 18, 58), (30.5, 7.6, 4.6, .8),
                     ((23, 31, 24.5, 29), (16, 28, 18.5, 26), (18, 26, 20, 24), (6, 23, 8.5, 20.5))),
          "wide": ((6.5, 1.6, 46), (31, 8.2, 4.6, .8),
                   ((6, 12.4, 7.2, 11), (3.6, 13.2, 5.4, 11.4), (5, 13, 6.6, 11), (2, 25, 5, 21)))}


def gavel(p):
    """The gavel 58 cells wide in flat tones, and the mask that cuts it out."""
    im = tl.commons("File:3D Judges Gavel.jpg", WORK, 1920)
    if im.size[0] < 3000:
        im = im.resize((3000, 2000), Image.LANCZOS)
    im = im.crop((250, 60, 2850, 1900))
    w = 58 * S
    h = round(w * im.size[1] / im.size[0])
    im = im.resize((w, h), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 4)
    a = np.asarray(im, np.float32) / 255
    solid = (g < .80) | (a[..., 0] - a[..., 2] > .13)
    solid[round(h * .985):] = False
    out = tl.clean(tl.poster(g, (.3, .45, .66), (p["m"], tl.mix(p["m"], p["s"], .45), p["s"], p["q"])), 9)

    def area(*pts):                                  # an outline, in cells of the square picture
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).polygon([((x - 3) * S, (y - 16) * S) for x, y in pts], fill=255)
        return np.asarray(m) > 127
    lower = area((8, 27.8), (14, 28.9), (19, 30.2), (25, 31.4), (23.6, 36.8), (22, 40), (19, 41.8), (14, 41), (9, 37.5), (7.5, 33))
    band = area((12.9, 26.6), (18, 28.4), (24.1, 29.4), (23, 35.8), (16, 35), (10.8, 33.4))
    paper = Image.new("L", (w + 2, h + 2), 0)
    paper.paste(Image.fromarray((solid * 255).astype(np.uint8)), (1, 1))
    ImageDraw.floodfill(paper, (0, 0), 90)           # what the white ground cannot reach is the gavel
    whole = (np.asarray(paper)[1:-1, 1:-1] != 90) | band                 # the brass band shines as pale as the ground
    near = lambda c: np.abs(out.astype(int) - np.asarray(c)).sum(-1) < 12
    pale = near(p["s"]) | near(p["q"])
    out[lower & whole & (pale | ~solid)] = p["y"]
    keep = whole & ~(tl.soft((g < .74).astype(np.float32), 6) < .02) | band
    return Image.fromarray(out), Image.fromarray((keep * 255).astype(np.uint8))


def draw(shape):
    b = tl.Board(shape, PAPER)
    (left, top, width), (x0, step, w, t), bars = LAYOUT[shape]
    for i, (hi, lo, a, z) in enumerate(bars):
        x = x0 + i * step
        b.box(x + w / 2 - t / 2, hi, t, lo - hi, "s")
        b.box(x, a, w, z - a, "s")
    art, m = gavel(b.p)
    if width != 58:
        size = (width * S, round(width * S * art.size[1] / art.size[0]))
        art, m = art.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)
    b.im.paste(art, (round(left * S), round(top * S)), m)
    return b.image()

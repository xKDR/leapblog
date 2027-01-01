"""Thumbnail for "Experimentation that fosters fintech innovation in India" (2018-03-18).

Shows: the gate of an old bank standing in a child's sandpit, with a spade.

Yellow: the sand, the safe place where a new product can be tried. The article is about a "Fintech Regulatory
Sandbox", and argues: "The first port of call is reforms of the regulation-making process. No matter how well
the sandbox works, its results go into the regulation-making process."

The real picture: "Madras, Bank of Madras", a Raphael Tuck "Oilette" postcard of the 1900s. Image by TuckDB,
CC BY 4.0, Wikimedia Commons. The sky is cut away and the lamp post in front is painted out.
https://commons.wikimedia.org/wiki/File:BANK_OF_MADRAS.jpg

Illustrative: the bank stands for finance in general and is not in the article. The picture shows the sandbox,
and not that the rules have to be mended first.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/03/experimentation-that-fosters-fintech"
PAPER = "beige"
KIND = "real picture"
CREDIT = 'The Bank of Madras, from a Raphael Tuck postcard of the 1900s. Image by TuckDB, CC BY 4.0, via Wikimedia Commons, changed.'
ALT = "The gate of an old bank standing in a child's sandpit of yellow sand, with a spade beside it."

WORK = tl.CACHE / "experimentation-that-fosters-fintech"
S = tl.U * tl.SS


BOX = (752, 70, 1228, 745)                              # the gate of the bank, on the copy 1280 pixels wide
# a loose line round it: the sky inside this line is taken out by its colour
ROUND = [(762, 366), (812, 345), (812, 292), (876, 276), (862, 210), (880, 130), (921, 78), (965, 130), (986, 205), (976, 258), (1022, 276),
         (1024, 235), (1063, 197), (1102, 235), (1120, 290), (1116, 335), (1162, 362), (1188, 378), (1192, 440), (1219, 480), (1219, 745), (762, 745)]


def bank(p, k):
    """The gate in flat tones, k drawing pixels for one of the copy, and its mask."""
    im = tl.commons("File:BANK OF MADRAS.jpg", WORK, 1280)
    a = np.array(im)
    for x0, x1, y0, y1 in ((874, 894, 385, 745), (786, 990, 424, 444)):   # the lamp post, and its arms
        if y1 - y0 > x1 - x0:
            t = np.linspace(0, 1, x1 - x0)[None, :, None]
            a[y0:y1, x0:x1] = a[y0:y1, x0 - 4:x0 - 3] * (1 - t) + a[y0:y1, x1 + 3:x1 + 4] * t
    im = Image.fromarray(a).crop(BOX)
    size = (round(im.width * k), round(im.height * k))
    im = im.resize(size, Image.LANCZOS)
    f = np.asarray(im.filter(ImageFilter.GaussianBlur(5 * k / 3.2)), np.float32) / 255
    loose = Image.new("L", size, 0)
    ImageDraw.Draw(loose).polygon([((x - BOX[0]) * k, (y - BOX[1]) * k) for x, y in ROUND], fill=255)
    solid = (f[..., 0] - f[..., 2] > .07) & (np.asarray(loose) > 127)
    sky = Image.new("L", (size[0] + 2, size[1] + 2), 0)
    sky.paste(Image.fromarray((solid * 255).astype(np.uint8)), (1, 1))
    ImageDraw.floodfill(sky, (0, 0), 90)
    keep = np.asarray(sky)[1:-1, 1:-1] != 90
    wide = k < 3
    m = Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(9 if wide else 13))
    a = np.asarray(im, np.float32) / 255
    g = tl.soft((a[..., 1] + a[..., 2]) / 2, 5 * k / 3.2)                  # the red brick comes out dark
    art = tl.clean(tl.poster(g, (.33, .46, .6, .8), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"])), 7 if wide else 11)
    return Image.fromarray(art), m


def draw(shape):
    b = tl.Board(shape, PAPER)
    wide = shape == "wide"
    # the sand's left, right, foot and height; the bank's scale, middle and foot; the top of the boards
    x0, x1, foot, high, k, cx, stand, top = (8, 56, 27.6, 4.6, 1.8, 30, 26.6, 26) if wide else (6, 58, 48.6, 7, 3.2, 31, 47.4, 46.8)
    hill = lambda x: foot - high * max(np.sin(np.pi * (x - x0) / (x1 - x0)), 0) ** .5
    xs = np.arange(x0, x1 + .1, .5)
    base = foot + 1.4
    b.poly([(x0, base)] + [(x, hill(x)) for x in xs] + [(x1, base)], "y")
    art, m = bank(b.p, k)
    b.im.paste(art, (round(cx * S - art.width / 2), round(stand * S - art.height)), m)
    b.poly([(x0, base)] + [(x, hill(x) - .4 * np.sin(x * .62)) for x in xs] + [(x1, base)], "y")
    if wide:
        b.box(49.3, 13, 1.4, 13); b.box(47, 12, 6, 1.5)          # the spade
        b.box(7, 27.6, 50, 7)
        b.box(8.2, 28.6, 47.6, 2.1, "s"); b.box(8.2, 31.8, 47.6, 2.1, "s")
        b.box(7, top, 3, 8.6); b.box(54, top, 3, 8.6)
    else:
        b.box(52.3, 32, 1.4, 15.4); b.box(50, 31, 6, 1.5)
        b.box(5, 48.6, 54, 9)
        b.box(6.2, 49.8, 51.6, 2.8, "s"); b.box(6.2, 53.6, 51.6, 2.8, "s")
        b.box(5, top, 3, 10.8); b.box(56, top, 3, 10.8)
    return b.image()

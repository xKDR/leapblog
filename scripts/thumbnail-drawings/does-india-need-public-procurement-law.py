"""Thumbnail for "Does India need a public procurement law?" (2020-08-19).

Shows: a pile of four real law books, with three drawn bank notes hanging out of the gap under the top one.
There is plenty of law, and the money still slips through.

Yellow: the bank notes, for the corruption that more law does not remove. The article compares 163
countries: "We find no correlation between the BPP scores and the CPI scores of countries."

The real picture: "Canadian law books", photograph by David Whelan, 2016, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Canadian_law_books_(31460630695).jpg

Changed: the photograph has two books, and both are shown twice to make a pile of four. The place name, the
volume and the year are taken off the spines; the words "Law Reports" are left.

Illustrative: the books are Canadian law reports and not procurement laws. The numbers of books and
notes mean nothing. The notes are invented and copy no real one.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/08/does-india-need-public-procurement-law"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Canadian law books. Photograph by David Whelan, 2016, CC0, via Wikimedia Commons, changed."
ALT = "A pile of four old law books with three yellow bank notes hanging out from under the top one."

WORK = tl.CACHE / "does-india-need-public-procurement-law"
S = tl.U * tl.SS

# outlines on the photograph, 1920 pixels wide: the two books, and the top one alone
BOOKS = [(193, 684), (395, 645), (1300, 645), (1893, 660), (1888, 672), (1872, 690), (1882, 780), (1874, 872), (1890, 892), (1900, 902), (1880, 925),
         (1800, 966), (1917, 946), (1919, 972), (1908, 986), (1912, 1080), (1904, 1182), (1919, 1196), (1917, 1214), (1700, 1290), (1526, 1356), (1400, 1346),
         (1000, 1305), (500, 1262), (168, 1243), (145, 1222), (143, 1180), (152, 1050), (150, 975), (166, 955), (200, 950), (190, 900)]
LID = [(193, 684), (395, 645), (1300, 645), (1893, 660), (1872, 690), (1874, 872), (1690, 1034), (1100, 1005), (700, 985), (200, 966), (190, 900)]
WORDS = ((508, 735, 566, 958), (742, 812, 822, 918), (970, 785, 1040, 952), (424, 1025, 480, 1238), (645, 1100, 716, 1195), (842, 1085, 910, 1253))


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:Canadian law books (31460630695).jpg", WORK, 1920)
    a = np.asarray(im, np.float32).copy()
    for x0, y0, x1, y1 in WORDS:                             # the words that come off the spines
        u = np.linspace(0, 1, x1 - x0)[None, :, None]
        left, right = a[y0:y1, x0 - 8:x0].mean(1, keepdims=True), a[y0:y1, x1:x1 + 8].mean(1, keepdims=True)
        a[y0:y1, x0:x1] = left * (1 - u) + right * u
    im = Image.fromarray(a.astype(np.uint8))
    k = (41.5 if shape == "wide" else 53) * S / (1920 - 143)  # the pile's width in cells
    keep = Image.new("L", im.size, 0)
    ImageDraw.Draw(keep).polygon(BOOKS, fill=255)
    part = (143, 600, 1920, 1360)
    im, keep = im.crop(part), keep.crop(part)
    size = (round(im.width * k), round(im.height * k))
    im, keep = im.resize(size, Image.LANCZOS), keep.resize(size, Image.LANCZOS)
    g = tl.soft(tl.lum(im), 2 if shape == "square" else 1.5)
    art = Image.fromarray(tl.ramp(g, ((.12, p["m"]), (.3, tl.mix(p["m"], p["s"], .35)), (.5, p["s"]), (.8, tl.mix(p["q"], p["g"], .3)))))
    step = round(590 * k)
    x0, y0 = (b.w * tl.SS - size[0]) // 2, round((b.h * tl.SS - size[1] - step) / 2)
    b.im.paste(art, (x0, y0 + step), keep)
    b.im.paste(art, (x0, y0), keep)
    X, Y = (lambda x: x0 + (x - 143) * k), (lambda y: y0 + (y - 600) * k)

    def hang(x, length, turn, w=250):
        """A bank note that hangs out of the gap under the top book."""
        t, top = np.radians(turn), 985 + (x - 400) * .043
        at = lambda u, v: (X(x + u * np.cos(t) - v * np.sin(t)), Y(top + u * np.sin(t) + v * np.cos(t)))
        quad = lambda a, c, d, e: [at(a, c), at(d, c), at(d, e), at(a, e)]
        h = w / 2
        b.d.polygon([at(-h - 9, -25), at(h + 9, -25), at(h + 9, length + 9), at(-h - 9, length + 9)], fill=p["g"])
        b.d.polygon(quad(-h, -25, h, length), fill=p["m"])
        b.d.polygon(quad(-h + 17, -25, h - 17, length - 17), fill=p["y"])
        cx, cy = at(0, length * .48)
        for r, c in ((62, "m"), (36, "y")):
            b.d.ellipse([cx - r * k, cy - r * k, cx + r * k, cy + r * k], fill=p[c])
        for u in (-h + 42, h - 74):
            b.d.polygon(quad(u, length - 74, u + 32, length - 42), fill=p["m"])

    hang(655, 400, 7)
    hang(1285, 380, -6)
    hang(970, 450, 1)
    top = Image.new("L", size, 0)                            # the top book lies over the upper ends of the notes
    ImageDraw.Draw(top).polygon([((x - 143) * k, (y - 600) * k) for x, y in LID], fill=255)
    b.im.paste(art, (x0, y0), top)
    return b.image()

"""Thumbnail for "Delays in government contracting: A tale of two metros" (2022-12-23).

Shows: the mouth of an underground railway tunnel while it was being dug, and under it the two metros
of the article as tracks, with one sleeper for each year from sanction to full opening and a train at
the end. The long track is Calcutta's first line, the short one Delhi's first phase.

Yellow: the years after the year the line was due. The arch of the tunnel is yellow too, as the thing
being built.

The finding, from the article: "the gap between estimated and actual date of completion is a little
more than a year for the Delhi metro. This gap was close to two decades for the Calcutta metro."
The counts are from its Table 1. Calcutta: sanctioned 1972, due 1978, complete 1995, so 24 sleepers,
7 up to the due year and 17 after it (1979 to 1995). Delhi: sanctioned 1996, due 2005, complete 2006,
so 11 sleepers, 10 and 1. Both the first and the last year are counted.

The real picture: the Metropolitan Railway, London, being built by King's Cross. Engraving after Percy
William Justyne, The Illustrated London News, 2 February 1861, page 98, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Constructing_the_Metropolitan_Railway.png

Not what it may seem: the tunnel is in London, not in Calcutta or Delhi, and the credit says so. It is a
true example of the article's subject, an underground railway under construction. Changed by us: the arch
and its dark mouth are redrawn over the brick one, which hides a workman standing in it, and a second
workman on the right is covered with a piece of the earth bank from the other side.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/12/delays-in-government-contracting-tale"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("The Metropolitan Railway being built at King's Cross, London. Engraving after Percy William Justyne, "
          "The Illustrated London News, 2 February 1861, public domain, via Wikimedia Commons, changed.")
ALT = ("An old engraving of a railway tunnel being dug, above a long track and a short track whose yellow sleepers "
       "are the years each metro was late.")

WORK = tl.CACHE / "delays-in-government-contracting-tale"
S = tl.U * tl.SS
TRAIN = ["...xxxxxxxxxx...", "..xxxxxxxxxxxx..", ".xxxxxxxxxxxxxx.", ".xxxxxxxxxxxxxx.", ".xx...x..x...xx.", ".xx...x..x...xx.",
         ".xx...x..x...xx.", ".xx...x..x...xx.", ".xxxxxxxxxxxxxx.", ".xxxxxxxxxxxxxx.", ".xyyyxxxxxxyyyx.", ".xyyyxxxxxxyyyx.",
         ".xxxxxxxxxxxxxx.", "..xxxxxxxxxxxx..", "...xx......xx...", "..xxxxxxxxxxxx.."]
# the part of the engraving shown (left, top, width, in its pixels) and how deep it goes, in cells;
# then the tracks: left edge, tops, height of a sleeper, side of a train's pixel
LAYOUT = {"square": ((484, 300, 820), 35.5, 4, (40.7, 52), 7, .44),
          "wide": ((455, 356, 865), 20, 4.3, (22.8, 29.3), 5.12, .32)}


def track(b, x, y, h, u, years, due):
    """A track with a sleeper for each year, yellow after the year the line was due, and a train at its end."""
    step, k = 2.1, h / 7
    for i in range(years):
        b.box(x + i * step, y, 1.4, h, "m" if i < due else "y")
    for dy in (1.5, 4.9):
        b.box(x - .7, y + dy * k, years * step + .7, .6 * k, "s")
    for j, row in enumerate(TRAIN):
        for i, ch in enumerate(row):
            if ch != ".":
                b.box(x + years * step + .1 + i * u, y + j * u, u, u, "g" if ch == "y" else "m")


def draw(shape):
    (x0, y0, wide), deep, left, tops, h, u = LAYOUT[shape]
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:Constructing the Metropolitan Railway.png", WORK, 3840).convert("L")
    im = im.crop((1101, 1101, 2893, 2458))                             # positions below are in this part
    earth = im.crop((540, 590, 700, 800)).transpose(Image.FLIP_LEFT_RIGHT)
    soft = Image.new("L", earth.size, 0)
    ImageDraw.Draw(soft).rectangle([14, 14, 146, 196], fill=255)
    im.paste(earth, (1100, 590), soft.filter(ImageFilter.GaussianBlur(6)))       # a workman at the side
    k = 64 * S / wide
    im = im.crop((x0, y0, x0 + wide, y0 + round(deep * S / k))).resize((64 * S, round(deep * S)), Image.BICUBIC)
    g = tl.soft(np.asarray(im, np.float32) / 255, 2)
    ink = np.clip((.47 - g) / .2, 0, 1)[..., None]                     # the engraver's own lines, on the paper's pale shade
    b.im.paste(Image.fromarray((np.array(p["q"]) * (1 - ink) + np.array(p["m"]) * ink).astype(np.uint8)), (0, 0))

    def arch(rx, ry, col):                                             # the tunnel's mouth, redrawn over the brick
        b.d.pieslice([(897 - rx - x0) * k, (497 - ry - y0) * k, (897 + rx - x0) * k, (497 + ry - y0) * k], 180, 360, fill=p[col])
    arch(202, 130, "m"); arch(194, 122, "y"); arch(142, 76, "m")
    b.box(0, deep, 64, .7, "m")
    track(b, left, tops[0], h, u, 24, 7)                               # Calcutta
    track(b, left, tops[1], h, u, 11, 10)                              # Delhi
    return b.image()

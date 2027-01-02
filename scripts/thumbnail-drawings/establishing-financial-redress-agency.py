"""Thumbnail for "Establishing the Financial Redress Agency" (2017-01-27).

Shows: the plan of a garden maze from a gardening book of 1676. Six black squares stand in its alleys. A
straight road is drawn from a complaint, through every hedge, to the middle, where there is a tick.

Yellow: the straight road and the answer at its end, the single agency that takes any complaint.

Finding: a customer with a complaint about a bank, an insurer or a fund has to find the right office among
many, and one agency would take them all. The article: "Consumers are given the runaround." And: "The FRA is
planned as a one stop forum for speedy and convenient settlement to complaints of retail financial
consumers." The six squares are the six forums the article names: "These are SEBI, RBI, the banking
ombudsman, the insurance ombudsman, IRDAI, and PFRDA."

The real picture: the large maze on a plate of garden mazes by Hendrik Causé, in De koninglycke
hovenier (The royal gardener), 1676, public domain, Wikimedia Commons. The lines are
thickened and the frame round the maze is left out.
https://commons.wikimedia.org/wiki/File:De_koninglycke_hovenier_aanwyzende_de_middelen_om_boomen_(8270491720).jpg

Illustrative: where the six squares stand.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/01/establishing-financial-redress-agency"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Plan of a garden maze, from De koninglycke hovenier. Engraving by Hendrik Causé, 1676, public domain, "
          "via Wikimedia Commons, changed.")
ALT = ("An old plan of a round garden maze with six black squares in its alleys. A straight yellow road cuts through "
       "the hedges to a tick in the middle.")

WORK = tl.CACHE / "establishing-financial-redress-agency"
S = tl.U * tl.SS
NAME = "De koninglycke hovenier aanwyzende de middelen om boomen (8270491720).jpg"
BOX = (130, 980, 920, 1745)                                      # the large maze, on a copy 1230 wide
MID = (651, 764)                                                 # its middle, in units of half a pixel of that box


def picture():
    f = next(iter((WORK / "sources").glob("*8270491720.*")), None)
    return Image.open(f).convert("RGB") if f else tl.commons("File:" + NAME, WORK, 1230)


def maze(b, cx, cy, w, thick):
    """The maze w cells wide with its middle at cx, cy. Returns cells for one unit of the plan."""
    im = picture()
    q = im.size[0] / 1230
    im = im.crop([round(v * q) for v in BOX]).resize((1580, 1530), Image.LANCZOS)
    g = tl.lum(im)
    rel = g / np.maximum(tl.soft(g, 30), .2)
    for area in (np.s_[:40], np.s_[1484:], np.s_[:, :56], np.s_[:, 1500:]):
        rel[area] = 1                                            # the frame
    k = w / 1420
    size = (round(1580 * k * S), round(1530 * k * S))
    ink = Image.fromarray(((1 - np.clip(rel, 0, 1)) * 255).astype(np.uint8)).resize(size, Image.LANCZOS)
    ink = ink.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 42 else 0).filter(ImageFilter.MaxFilter(thick))
    ink = ink.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 127 else 0)
    ink = np.array(ink)
    small = Image.fromarray(ink).resize((size[0] // 2, size[1] // 2), Image.NEAREST)
    for y, x in np.argwhere(np.asarray(small) == 255):           # every patch of ink that is only a speck of the paper goes
        if small.getpixel((int(x), int(y))) != 255:
            continue
        ImageDraw.floodfill(small, (int(x), int(y)), 90)
        patch = np.argwhere(np.asarray(small) == 90)
        (y0, x0), (y1, x1) = patch.min(0), patch.max(0)
        if max(y1 - y0, x1 - x0) < 30:
            ink[2 * y0 - 2:2 * y1 + 4, 2 * x0 - 2:2 * x1 + 4] = 0
        ImageDraw.floodfill(small, (int(x), int(y)), 60)
    ink = Image.fromarray(ink)
    b.im.paste(b.p["m"], (round((cx - 782 * k) * S), round((cy - 764 * k) * S)), ink)
    return k


def tick(b, cx, cy, r):
    b.line([(cx - r * .48, cy + r * .02), (cx - r * .12, cy + r * .38), (cx + r * .5, cy - r * .34)], r * .24)


def bubble(b, x, y, w, h, t):
    """A complaint: a square speech bubble with an exclamation mark of pixels."""
    b.box(x - .9, y - .9, w + 1.8, h + 1.8, "g")
    b.box(x + 1, y, w - 2, h); b.box(x, y + 1, w, h - 2)
    b.poly([(x + 1.6, y + h - .1), (x + 5.2, y + h - .1), (x + 1.6, y + h + 2.6)])
    m = x + w / 2 - t / 2
    b.box(m, y + h * .17, t, h * .4, "y"); b.box(m, y + h * .83 - t, t, t, "y")


def draw(shape):
    b = tl.Board(shape, PAPER)
    cx, cy, w, r, t = (32, 27, 43, 5, 2.2) if shape == "square" else (42.5, 18, 31, 3.9, 1.7)
    k = maze(b, cx, cy, w, 9 if shape == "square" else 7)
    for a, ring in ((203, 447), (338, 544), (22, 402), (256, 491), (132, 447), (292, 353)):
        x, y = cx + ring * k * np.cos(np.radians(a)), cy + ring * k * np.sin(np.radians(a))
        b.box(x - t / 2 - .4, y - t / 2 - .4, t + .8, t + .8, "g"); b.box(x - t / 2, y - t / 2, t, t)
    if shape == "square":                                        # the road, from the complaint to the answer
        b.box(cx - 2.5, cy, 5, 30, "g"); b.box(cx - 1.4, cy, 2.8, 30, "y")
        bubble(b, cx - 5.6, 50.8, 11.2, 7.6, 1.4)
    else:
        b.box(10, cy - 2, cx - 10, 4, "g"); b.box(10, cy - 1.15, cx - 10, 2.3, "y")
        bubble(b, 4, cy - 4.2, 12, 8.4, 1.5)
    b.dot(cx, cy, r + 1.5, "g"); b.dot(cx, cy, r, "y")
    tick(b, cx, cy, r)
    return b.image()

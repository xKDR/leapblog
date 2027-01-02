"""Thumbnail for "RBI reforms in the light of the demonetisation episode" (2017-02-16).

Shows: the Reserve Bank of India's building in Kolkata, cut out from a photograph. One whole storey has slid
out of line, and a dotted outline marks where it belongs.

Yellow: the storey that is out of place, the fault in the institution that needs repair.

Finding: weaknesses that the Reserve Bank has had for years are what let demonetisation happen. The article:
"The demonetisation episode has shed new light on the issues of RBI reforms. The long-standing deficiencies
of the institution made this event possible."

The real picture: "Reserve Bank of India - 9 Netaji Subash Road - Eastern View - Kolkata", photograph by
Biswarup Ganguly, 2 June 2016, CC BY 3.0, Wikimedia Commons. The tower is cut out of its surroundings and
recoloured. The letters RBI are the sign on its roof.
https://commons.wikimedia.org/wiki/File:Reserve_Bank_of_India_-_9_Netaji_Subash_Road_-_Eastern_View_-_Kolkata_2016-06-02_4337.JPG

Illustrative: the slipped storey is our change to the photograph. The building is not damaged.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/02/rbi-reforms-in-light-of-demonetisation"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("The Reserve Bank of India, Netaji Subhas Road, Kolkata. Photograph by Biswarup Ganguly, 2016, CC BY 3.0, "
          "via Wikimedia Commons, changed.")
ALT = ("The stepped tower of the Reserve Bank of India in Kolkata. One storey, in yellow, has slid out to the right, "
       "and a dotted outline marks where it should be.")

WORK = tl.CACHE / "rbi-reforms-in-light-of-demonetisation"
S = tl.U * tl.SS
NAME = "Reserve Bank of India - 9 Netaji Subash Road - Eastern View - Kolkata 2016-06-02 4337.JPG"
# the tower's outline on a copy 1920 wide, less (100, 80)
EDGE = [(408, 752), (408, 378), (549, 366), (549, 161), (635, 149), (635, 118), (836, 94), (884, 98), (890, 62), (898, 62),
        (904, 99), (1036, 112), (1036, 142), (1046, 142), (1046, 172), (1074, 172), (1074, 234), (1126, 238), (1126, 334),
        (1174, 342), (1174, 378), (1218, 381), (1218, 752)]


def picture():
    f = next(iter((WORK / "sources").glob("*9-netaji*")), None)
    return Image.open(f).convert("RGB") if f else tl.commons("File:" + NAME, WORK, 1920)


def tower(b, x, base, w):
    """The tower w cells wide, its left foot at x, base. Returns it in its own tones and in yellow, with its corner."""
    im = picture()
    q = im.size[0] / 1920
    im = im.crop([round(v * q) for v in (508, 140, 1318, 832)])
    k = w / 810
    size = (round(810 * k * S), round(692 * k * S))
    im = im.resize(size, Image.LANCZOS)
    g = tl.soft(tl.lum(im), 2.2)
    p = b.p
    cuts = (.36, .50, .60)
    own = Image.fromarray(tl.poster(g, cuts, (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"])))
    lit = Image.fromarray(tl.poster(g, cuts[:2], (p["m"], tl.mix(p["m"], p["y"], .55), p["y"])))
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon([((a - 408) * k * S, (c - 60) * k * S) for a, c in EDGE], fill=255)
    top = base - 692 * k
    b.im.paste(own, (round(x * S), round(top * S)), mask)
    return own, lit, mask, top


def draw(shape):
    b = tl.Board(shape, PAPER)
    x, base, w, y, h, out, u = (6.5, 51.5, 45, 33, 7.5, 6, .7) if shape == "square" else (13.5, 32, 34, 18.6, 5.4, 5, .55)
    _, lit, mask, top = tower(b, x, base, w)
    b.box(4, base, b.cols - 8, 1)
    gap = .45                                                    # a line of paper above and below the storey that slid
    b.box(x - 1, y - gap, w + 2, h + 2 * gap, "g")
    cut = (0, round((y - top) * S), lit.size[0], round((y - top + h) * S))
    b.im.paste(lit.crop(cut), (round((x + out) * S), round(y * S)), mask.crop(cut))
    n = round((h - u) / (2 * u))                                 # where it belongs
    for i in range(n + 1):
        b.box(x, y + i * (h - u) / n, u, u)
    m = round((out - 1.2) / (2 * u))
    for i in range(1, m):
        for v in (y, y + h - u):
            b.box(x + i * (out - .6) / m, v, u, u)
    return b.image()

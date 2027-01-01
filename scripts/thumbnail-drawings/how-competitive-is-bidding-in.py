"""How competitive is bidding in infrastructure public procurement? A study of road and water projects in five
Indian states (29 March 2022).

Shows   A real engraving of a steam road roller, set on a drawn road, with places for eight bids. Three
        envelopes came and five places are empty.
Yellow  The three bids that came.
Finding Research has rules of thumb "such as desiring eight-or-more bidders for a roads contract". The article
        finds that "with the exception of the road sector in Odisha, the level of competition in terms of the
        average number of firms bidding for the projects is lower than the normative thumb-rules from the
        literature." Three is the middle one of the five state medians for roads in the article's first table,
        in 2018 (2, 2, 3, 3, 5) and in 2019 (2, 2, 3, 3, 6). The article does not give one median for all.
Illustrative: the roller is American, from 1893, and stands for road building in general.

The real picture: a steam road roller, an engraving in Good Roads, 1893, unknown engraver, public domain,
Wikimedia Commons, https://commons.wikimedia.org/wiki/File:A_Modern_Road-Roller_in_1893.jpg . Its ground,
shadow and caption were cut away and the maker's name was painted out.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/03/how-competitive-is-bidding-in"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A steam road roller. Engraving from Good Roads, 1893, unknown engraver, public domain, via Wikimedia Commons, changed."
ALT = "An old steam road roller on a road, with three yellow envelopes and five empty dotted places for more."

WORK = tl.CACHE / "how-competitive-is-bidding-in"
S = tl.U * tl.SS

# roller   left, foot of the wheels, width
# road     its far edge; the dashes: y, first, last
# bids     left, top, columns, width and height of an envelope, gaps across and down; squares in an outline
LAYOUT = {"square": dict(roller=(5, 56.4, 54), road=51.8, dashes=(60, 1.5, 61.5), bids=(5, 5, 4, 11, 6.6, 3.33, 2.2), dots=(10, 6)),
          "wide": dict(roller=(3, 31.2, 39), road=27.8, dashes=(33.3, 1.5, 61.5), bids=(44, 2.6, 2, 7.8, 4.9, 1.8, 1.45), dots=(8, 5))}


def arc(x, y, rx, ry, a, z):
    return [(x + rx * math.cos(math.radians(t)), y + ry * math.sin(math.radians(t))) for t in range(a, z + 1, 3)]


# the machine without its ground, shadow and caption, in pixels of the copy 1920 wide
ROLLER = [(470, 20), (610, 20), (606, 290), (690, 240), (690, 140), (745, 140), (750, 240), (790, 270), (1020, 262), (1060, 200), (1130, 158),
          (1230, 158), (1310, 200), (1300, 155), (1350, 152), (1400, 205), (1420, 185), (1442, 200), (1420, 230), (1448, 300), (1500, 380),
          (1525, 330), (1520, 270), (1560, 270), (1572, 400), (1640, 420), (1660, 462), (1872, 466), (1872, 630), (1888, 660), (1874, 700),
          (1904, 745), (1905, 815), (1838, 858), (1775, 898), (1600, 901), (1560, 928), (1480, 946), *arc(1222, 722, 318, 358, 36, 72),
          *arc(1155, 738, 323, 359, 78, 170), (770, 860), (700, 838), (600, 850), (570, 880),
          *arc(212, 806, 143, 181, 72, 168), (25, 822), (25, 795), (62, 775), (64, 700), (90, 660), (130, 620),
          (136, 570), (170, 540), (295, 505), (292, 480), (306, 440), (306, 310), (340, 298), (376, 312), (376, 340), (480, 400), (482, 350)]


def envelope(b, x, y, w, h, t):
    """A sealed envelope: a flat rectangle with the two lines of its flap."""
    b.box(x, y, w, h, "y")
    b.poly([(x, y), (x + t * 1.25, y), (x + w / 2, y + h * .5), (x + w - t * 1.25, y), (x + w, y), (x + w, y + t * .35),
            (x + w / 2, y + h * .5 + t * 1.35), (x, y + t * .35)])


def missing(b, x, y, w, h, t, nx, ny):
    """The same envelope, absent: a dotted outline with even gaps, nx squares across and ny down."""
    for i in range(nx):
        for yy in (y, y + h - t):
            b.box(x + i * (w - t) / (nx - 1), yy, t, t)
    for j in range(1, ny - 1):
        for xx in (x, x + w - t):
            b.box(xx, y + j * (h - t) / (ny - 1), t, t)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    im = tl.commons("File:A Modern Road-Roller in 1893.jpg", WORK, 1920).convert("L")
    if im.width != 1920:
        im = im.resize((1920, 1297), Image.LANCZOS)
    ImageDraw.Draw(im).ellipse([1678, 535, 1786, 592], fill=30)            # the maker's name, painted out
    keep = Image.new("L", im.size, 0)
    ImageDraw.Draw(keep).polygon(ROLLER, fill=255)
    box = (20, 20, 1910, 1105)
    im, keep = im.crop(box), keep.crop(box)
    left, foot, width = at["roller"]
    w = round(width * S); h = round(w * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6)); keep = keep.resize((w, h), Image.LANCZOS)
    art = tl.ramp(np.asarray(im, np.float32) / 255, ((.3, b.p["m"]), (.62, b.p["s"]), (.9, b.p["g"])))
    b.box(0, at["road"], b.cols, b.rows - at["road"], "s")                 # the road, its far edge behind the wheels
    y, x0, x1 = at["dashes"]
    b.path([(x0, y), (x1, y)], "m", 1, 4)
    b.im.paste(Image.fromarray(art), (round(left * S), round(foot * S) - h), keep)
    x0, y0, cols, ew, eh, gx, gy = at["bids"]
    for i in range(8):
        x, y = x0 + (i % cols) * (ew + gx), y0 + (i // cols) * (eh + gy)
        if i < 3:
            envelope(b, x, y, ew, eh, .6)
        else:
            missing(b, x, y, ew, eh, .6, *at["dots"])
    return b.image()

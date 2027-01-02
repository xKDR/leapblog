"""Concerns about how the Medical Council of India thinks about medical malpractice (1 July 2017).

Shows   An old doctor's bag with a page of rules standing in it. The page lists three rules, for patient
        records, for the names of drugs and for money from drug companies. The box for checking each one is
        only a dotted outline.
Yellow  The code of ethics, which nobody enforces.
Finding The council writes its code as moral advice and has no means to enforce it: "these rules are
        ineffectual as the MCI has no system of tracking such gratification or the administrative machinery
        required to investigate and penalise violators."
The real picture: "Leather doctor's bag with contents, English, 1890-1930" (L0058359), Science Museum,
London, Wellcome Collection, CC BY 4.0, Wikimedia Commons. The bag alone is cut out and recoloured, and its
lower right corner, which other things hide in the photograph, is filled in.
https://commons.wikimedia.org/wiki/File:Leather_doctor%27s_bag_with_contents,_English,_1890-1930._The_Wellcome_L0058359.jpg
The three rules are the three parts of the code that the article reviews. Illustrative: the page is drawn
and is not a copy of the code, and the bag is English, not Indian.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/07/concerns-about-how-medical-council-of"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A leather doctor's bag, England, 1890 to 1930. Science Museum, London, Wellcome Collection, CC BY 4.0, via Wikimedia "
          "Commons, changed.")
ALT = ("An old leather doctor's bag with a yellow page of rules standing in it. Beside each of the three rules is an empty "
       "dotted box.")

WORK = tl.CACHE / "concerns-about-how-medical-council-of"
S = tl.U * tl.SS
# the edge of the bag on a copy 1000 wide, and the corner hidden by other things
BAG = [(126, 285), (135, 262), (152, 243), (176, 234), (276, 188), (270, 172), (274, 152), (290, 132), (318, 112), (360, 97), (400, 88),
       (436, 85), (448, 92), (455, 110), (508, 86), (532, 86), (552, 100), (590, 128), (612, 158), (626, 190), (630, 215), (622, 250),
       (600, 288), (560, 306), (444, 350), (250, 455), (232, 452), (216, 420), (205, 375), (196, 340), (160, 332), (134, 312)]
HIDDEN = [(588, 204), (640, 204), (640, 320), (440, 352), (440, 331), (588, 296)]

TURN = -13                                                                # so that it stands almost level

# bag: centre, top, width. page: x, y, width, height and the size of one of its pixels
LAYOUT = {"square": dict(bag=(32, 28.6, 48), page=(18.4, 5, 27.2, 36), u=.87),
          "wide": dict(bag=(32, 16.2, 27.5), page=(24, 2.6, 16, 20), u=.51)}


def rule(b, x, y, u, kind):
    """One rule: its sign, two lines of writing, and a dotted box where the check should be."""
    if kind == "record":
        b.box(x, y, 5 * u, 6 * u)
        for i, n in enumerate((3, 3, 2)):
            b.box(x + u, y + (1 + 1.5 * i) * u, n * u, .8 * u, "y")
    elif kind == "drug":                                                  # a capsule
        r = 1.9 * u
        for t in np.linspace(0, 1, 60):
            b.dot(x + r - .2 * u + t * 1.7 * u, y + 6 * u - r - t * 2.1 * u, r, "m")
        for t in np.linspace(.62, 1, 30):
            b.dot(x + r - .2 * u + t * 1.7 * u, y + 6 * u - r - t * 2.1 * u, r - .65 * u, "y")
    else:                                                                 # a coin
        b.dot(x + 2.5 * u, y + 3 * u, 3 * u); b.dot(x + 2.5 * u, y + 3 * u, 2 * u, "y"); b.box(x + 1.8 * u, y + 2.3 * u, 1.4 * u, 1.4 * u)
    b.box(x + 7.4 * u, y + 1 * u, 8.6 * u, 1.3 * u); b.box(x + 7.4 * u, y + 3.8 * u, 5.8 * u, 1.3 * u)
    left = x + 18.6 * u
    for i in range(4):
        for dx, dy in ((i, 0), (3, i), (i, 3), (0, i)):
            b.box(left + dx * 1.66 * u, y + .1 * u + dy * 1.66 * u, .82 * u, .82 * u)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p, u = b.p, at["u"]
    x, y, w, h = at["page"]
    b.box(x - .6, y - .6, w + 1.2, h + 1.2); b.box(x, y, w, h, "y")
    for i, kind in enumerate(("record", "drug", "money")):
        rule(b, x + 3.6 * u, y + (3.2 + 8.6 * i) * u, u, kind)
    cx, top, wide = at["bag"]
    im = tl.commons("File:Leather doctor's bag with contents, English, 1890-1930. The Wellcome L0058359.jpg", WORK, 1280)
    f, k = im.size[0] / 1000, wide * S / 504
    shape_ = Image.new("L", im.size, 0)
    ImageDraw.Draw(shape_).polygon([(a * f, c * f) for a, c in BAG], fill=255)
    ImageDraw.Draw(im).polygon([(a * f, c * f) for a, c in HIDDEN], fill=(30, 26, 26))
    box = [round(v * f) for v in (106, 64, 650, 478)]
    size = (round(544 * k), round(414 * k))
    im, shape_ = (v.crop(box).resize(size, Image.LANCZOS).rotate(TURN, Image.BICUBIC, expand=True, fillcolor=c)
                  for v, c in ((im, (235, 235, 240)), (shape_, 0)))
    raw = tl.lum(im)
    g = tl.soft(raw, 7)
    g = np.clip(g + (g - tl.soft(g, 60)) * .9, 0, 1)
    tone = tl.clean(tl.poster(g, (.2, .33, .62), (p["m"], tl.mix(p["m"], p["s"], .4), p["s"], p["q"])), 15)
    bag = ((np.asarray(shape_) > 127) & (tl.soft(raw, 3) < .58)).astype(np.uint8) * 255      # without the white ground
    bag = Image.fromarray(bag).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(11))
    bag = bag.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 127 else 0)
    x0, y0, x1, y1 = bag.getbbox()
    at = (round(cx * S - (x0 + x1) / 2), round(top * S - y0))
    wider = bag.filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 6 else 0)
    b.im.paste(p["m"], at, wider)
    b.im.paste(Image.fromarray(tone), at, bag)
    return b.image()

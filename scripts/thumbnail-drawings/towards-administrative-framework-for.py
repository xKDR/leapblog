"""Thumbnail for "Towards an administrative framework for building public trust in vaccination" (2019-10-17).

Shows: a real old syringe between a question and the place for its answer. The question is asked. The answer is only a
dotted outline.

Yellow: the parents' question. The article, on the Delhi government's order for the measles and rubella campaign: "The
notification did not provide any information with respect to the manner in which the MR campaign was to be carried
out."

The real picture: a hypodermic syringe, Paris, 1851 to 1900. Wellcome Collection (L0058157), CC BY 4.0, via Wikimedia
Commons. Its ground is cut away.
https://commons.wikimedia.org/wiki/File:Hypodermic_syringe,_Paris,_France,_1851-1900_Wellcome_L0058157.jpg

Illustrative: the syringe is French, from the 1800s, and has nothing to do with measles or India. The two speech
bubbles are drawn.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/10/towards-administrative-framework-for"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Hypodermic syringe, Paris, 1851 to 1900. Photograph by Wellcome Collection, CC BY 4.0, via Wikimedia Commons, changed."
ALT = "An old syringe between a yellow speech bubble with a question mark and an empty dotted bubble."

WORK = tl.CACHE / "towards-administrative-framework-for"

ASK = (".####.", "##..##", "....##", "...##.", "..##..", "..##..", "......", "..##..", "..##..")

def ask(b, cx, cy, u, k="m"):
    """A question mark in square pixels of side u, centred."""
    for j, row in enumerate(ASK):
        for i, c in enumerate(row):
            if c == "#":
                b.box(cx + (i - 3) * u, cy + (j - 4.5) * u, u + .02, u + .02, k)

def bubble(b, x, y, w, h, tail, k="y", line="m"):
    """A square speech bubble, its tail stepping down to the left (-1) or the right (1), up if tail is +-2."""
    side, up = (1 if tail > 0 else -1), abs(tail) == 2
    tx = x + (w - 7 if side > 0 else 3)
    for grow, c in ((0, line), (1, k)):
        b.box(x + grow, y + grow, w - 2 * grow, h - 2 * grow, c)
        for i in range(4):
            n = 4 - i
            xx = tx + (4 - n if side > 0 else 0)
            yy = y - i - 1 if up else y + h + i
            if grow and n < 3:
                continue
            ww = n - 2 * grow
            b.box(xx + grow, yy + (grow if up else -grow), ww, 1, c)

# the syringe's outline, traced on a copy of the photograph 960 pixels wide
OUTLINE = [(244, 1168), (290, 1120), (330, 1067), (384, 1003), (407, 984), (411, 960), (430, 940), (436, 908), (447, 899), (462, 897),
           (638, 706), (639, 685), (655, 668), (675, 662), (691, 667), (697, 657), (711, 656), (722, 638), (789, 569), (778, 553),
           (770, 540), (775, 525), (790, 512), (810, 509), (820, 528), (835, 532), (850, 518), (857, 520), (850, 540), (852, 556),
           (864, 565), (863, 582), (850, 598), (832, 604), (820, 598), (816, 582), (806, 580), (800, 592), (738, 656), (723, 669),
           (717, 690), (719, 715), (715, 732), (700, 742), (685, 746), (672, 744), (501, 934), (498, 948), (485, 957), (465, 958),
           (456, 966), (446, 985), (430, 994), (415, 993), (386, 1031), (346, 1072), (300, 1127), (247, 1172)]

def real_syringe(p, wide):
    """The syringe `wide` cells across in flat tones with a dark edge, and the mask that cuts it out of its ground."""
    im = tl.commons("File:Hypodermic syringe, Paris, France, 1851-1900 Wellcome L0058157.jpg", WORK, 1920)
    f = im.width / 960
    im = im.crop((round(230 * f), round(495 * f), round(880 * f), round(1185 * f)))
    k = wide * 50 / 621
    im = im.resize((round(650 * k), round(690 * k)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 4)
    body = Image.new("L", im.size, 0)
    ImageDraw.Draw(body).polygon([((x - 230) * k, (y - 495) * k) for x, y in OUTLINE], fill=255)
    art = tl.clean(tl.poster(g, (.46, .6, .8), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["g"])), 9)
    art[np.asarray(body) < 128] = p["m"]                  # a thin dark edge all round
    edge = body.filter(ImageFilter.MaxFilter(21))
    box = edge.getbbox()
    return Image.fromarray(art).crop(box), edge.crop(box)

# the syringe: cells across, and its bottom right corner; the question's corner; the empty answer's corner
LAYOUT = {"square": (45, (58.5, 57.5), (5.5, 7), (35.5, 38.5)),
          "wide": (31, (49, 34.6), (3.5, 4), (37.5, 17.2))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    wide, (right, foot), (qx, qy), (x, y) = LAYOUT[shape]
    art, m = real_syringe(b.p, wide)
    b.im.paste(art, (round(right * 50) - art.width, round(foot * 50) - art.height), m)
    bubble(b, qx, qy, *((25, 21) if shape == "square" else (20, 17)), -1)
    n, r, u = 11, 7 if shape == "square" else 6, 2.1          # the answer that did not come: an empty dotted bubble
    for i in range(n + 1):
        for j in (0, r):
            if not (j == r and i == n - 2):
                b.box(x + i * u, y + j * u, 1, 1, "m")
    for j in range(1, r):
        for i in (0, n):
            b.box(x + i * u, y + j * u, 1, 1, "m")
    for i, j in ((n - 1, r + 1), (n - 1, r + 2), (n - 2, r + 1)):
        b.box(x + i * u, y + j * u, 1, 1, "m")
    if shape == "square":
        ask(b, qx + 12.5, qy + 10.5, 1.75)
    else:
        ask(b, qx + 10, qy + 8.6, 1.45)
    return b.image()

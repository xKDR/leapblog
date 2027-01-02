"""Measurement of exports in India (15 May 2017).

Shows   An old cargo steamer, from an engineer's plan of 1902, measured twice: by a ruler above it and by a ruler
        below it. The two rulers give very nearly the same length.
Yellow  The two rulers, for the two official measures of exports.
Finding Two separate sources for India's exports tell much the same story, which is rare good news about official
        figures. One is the Reserve Bank's, from money passing through banks, and the other is the Commerce
        Ministry's, from goods passing through customs. The article: "We are pleased to report that there is no
        large discrepancy" and, of their growth over a year, "The rank correlation between the two is 0.93."
The real picture: "Sithonia 1902", plate XI of the Zeitschrift des Vereines deutscher Ingenieure, 1902, the plan of
        the cargo steamer Sithonia, built at Flensburg, public domain, Wikimedia Commons. Only the side view is
        used. Its hull is filled in black and the paper, its stains and its lettering are taken out.
        https://commons.wikimedia.org/wiki/File:Sithonia_1902.JPG
Illustrative: the small difference between the two rulers, one division in thirty, is not a figure from the
article. The ship was German and is not in the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/05/measurement-of-exports-in-india"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("The cargo steamer Sithonia, plate from the Zeitschrift des Vereines deutscher Ingenieure, 1902, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "An engineer's drawing of an old cargo steamer between two yellow rulers, one above and one below, that give almost the same length."

WORK = tl.CACHE / "measurement-of-exports-in-india"
S = tl.U * tl.SS
# on the copy 1920 wide: the side view, and what is filled in
VIEW = (34, 24, 1862, 570)
HULL = [(60, 386), (205, 390), (690, 400), (694, 372), (1086, 372), (1092, 388), (1250, 372), (1254, 428), (1466, 424), (1472, 392),
        (1636, 376), (1640, 364), (1849, 360), (1853, 495), (1838, 535), (1800, 560), (1760, 566), (84, 566), (74, 545), (84, 480), (108, 452), (116, 436), (96, 418), (70, 402)]
HOUSE = [[(694, 318), (838, 318), (850, 330), (912, 330), (965, 330), (985, 318), (1085, 318), (1085, 372), (694, 372)], [(985, 278), (1060, 278), (1060, 320), (985, 320)]]
FUNNEL = [(912, 192), (965, 192), (965, 330), (912, 330)]
# the parts of the sky with rigging in them (the rest is stains and folds in the paper), a fold to leave out, and the
# masts, stays and derrick that are drawn again over their faint lines: points, then thickness
SKY = [[(400, 26), (424, 26), (850, 318), (640, 350), (200, 358), (380, 200)], [(1440, 40), (1456, 40), (1850, 330), (1640, 352), (1250, 370), (1266, 250), (1430, 180)],
       [(692, 270), (1095, 270), (1095, 400), (692, 400)], [(574, 280), (612, 280), (612, 400), (574, 400)], [(1238, 280), (1264, 280), (1264, 400), (1238, 400)],
       [(36, 340), (1850, 340), (1850, 430), (36, 430)], [(70, 400), (150, 400), (150, 570), (70, 570)]]
FOLD = [(1488, 24), (1514, 24), (1514, 336), (1488, 336)]
RIG = [([(412, 30), (412, 386)], 7), ([(415, 62), (845, 320)], 3), ([(414, 180), (700, 284)], 3), ([(410, 180), (238, 354)], 3), ([(1448, 42), (1456, 420)], 7),
       ([(1450, 75), (1838, 346)], 3), ([(1456, 185), (1706, 282)], 3), ([(1452, 185), (1340, 384)], 3), ([(1284, 262), (1440, 188)], 5), ([(1284, 262), (1284, 396)], 5)]

# x, y, w: left, top and width of the ship; rulers: top of each, their height
LAYOUT = {"square": dict(x=4.2, y=24, w=55.6, rulers=(13.4, 44), h=7),
          "wide": dict(x=6.5, y=9.6, w=51, rulers=(2.5, 27.6), h=5.2)}


def ship(b, x, y, w):
    im = tl.commons("File:Sithonia 1902.JPG", WORK, 1920)
    k = w * S / (VIEW[2] - VIEW[0])
    size = (round(w * S), round((VIEW[3] - VIEW[1]) * k))
    im = im.crop(VIEW).resize(size, Image.LANCZOS)
    g = tl.soft(tl.lum(im), 1.5)
    ink = g < tl.soft(g, 14) - .10
    place = lambda pts: [((u - VIEW[0]) * k, (v - VIEW[1]) * k) for u, v in pts]

    def area(*shapes):
        m = Image.new("L", size, 0)
        for pts in shapes:
            ImageDraw.Draw(m).polygon(place(pts), fill=255)
        return np.asarray(m) > 127
    ink &= (area(*SKY) | area(HULL)) & ~area(FOLD)
    hull, house, funnel = area(HULL), area(*HOUSE), area(FUNNEL)
    lines = Image.fromarray((ink * 255).astype(np.uint8))
    for pts, n in RIG:
        ImageDraw.Draw(lines).line(place(pts), fill=255, width=max(3, round(n * k * .8)))
    thick = np.asarray(lines.filter(ImageFilter.MaxFilter(5))) > 127
    out = np.zeros(size[::-1] + (3,), np.uint8)
    out[:] = b.p["g"]
    out[house] = b.p["s"]
    out[thick & ~hull] = b.p["m"]
    out[funnel | hull] = b.p["m"]
    out[ink & hull] = b.p["g"]
    b.im.paste(Image.fromarray(out), (round(x * S), round(y * S)))
    return (VIEW[3] - VIEW[1]) * k / S


def ruler(b, x, y, w, h, n, down):
    """A ruler with n divisions, its marks on the edge that faces the ship."""
    b.box(x, y, w, h)
    b.box(x + .4, y + .4, w - .8, h - .8, "y")
    for i in range(1, n):
        t = h * (.5 if i % 5 == 0 else .3)
        b.box(x + w * i / n - .15, y + h - .4 - t if down else y + .4, .3, t)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    x, w = at["x"], at["w"]
    tall = ship(b, x, at["y"], w)
    y0, y1 = at["rulers"]
    bow = x + w * (1853 - VIEW[0]) / (VIEW[2] - VIEW[0])
    stern = x + w * (50 - VIEW[0]) / (VIEW[2] - VIEW[0])
    step = (bow - stern) / 30
    ruler(b, stern, y0, bow - stern, at["h"], 30, True)
    ruler(b, stern, y1, bow - stern - step, at["h"], 29, False)
    return b.image()

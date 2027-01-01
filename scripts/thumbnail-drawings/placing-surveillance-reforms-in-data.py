"""Thumbnail for "Placing surveillance reforms in the data protection debate" (2018-08-06).

Shows: a telephone of about 1937, with a wire run off it to a drawn pair of headphones.

Yellow: the tap: the wire that carries the words away. The article: requests for surveillance "are then
authorised by another executive agency", with no judge looking first.

The real picture: Western Electric telephone, model 302, designed by Henry Dreyfuss, about 1937, in the
Milwaukee Art Museum. Photograph by Sailko, 2016, CC BY 3.0, Wikimedia Commons. Its cord and dial letters
are left out. https://commons.wikimedia.org/wiki/File:Henry_dreyfuss_per_western_electric_manufacturing_co.,_telefono_modlelo_302,_1937_ca.jpg

Illustrative: the telephone is American and stands for any telephone. The picture shows the listening, not
the missing judge. The maker, designer and year are as the option and the file's title give them.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/08/placing-surveillance-reforms-in-data"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Western Electric telephone, model 302, designed by Henry Dreyfuss, about 1937, in the Milwaukee Art Museum. Photograph by Sailko, 2016, CC BY 3.0, via Wikimedia Commons, changed."
ALT = "An old black telephone with a yellow wire running from it to a pair of headphones."
WORK = tl.CACHE / "placing-surveillance-reforms-in-data"

# the telephone's width in cells, its left and top, the wire, the wire's pixels and the headphones' middle
LAYOUT = {"square": (41, 4.5, 4.5, [(17, 38), (17, 52.6), (36, 52.6)],
                     [(16.4 + i * 2.5, 52) for i in range(7)] + [(16.4, 42 + i * 2.5) for i in range(4)], (47, 50)),
          "wide": (29, 3.5, 2.5, [(12, 23), (12, 32), (39, 32)],
                   [(11.4 + i * 2.5, 31.4) for i in range(10)] + [(11.4, 28.9)], (49, 25.5))}

# the outline of the telephone without its cord, in pixels of the picture at 1920 wide, and its dial
PHONE = ((260, 370), (262, 330), (285, 240), (305, 205), (350, 180), (500, 135), (700, 92), (900, 70), (1050, 66), (1250, 78),
         (1450, 112), (1650, 165), (1770, 215), (1790, 240), (1820, 330), (1840, 430), (1845, 500), (1835, 570), (1810, 625),
         (1760, 655), (1680, 665), (1600, 655), (1500, 620), (1455, 600), (1480, 720), (1520, 880), (1550, 1080), (1570, 1165),
         (1568, 1230), (1558, 1350), (1550, 1395), (1480, 1412), (1400, 1408), (1360, 1390), (780, 1395), (770, 1415), (700, 1430),
         (610, 1420), (580, 1390), (572, 1300), (568, 1200), (575, 1100), (590, 900), (605, 700), (613, 590), (560, 600), (480, 632),
         (400, 650), (340, 640), (310, 600), (280, 540), (262, 450))
HOLES = ((997, 489), (1108, 486), (1208, 537), (902, 549), (848, 645), (852, 760), (911, 852), (1012, 908), (1130, 906), (1224, 843))


def draw(shape):
    b = tl.Board(shape, PAPER)
    across, left, up, wire, ticks, (cx, cy) = LAYOUT[shape]
    p, s = b.p, tl.U * tl.SS
    k = across * s / 1585
    im = tl.commons("File:Henry dreyfuss per western electric manufacturing co., telefono modlelo 302, 1937 ca.jpg", WORK, 1920)
    im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 4)
    art = tl.clean(tl.poster(g, (.17, .3, .5), (p["m"], tl.mix(p["m"], p["s"], .4), p["s"], p["q"])), 9)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in PHONE], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(6))) > 127
    yy, xx = np.mgrid[:im.size[1], :im.size[0]] / k
    core = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((im.size[0] // 4, im.size[1] // 4)).filter(ImageFilter.MinFilter(15)).resize(im.size)) > 127
    m &= core | (tl.soft(tl.lum(im), 2) < .5)        # no rim of the white table round the edge
    gaps = (yy > 290) & (yy < 410) & (((xx > 645) & (xx < 735)) | ((xx > 1368) & (xx < 1440))) & (g > .55)
    art = Image.fromarray(art)
    d = ImageDraw.Draw(art)
    disc = lambda x, y, r, c: d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=c)
    disc(1062, 706, 287, p["m"])                     # the dial, without its letters
    for x, y in HOLES:
        disc(x, y, 47, p["g"])
    disc(1066, 695, 126, p["s"])
    d.polygon([(x * k, y * k) for x, y in ((1220, 752), (1290, 772), (1362, 764), (1350, 810), (1285, 802))], fill=p["q"])
    x0, y0 = left - 260 * k / s, up - 66 * k / s
    # the tap: a wire off the telephone's foot, carrying words to the headphones
    b.line(wire, 2.6, "y")
    for x, y in ticks:
        b.box(x, y, 1.2, 1.2)
    b.im.paste(art, (round(x0 * s), round(y0 * s)), Image.fromarray(((m & ~gaps) * 255).astype(np.uint8)))
    b.d = ImageDraw.Draw(b.im)                     # the headphones
    for r, c in ((11, "m"), (8.9, "g")):
        b.dot(cx, cy, r, c)
    b.box(cx - 11, cy, 22, 12, "g")
    for q in (-1, 1):
        x = cx + q * 9.9
        b.box(x - 2.7, cy - .6, 5.4, 9.4); b.box(x - q * 3.6 - .7, cy + .5, 1.4, 7.2)
    return b.image()

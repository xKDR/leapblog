"""Thumbnail for "Diagnosing and overcoming sustained food price volatility: Enabling a national market for food"
(2018-08-06).

Shows: an onion from a French seed merchant's book of 1883, with a price line that leaps and falls.

Yellow: the price line: boom, bust and boom again. The article: "Hence, the system teeters between boom and bust."

The real picture: "Ognon de Madere rond" from Vilmorin-Andrieux, Les plantes potageres, Paris, 1883, public
domain, Wikimedia Commons. https://commons.wikimedia.org/wiki/File:Ognon_de_Mad%C3%A8re_rond_Vilmorin-Andrieux_1883.png

Illustrative: the line is not price data. The article speaks of food in general and does not single out onions.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/08/diagnosing-and-overcoming-sustained"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Engraving of an onion, from Vilmorin-Andrieux, Les plantes potagères, Paris, 1883, public domain, via Wikimedia Commons, changed."
ALT = "An engraved onion with a yellow price line that leaps and falls."
WORK = tl.CACHE / "diagnosing-and-overcoming-sustained"

PRICE = ((5.5, 18), (10.5, 26), (19.2, 7), (28.5, 25.5), (34.5, 15.5), (40.5, 21.5), (47.5, 5.5), (54, 27.5), (58.5, 14))
# the bulb's width in cells, its middle, its foot, the price line and the line's weight
LAYOUT = {"square": (28, 32, 59, PRICE, 1),
          "wide": (20.5, 16.5, 34, tuple((31.5 + (x - 5.5) * 29 / 53, 6 + (y - 5.5) * 24 / 22) for x, y in PRICE), .9)}

# the outline of the engraved onion, in pixels of the picture (729 x 812)
BULB = ((112, 170), (120, 190), (135, 225), (139, 290), (132, 340), (120, 410), (110, 490), (110, 530), (118, 580), (135, 610),
        (165, 655), (195, 695), (230, 730), (270, 750), (330, 760), (400, 763), (460, 762), (510, 752), (540, 735), (565, 705),
        (590, 675), (600, 650), (620, 600), (635, 545), (640, 500), (637, 450), (625, 395), (600, 345), (560, 300), (500, 258),
        (450, 243), (405, 232), (400, 240), (330, 230), (250, 221), (215, 208), (190, 178), (172, 160), (166, 140), (168, 100),
        (160, 82), (152, 110), (150, 35), (140, 30), (130, 52), (128, 20), (112, 14), (100, 40), (112, 75), (120, 130), (128, 150), (122, 162))


def draw(shape):
    b = tl.Board(shape, PAPER)
    across, mid, foot, price, t = LAYOUT[shape]
    p = b.p
    im = tl.commons("File:Ognon de Madère rond Vilmorin-Andrieux 1883.png", WORK, None)
    s = tl.U * tl.SS
    k = across * s / 530                             # the bulb's width
    big = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    g = tl.soft(tl.lum(big), 4)
    art = tl.clean(tl.poster(g, (.3, .47, .68), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 9)
    m = Image.new("L", big.size, 0)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in BULB], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(9))) > 127
    yy, xx = np.mgrid[:big.size[1], :big.size[0]] / k
    roots = (xx > 500) & (xx < 680) & (yy > 685) & (yy < 795) & (g < .62) & ~m
    art[roots] = p["m"]
    at = (round((mid - 375 * k / s) * s), round((foot - 790 * k / s) * s))
    b.line(price, 1.7 * t, "y")
    for x, y in price:
        b.box(x - 1.1 * t, y - 1.1 * t, 2.2 * t, 2.2 * t)
    b.im.paste(Image.fromarray(art), at, Image.fromarray(((m | roots) * 255).astype(np.uint8)))
    return b.image()

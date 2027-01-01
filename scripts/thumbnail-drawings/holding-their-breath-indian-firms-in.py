"""Thumbnail for "Holding their breath: Indian firms in an interruption of revenue" (2020-04-03).

Shows: a real brass diving helmet. Through its window the air is running low, and the bubbles that leave
it are coins.

Yellow: the air that is left, and the coins that escape.

Finding: with no sales, no new credit and no wage cuts, more than half of 16,300 firms cannot last 90
days. The article: "54.8% (8,927 firms) that have 90 days or less of liquidity cover for MC1."

The real picture: a Siebe Gorman diving helmet in the Marinmuseum, Karlskrona, Sweden. Photograph by
Daderot, CC0, Wikimedia Commons. The museum round it is cut away and the maker's name is painted out.
https://commons.wikimedia.org/wiki/File:Diving_helmet,_Siebe_Gorman_%26_Co._Submarine_Engineers_London_-_Marinmuseum,_Karlskrona,_Sweden_-_DSC08864.JPG

Illustrative: the helmet stands for holding one's breath. The level in the window is not 54.8 per cent and
the five coins are not a figure.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/04/holding-their-breath-indian-firms-in"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Siebe Gorman diving helmet, Marinmuseum, Karlskrona, Sweden. Photograph by Daderot, 2014, CC0, via Wikimedia Commons, changed."
ALT = "A brass diving helmet with its air running low and yellow coins rising from it like bubbles."

WORK = tl.CACHE / "holding-their-breath-indian-firms-in"
NAME = "File:Diving helmet, Siebe Gorman & Co. Submarine Engineers London - Marinmuseum, Karlskrona, Sweden - DSC08864.JPG"
# the helmet, traced on a copy 960 pixels wide
HELMET = [(480, 50), (560, 57), (640, 90), (705, 140), (752, 200), (778, 262), (784, 288), (800, 281), (862, 281), (868, 312), (862, 342),
          (853, 352), (853, 400), (866, 450), (866, 500), (850, 570), (822, 635), (800, 655), (775, 690), (752, 702), (735, 704), (745, 745),
          (775, 752), (800, 712), (806, 706), (818, 745), (812, 780), (832, 830), (842, 885), (843, 925), (850, 940), (844, 958), (862, 970),
          (866, 990), (845, 1000), (838, 1030), (815, 1090), (775, 1150), (735, 1205), (748, 1240), (760, 1275), (752, 1287),
          (735, 1270), (718, 1215), (650, 1265), (570, 1295), (510, 1302), (538, 1335), (535, 1350), (505, 1340), (462, 1303), (390, 1297),
          (300, 1262), (230, 1215), (170, 1135), (135, 1050), (118, 965), (112, 945), (85, 950), (68, 940), (75, 920), (105, 910), (110, 860),
          (120, 800), (140, 765), (148, 735), (155, 700), (142, 660), (147, 640), (130, 610), (108, 540), (103, 470), (110, 390), (122, 345),
          (136, 335), (150, 303), (188, 298), (205, 240), (235, 190), (285, 130), (345, 85), (410, 58)]

# finished pixels to a pixel of the 960 copy; the helmet's left and top in cells; the coins
LAYOUT = {"square": (1.02, 5.6, 6, ((46.2, 37.4, 1.8), (51, 31.4, 2.4), (46.6, 24.6, 3), (53.4, 18.4, 3.6), (47.2, 10.6, 4.3))),
          "wide": (.64, 9.5, 2, ((33, 26.5, 1.8), (39.5, 22, 2.4), (43, 14.8, 3), (51, 13.5, 3.6), (55.5, 5.6, 4.3)))}


def coin(b, x, y, r):
    """A gold coin: a disc with a rim."""
    b.dot(x, y, r, "y")
    b.dot(x, y, r * .74, "m"); b.dot(x, y, r * .62, "y")


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    k, left, top, coins = LAYOUT[shape]
    e = k / 1.02                                                          # the filters shrink with the helmet
    odd = lambda v: max(3, int(v * e) // 2 * 2 + 1)
    im = tl.commons(NAME, WORK, 960)
    f = im.size[0] / 960
    im = im.crop((round(60 * f), round(40 * f), round(880 * f), round(1360 * f)))
    size = (round(820 * k * 2), round(1320 * k * 2))
    im = im.resize(size, Image.LANCZOS)
    g = tl.soft(tl.lum(im), 5.5 * e)
    dark = tl.mix(p["m"], p["s"], .5)
    art = Image.fromarray(tl.clean(tl.poster(g, (.31, .47, .70), (p["m"], dark, p["s"], p["q"])), odd(11)))
    at = lambda x, y: ((x - 60) * k * 2, (y - 40) * k * 2)
    d = ImageDraw.Draw(art)
    oval = lambda cx, cy, rx, ry, c: d.ellipse([*at(cx - rx, cy - ry), *at(cx + rx, cy + ry)], fill=c)
    oval(483, 1020, 98, 62, p["s"]); oval(483, 1020, 86, 50, dark)               # the maker's plate, without its name
    oval(500, 517, 168, 171, p["m"])                                             # the window
    full = Image.new("L", size, 0)
    ImageDraw.Draw(full).ellipse([*at(500 - 146, 517 - 149), *at(500 + 146, 517 + 149)], fill=255)
    a = np.array(art)
    low = np.asarray(full) > 127
    low[:round(at(0, 560)[1])] = False
    a[low] = p["y"]
    art = Image.fromarray(a)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon([at(*q) for q in HELMET], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(7 * e)).point(lambda v: 255 if v > 127 else 0)
    big = Image.new("L", b.im.size, 0)
    big.paste(mask, (round(left * 50), round(top * 50)))
    b.im.paste(p["m"], (0, 0), big.filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 22 else 0))   # a dark edge
    b.im.paste(art, (round(left * 50), round(top * 50)), mask)
    b.d = ImageDraw.Draw(b.im)
    for x, y, r in coins:
        coin(b, x, y, r)
    return b.image()

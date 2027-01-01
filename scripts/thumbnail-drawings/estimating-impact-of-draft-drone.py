"""Thumbnail for "Estimating the impact of the draft drone regulations" (2018-03-19).

Shows: a real camera drone in front of a no-entry sign, with ten squares, one of them yellow.

Yellow: the no-entry sign, and one square in ten: the people who live inside the no-fly zone. The article:
"8-10% of the total population of India will be affected by the no-fly zone."

The real picture: "Quadcopter camera drone in flight", photograph by Josh Sorenson, 2018, CC0, Wikimedia
Commons. https://commons.wikimedia.org/wiki/File:Quadcopter_camera_drone_in_flight.jpg

Rounded: one in ten stands for the article's estimates of 8.75 to 10.67 per cent of the population. The
picture says that drones are banned, and not that the ban is along the land border (within 50 km). The drone
is a common model and stands for civilian drones in general; the maker's name and the lettering on the lens
are painted out. The outline of the drone was traced by hand.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/03/estimating-impact-of-draft-drone"
PAPER = "blush"
KIND = "real picture"
CREDIT = 'A camera drone in flight. Photograph by Josh Sorenson, 2018, CC0, via Wikimedia Commons, changed.'
ALT = 'A camera drone in front of a yellow no-entry sign, with ten squares of which one is yellow.'

WORK = tl.CACHE / "estimating-impact-of-draft-drone"
S = tl.U * tl.SS


PHOTO = "File:Quadcopter camera drone in flight.jpg"
# the outline of the drone, traced on the copy 1920 pixels wide
SOLID = [
    [(398, 590), (420, 580), (420, 520), (440, 492), (458, 487), (476, 492), (488, 520), (488, 578), (640, 548), (710, 600), (710, 670),
     (610, 664), (520, 640), (440, 634), (402, 618)],
    [(594, 360), (596, 340), (625, 325), (655, 340), (658, 360), (668, 372), (667, 446), (680, 465), (760, 480), (900, 510), (1080, 545),
     (1200, 568), (1284, 580), (1283, 505), (1298, 492), (1305, 474), (1330, 467), (1355, 474), (1360, 492), (1365, 505), (1363, 582),
     (1382, 590), (1382, 612), (1358, 638), (1320, 643), (1278, 634), (1200, 655), (1112, 665), (1060, 678), (1000, 715), (960, 735),
     (906, 744), (904, 796), (862, 798), (862, 826), (925, 828), (938, 850), (958, 852), (962, 880), (956, 910), (938, 914), (925, 940),
     (792, 940), (786, 912), (752, 912), (743, 885), (752, 858), (786, 856), (790, 800), (824, 795), (822, 742), (760, 742), (735, 722),
     (700, 690), (690, 600), (655, 520), (620, 515), (568, 492), (568, 446), (580, 440), (580, 372)]]
LEGS = [[(738, 610), (727, 700), (700, 820), (668, 940), (645, 963), (564, 974), (564, 930), (590, 790), (638, 660)],
        [(1086, 670), (1097, 740), (1104, 860), (1100, 980), (1085, 1008), (950, 1020), (943, 980), (943, 735)]]
BLADES = [[(592, 346), (500, 342), (400, 346), (330, 338), (385, 360), (450, 386), (540, 394), (592, 370)],
          [(658, 352), (800, 340), (940, 330), (800, 356), (658, 366)],
          [(1362, 494), (1480, 498), (1600, 516), (1670, 520), (1600, 545), (1410, 547), (1362, 515)],
          [(1302, 488), (1200, 466), (1090, 448), (1200, 480), (1302, 502)],
          [(484, 510), (600, 515), (640, 532), (560, 546), (484, 530)],
          [(436, 500), (330, 486), (220, 474), (330, 498), (436, 514)]]


def drone(p, width):
    """The drone of the photograph in flat tones, `width` drawing pixels for 1920, and the mask that cuts it out."""
    im = tl.commons(PHOTO, WORK, 1920)
    k = 2
    im = im.resize((1920 * k, 1280 * k), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 4)
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    up = lambda pts: [(x * k, y * k) for x, y in pts]
    for s in SOLID:
        d.polygon(up(s), fill=255)
    for leg in LEGS:
        d.line(up(leg), fill=255, width=30 * k, joint="curve")
    out = tl.clean(tl.poster(g, (.42, .6, .79, .9), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"])), 9)
    art = Image.fromarray(out)
    a = ImageDraw.Draw(art)
    a.rectangle([850 * k, 670 * k, 940 * k, 702 * k], fill=p["s"])            # the maker's name
    a.ellipse([858 * k, 836 * k, 934 * k, 918 * k], fill=p["m"])              # the lens, without its lettering
    a.ellipse([876 * k, 858 * k, 914 * k, 898 * k], fill=p["s"])
    a.ellipse([886 * k, 869 * k, 904 * k, 888 * k], fill=p["m"])
    edge = m.filter(ImageFilter.MinFilter(15))                                 # a dark line round the pale body
    rim = np.asarray(m).astype(int) - np.asarray(edge) > 127
    arr = np.array(art); arr[rim] = p["m"]
    art = Image.fromarray(arr)
    a = ImageDraw.Draw(art)
    for s in BLADES:
        a.polygon(up(s), fill=p["m"]); d.polygon(up(s), fill=255)
    size = (round(width), round(width * 1280 / 1920))
    return art.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)


def draw(shape):
    b = tl.Board(shape, PAPER)
    wide = shape == "wide"
    # the sign's middle and size, and the drone's width in cells
    cx, cy, R, across = (24, 18, 15.6, 49) if wide else (32, 27.6, 21.6, 68)
    f = R / 21.6
    b.dot(cx, cy, R, "y"); b.dot(cx, cy, R - 4.4 * f, "g")
    u = (R - 3.4 * f) * .7071
    b.line([(cx - u, cy - u), (cx + u, cy + u)], 4.4 * f, "y")
    k = across / 1920                                          # cells for one pixel of the photograph
    art, m = drone(b.p, across * S)
    b.im.paste(art, (round((cx - 900 * k) * S), round((cy - 690 * k) * S)), m)
    b.d = ImageDraw.Draw(b.im)
    for i in range(10):
        if wide:     # the ten in two columns beside the sign
            b.box(47.5 + (i % 2) * 6.5, 4 + (i // 2) * 6, 4, 4, "y" if i == 0 else "m")
        else:
            b.box(7 + i * 5.2, 54.6, 3.2, 3.2, "y" if i == 0 else "m")
    return b.image()

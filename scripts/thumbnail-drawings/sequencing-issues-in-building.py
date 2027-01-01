"""Thumbnail for "Sequencing issues in building jurisprudence: The problems of large bankruptcy cases" (2018-07-07).

Shows   The liner Mauretania with the small Turbinia, the first boat driven by steam turbines, alongside. Turbines were
        tried in the small boat first and used in the giant ship years later.
Yellow  The small boat and its course ahead: the small case that should go first.
Finding "The right way to build State capacity for the bankruptcy reform is to first bring a large number of small
        cases to judges."
Picture EB1911, Ship, Cunard Liner, Mauretania, with Turbinia alongside. Unknown photographer, Encyclopaedia
        Britannica, 1911. Public domain, Wikimedia Commons.
Changed The ship is cut out along an outline read off by hand and put in flat tones; the water, the lower hull,
        the stripe, the masts, the stays and the Turbinia are redrawn. The dotted course is ours.
Illustrative / not verified  The picture is a comparison: nothing in it is a court or a case. The Commons page confirms
        that the Turbinia (1894) was the first steamship driven by steam turbines; that the Mauretania (1906) had
        turbines is general knowledge, not checked against a source here. It was not the first liner with them.
"""
import pathlib
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/07/sequencing-issues-in-building"
PAPER = "sage"
KIND = "real picture"
CREDIT = "The Mauretania with the Turbinia alongside. Unknown photographer, in the Encyclopaedia Britannica, 1911, public domain, via Wikimedia Commons, changed."
ALT = "A large old ocean liner with a very small yellow steamboat alongside it, a dotted yellow course ahead of the boat."
WORK = tl.CACHE / "sequencing-issues-in-building"


# outlines on the photograph, in its own pixels (1035 x 875)
LINER = [(55, 560), (100, 558), (108, 535), (150, 516), (222, 498), (222, 404), (262, 402), (262, 486), (280, 484), (280, 378),
         (323, 375), (325, 470), (353, 458), (352, 343), (400, 340), (406, 440), (442, 444), (440, 299), (494, 296), (506, 424),
         (560, 408), (636, 424), (660, 462), (752, 448), (925, 421), (928, 688), (620, 688), (80, 672), (66, 640)]
MASTS = [((618, 64), (662, 462), 9), ((167, 352), (171, 520), 5)]
STAYS = [((622, 84), (896, 428)), ((646, 234), (868, 420)), ((622, 84), (588, 410)), ((650, 300), (728, 450)), ((169, 362), (222, 480)),
         ((169, 362), (112, 536))]
# outlines on the square picture, in its pixels (1600 x 1600)
HULL = [(98, 1152), (300, 1108), (480, 1062), (780, 1002), (1060, 948), (1225, 892), (1505, 838), (1511, 1272), (275, 1268), (128, 1262)]
STRIPE = [(140, 1224), (420, 1222), (800, 1207), (1508, 1178)]
WATER = ((96, 1372, 380), (560, 1340, 300), (980, 1372, 440), (300, 1450, 460), (900, 1450, 250), (1250, 1500, 230), (110, 1516, 170))


def scene(water):
    """The square picture at twice its size; `water` are the pale strokes on the sea."""
    b = tl.Board("square", PAPER)
    p = b.p
    im = tl.commons("File:EB1911 Ship, Cunard Liner, Mauretania, with Turbinia alongside.jpg", WORK, 1280)
    k, x0, y0 = 3200 / 980, 2, -92                      # 980 pixels of the photograph fill the width
    at = lambda q: ((q[0] - x0) * k, (q[1] - y0) * k)
    cells = lambda q: (at(q)[0] / 50, at(q)[1] / 50)
    wide = Image.new("RGB", (980, 980))
    wide.paste(im, (-x0, -y0))
    g = tl.lum(wide.resize((3200, 3200), Image.BICUBIC))

    def area(pts):
        m = Image.new("L", (3200, 3200), 0)
        ImageDraw.Draw(m).polygon([at(q) for q in pts], fill=255)
        return np.asarray(m) > 127
    dark = tl.mix(p["m"], p["s"], .5)
    ship = tl.clean(tl.poster(tl.soft(g, 4), (.27, .42, .58), (p["m"], dark, p["s"], p["g"])), 9)
    out = np.zeros((3200, 3200, 3), np.uint8)
    out[:] = p["g"]
    out[2 * 1226:] = p["q"]
    liner = area(LINER)
    liner[2 * 1150:] = False                            # from here down the hull is redrawn
    out[liner] = ship[liner]
    b.ground(out)
    for a, c, w in MASTS:
        b.line([cells(a), cells(c)], w * k / 50, "m")
    for a, c in STAYS:
        b.line([cells(a), cells(c)], .18, "m")
    px = lambda pts: [(x / 25, y / 25) for x, y in pts]
    b.poly(px(HULL), "m")                               # one flat black, and no ship's name
    b.line(px(STRIPE), .24, "s")
    for x, y, w in water:
        b.box(x / 25, y / 25, w / 25, .6, "g")
    # the Turbinia, at its own place and size in the photograph
    b.poly(px([(652, 1232), (1012, 1236), (1000, 1270), (676, 1268)]), "y")
    for x, y, w in ((698, 1212, 34), (750, 1204, 30), (812, 1182, 32), (880, 1204, 30), (926, 1216, 34)):
        b.box(x / 25, y / 25, w / 25, (1236 - y) / 25, "y")
    b.box(899 / 25, 1136 / 25, 6 / 25, 80 / 25, "y")
    for i in range(10):                                 # its course: it goes first
        b.box((1043 + i * 53) / 25, 1240 / 25, .88, .88, "y")
    return b


def draw(shape):
    if shape == "square":
        return scene(WATER).image()
    # the same ship smaller, on a wider sea and sky
    s, dx, dy = .76, 181, -149
    ship = scene(()).im.resize((round(3200 * s),) * 2, Image.LANCZOS)
    b = tl.Board("wide", PAPER)
    horizon = round(1226 * s + dy)
    b.box(0, horizon / 25, 64, 36 - horizon / 25, "q")
    b.im.paste(ship, (2 * dx, 2 * dy))
    for x, y, w in ((60, 842, 210), (330, 870, 190), (640, 842, 260), (1000, 866, 300), (1390, 840, 150), (1450, 884, 100)):
        b.box(x / 25, y / 25, w / 25, .48, "g")
    return b.image()

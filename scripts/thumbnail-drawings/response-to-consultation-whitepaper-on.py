"""Thumbnail for "Response to the consultation whitepaper on 'Strategy for National Open Digital
Ecosystems (NODEs)'" (2020-07-12).

Shows: a real old telephone exchange. It has many sockets, but every cord goes to one of them.

Yellow: the one socket and the eight cords that all go to it. The article: "excessive centralisation can reduce
competition, innovation, and produce unsecure systems."

The real picture: a Western Electric 555 switchboard at the Telephone Museum, Waltham, Massachusetts,
photograph by Daderot, 2018, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Western_Electric_555_PBX_switchboard_-_Telephone_Museum_-_Waltham,_Massachusetts_-DSC08206.jpg

Changed: the papers, labels and notices on the board are painted out. The sockets are drawn again, fewer and
larger than the real ones. The large socket, the cords and the desk below are drawn; the real board has
its own desk, with a telephone on it, which is left out. In the wide picture the drawn desk is lower.

Illustrative: an old telephone exchange stands for a digital platform. It is not in the article, and eight cords
is not a number from it.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/07/response-to-consultation-whitepaper-on"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A Western Electric 555 telephone switchboard at the Telephone Museum, Waltham, Massachusetts. Photograph by Daderot, 2018, "
          "CC0, via Wikimedia Commons, changed.")
ALT = "An old telephone switchboard with many sockets, where all eight yellow cords run to one large yellow socket."

WORK = tl.CACHE / "response-to-consultation-whitepaper-on"
S = tl.U * tl.SS

# the exchange, as points on the photograph 1920 pixels wide
CASE = [(330, 112), (1470, 122), (1600, 196), (1672, 224), (1650, 262), (1598, 480), (1560, 742), (1574, 884), (1560, 962), (248, 962), (232, 884), (244, 750),
        (122, 240), (124, 206), (160, 196)]


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:Western Electric 555 PBX switchboard - Telephone Museum - Waltham, Massachusetts -DSC08206.jpg", WORK, 1920)
    # cells: the board's width and its upper left corner
    span, ox, oy = (47, 8.5, 1.7) if shape == "wide" else (56, 4, 7.5)
    f = span / 56                                            # the size of the drawn parts beside those of the square
    wide, left, top = 1554, 122, 112
    d = ImageDraw.Draw(im)
    grey = lambda v: (v, v, v)
    d.polygon([(330, 112), (1470, 122), (1600, 222), (170, 212)], fill=grey(205))          # the top, with its papers taken off
    d.polygon([(168, 214), (1614, 224), (1606, 334), (186, 334)], fill=grey(140))          # the front board, without its labels
    d.rectangle([880, 330, 942, 622], fill=grey(40))
    d.polygon([(664, 640), (1158, 640), (1158, 744), (664, 744)], fill=grey(62))
    for x0, x1 in ((340, 872), (950, 1470)):                 # the two banks of sockets, cleaned; the sockets are drawn again below
        d.rectangle([x0, 330, x1, 612], fill=grey(40))
    k = span * S / wide
    h = round((962 - top) * k)
    cut = Image.new("L", im.size, 0)
    ImageDraw.Draw(cut).polygon(CASE, fill=255)
    part = (left, top, left + wide, 962)
    art = im.crop(part).resize((span * S, h), Image.LANCZOS)
    cut = cut.crop(part).resize((span * S, h), Image.LANCZOS)
    g = tl.soft(tl.lum(art), 9 * f)
    out = tl.clean(tl.poster(g, (.22, .40, .62, .86), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"])), 15 if f == 1 else 13)
    b.im.paste(Image.fromarray(out), (round(ox * S), round(oy * S)), cut)
    at = lambda x, y: (ox + (x - left) * k / S, oy + (y - top) * k / S)
    hub = at(911, 474)
    lines = []
    for x in (466, 590, 714, 838, 984, 1108, 1232, 1356):
        a = at(x, 800)
        c = (a[0] + (hub[0] - a[0]) * .12, hub[1] + 2.5 * f)
        lines.append([((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * hub[0],
                       (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * hub[1]) for t in np.linspace(0, 1, 260)])
    for row in range(4):                                     # the sockets
        for i in range(8):
            for x0 in (378 + row * 6, 1000 - row * 4):
                q = at(x0 + i * (64 - row * .8), 372 + row * 66)
                if math.dist(q, hub) > 4.4 * f and min(math.dist(q, c) for l in lines for c in l) > 1.5 * f:
                    b.dot(*q, .62 * f, "s")
    for w, kk in ((1.5 * f, "m"), (.85 * f, "y")):           # the cords
        for l in lines:
            for x, y in l:
                b.dot(x, y, w / 2, kk)
    for l in lines:
        x, y = l[0]
        b.box(x - .9 * f, y - .9 * f, 1.8 * f, 3.2 * f, "m")
        b.box(x - .6 * f, y - .6 * f, 1.2 * f, 2.6 * f, "y")
    b.dot(*hub, 3.5 * f, "m")
    b.dot(*hub, 3 * f, "y")
    b.dot(*hub, 1.3 * f, "m")
    y = oy + h / S                                           # the desk it stands on
    if shape == "square":
        b.box(4, y - .1, 56, 2, "m")
        b.box(8, y + 1.9, 48, 14.5, "s")
        for x in (8, 53.5):
            b.box(x, y + 1.9, 2.5, 16.5, "m")
        b.frame(13.5, y + 5, 37, 8.3, "m", .5)
    else:
        b.box(5, y - .1, 54, 1.6, "m")
        b.box(8.5, y + 1.5, 47, 4.3, "s")
        for x in (8.5, 53.5):
            b.box(x, y + 1.5, 2, 5.3, "m")
        b.frame(13, y + 2.5, 38, 2.3, "m", .4)
    return b.image()

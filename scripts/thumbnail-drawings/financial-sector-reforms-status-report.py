"""Thumbnail for "Financial sector reforms: A status report, 2017" (2017-02-17).

Shows: an engineer's drawing of a steam engine, heading right. Under it is a row of eleven coins. Nine are on the
move to the right with the engine, and two go the other way.

Yellow: the nine areas that are moving forward.

Finding: most of the reforms are on the way and two are going wrong. The article goes through ten numbered areas
and then an eleventh subject, the bad loans of the public sector banks, and ends: "Most of the reforms seems to be
headed in the correct direction. Direct tax administration and the NPA problem of PSBs seem to be the exceptions."
Eleven less those two is nine. The article says "most" and gives no count: the count is ours, and some of the nine
have only begun to move (the market for government securities "appears to have lost traction").

The real picture: "A Steam Engine", ink and watercolour drawing, 1870, artist given as anonymous (there is a faint
signature on the sheet), public domain, Wikimedia Commons. Cut out from its paper and recoloured; the rails are
redrawn. https://commons.wikimedia.org/wiki/File:Anon_-_A_Steam_Engine_-_11911.jpg
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/02/financial-sector-reforms-status-report"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A steam engine. Ink and watercolour drawing, artist not named, 1870, public domain, via Wikimedia Commons, changed."
ALT = ("An old engineer's drawing of a steam engine heading right. Under it nine yellow coins move to the right with it, and "
       "two black ones move to the left.")

WORK = tl.CACHE / "financial-sector-reforms-status-report"
S = tl.U * tl.SS
# the engine's outline on the part of the sheet named in PART, enlarged to 1800 x 1050
PART = (50, 160, 1250, 860)
BODY = [[(48, 434), (260, 434), (260, 352), (276, 335), (362, 333), (398, 302), (404, 190), (388, 168), (460, 168), (443, 190),
         (450, 302), (486, 332), (575, 335), (606, 352), (851, 352), (851, 325), (876, 320), (876, 230), (857, 196), (882, 190),
         (900, 155), (930, 133), (965, 126), (1000, 133), (1030, 155), (1048, 190), (1073, 197), (1056, 230), (1053, 320), (1078, 326),
         (1078, 352), (1340, 352), (1340, 338), (1368, 330), (1386, 265), (1393, 95), (1376, 60), (1345, 35), (1390, 22), (1470, 22),
         (1516, 37), (1485, 65), (1475, 95), (1482, 265), (1498, 330), (1520, 337), (1520, 654), (1671, 654), (1671, 692), (1734, 692),
         (1745, 680), (1758, 692), (1758, 755), (1745, 763), (1734, 748), (1671, 755), (1620, 758), (1345, 862), (1238, 862),
         (1180, 740), (1090, 740), (1090, 825), (1060, 825), (1060, 745), (890, 740), (800, 822), (725, 822), (640, 720), (585, 720),
         (585, 872), (190, 872), (130, 860), (84, 860), (84, 758), (38, 758), (38, 652), (48, 650)],
        [(1516, 292), (1541, 287), (1544, 262), (1572, 262), (1576, 288), (1604, 283), (1604, 355), (1566, 350), (1566, 376), (1552, 376),
         (1550, 350), (1516, 344)],
        [(200, 278), (243, 268), (246, 378), (262, 380), (262, 420), (232, 418), (230, 292), (200, 288)],
        [(296, 305), (306, 272), (318, 260), (330, 272), (338, 305), (328, 340), (308, 340)]]
WHEELS = [(232, 818, 133), (765, 716, 231), (1294, 818, 133)]


def picture():
    f = next(iter((WORK / "sources").glob("*anon-a-steam-engine*")), None)
    return Image.open(f).convert("RGB") if f else tl.commons("File:Anon - A Steam Engine - 11911.jpg", WORK, 1280)


def engine(b, x, base, w):
    """The engine w cells long, its left end at x and its wheels on base."""
    im = picture()
    q, k = im.size[0] / 1280, w / 1720
    size = (round(1800 * k * S), round(1050 * k * S))
    im = im.crop([round(v * q) for v in PART]).resize(size, Image.LANCZOS)
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    z = k * S
    for part in BODY:
        d.polygon([(u * z, v * z) for u, v in part], fill=255)
    for u, v, r in WHEELS:
        d.ellipse([(u - r) * z, (v - r) * z, (u + r) * z, (v + r) * z], fill=255)
    g = tl.lum(im)
    near = g / np.maximum(tl.soft(g, 14 * z / 2), .2)            # thin ink lines, against what is round them
    p = b.p
    tone = tl.poster(tl.soft(g, 3), (.47, .62, .74), (p["m"], tl.mix(p["m"], p["s"], .45), p["s"], p["q"]))
    line = Image.fromarray(((tl.soft(near, 1.2) < .885) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    tone[np.asarray(line) > 0] = p["m"]
    edge = mask.filter(ImageFilter.MinFilter(7))                 # a firm outline all round
    tone[(np.asarray(mask) > 127) & (np.asarray(edge) < 127)] = p["m"]
    b.im.paste(Image.fromarray(tone), (round((x - 38 * k) * S), round((base - 950 * k) * S)), mask)


def coin(b, x, y, r, k):
    b.dot(x, y, r, k)
    b.dot(x, y, r * .62, "m" if k == "y" else "g"); b.dot(x, y, r * .38, k)


def status(b, x0, x1, y, r):
    """Two black coins going left and nine yellow ones going right, with an arrow at each end."""
    step = (x1 - x0) / 12.9
    at = [x0 + step * (1.1 + i) for i in range(2)] + [x0 + step * (3.8 + i) for i in range(9)]
    for i, x in enumerate(at):
        coin(b, x, y, r, "m" if i < 2 else "y")
    h = r * 1.15
    b.poly([(x0, y), (x0 + h * 1.1, y - h), (x0 + h * 1.1, y + h)])
    b.poly([(x1, y), (x1 - h * 1.1, y - h), (x1 - h * 1.1, y + h)], "y")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        engine(b, 6, 41, 52)
        b.box(4, 41, 56, 1)
        for i in range(14):
            b.box(5 + i * 4, 42.5, 2, 1)
        status(b, 4, 60, 51.5, 1.95)
    else:
        engine(b, 14.5, 23.5, 36)
        b.box(6, 23.5, 52, .8)
        for i in range(15):
            b.box(7 + i * 3.47, 24.7, 1.6, .7)
        status(b, 6, 58, 30.4, 1.75)
    return b.image()

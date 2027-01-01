"""Thumbnail for "A limiting principle for the NCLT's new powers under the IBC" (2018-08-01).

Shows: a judge's gavel that may swing only through a small angle. The rest of its arc is dotted. The wide
picture carries the dotted arc on to a half circle, so that it fills the frame.

Yellow: the small angle the gavel is allowed. The article: "the NCLT should view the requirement as a low
bar, a rare basis for intervention".

The real picture: "Gavel (54858720071)", photograph by Alachua County, 2016, public domain, Wikimedia
Commons. https://commons.wikimedia.org/wiki/File:Gavel_(54858720071).jpg

Illustrative: the angle and the number of dots mean nothing. The gavel is American and stands for a ruling.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/08/a-limiting-principle-for-nclts-new"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A judge's gavel. Photograph by Alachua County, 2016, public domain, via Wikimedia Commons, changed."
ALT = "A gavel resting in a small yellow angle, with the rest of its swing shown as a dotted arc."
WORK = tl.CACHE / "a-limiting-principle-for-nclts-new"

# the outline of the gavel, in pixels of the picture at 1920 wide, less (100, 250)
GAVEL = ((72, 375), (78, 362), (165, 335), (250, 320), (400, 305), (600, 288), (800, 268), (1000, 247), (1085, 237), (1088, 222),
         (1100, 215), (1112, 222), (1118, 232), (1200, 205), (1228, 203), (1232, 195), (1245, 192), (1262, 198), (1268, 205),
         (1275, 205), (1270, 190), (1268, 175), (1268, 155), (1285, 143), (1290, 135), (1284, 125), (1265, 112), (1263, 88),
         (1270, 72), (1300, 66), (1305, 57), (1340, 48), (1470, 45), (1480, 54), (1510, 56), (1523, 75), (1522, 105), (1506, 118),
         (1503, 130), (1520, 138), (1527, 150), (1526, 178), (1530, 200), (1530, 305), (1534, 312), (1532, 335), (1515, 350),
         (1525, 360), (1537, 380), (1534, 410), (1510, 428), (1420, 440), (1330, 435), (1290, 420), (1279, 400), (1280, 380),
         (1292, 362), (1298, 355), (1280, 340), (1277, 318), (1283, 308), (1278, 300), (1262, 308), (1240, 305), (1230, 303),
         (1200, 308), (1122, 303), (1118, 318), (1103, 322), (1090, 318), (1084, 306), (900, 327), (700, 353), (500, 382),
         (350, 412), (270, 424), (170, 428), (80, 420), (73, 400))


# the hand end, the arc's radius, where the dotted arc ends, its dots, the ground line
LAYOUT = {"square": (6, 55.5, 49, 90, 15, (5, 54, 1.6)), "wide": (32, 33, 30, 180, 22, (1, 62, 1.4))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, s = b.p, tl.U * tl.SS
    px, py, r, end, n, (gx, gw, gh) = LAYOUT[shape]
    up, f = 28.5, r / 49                              # the angle allowed; the size beside the square's
    P = lambda a, q: (px + q * math.cos(math.radians(a)), py - q * math.sin(math.radians(a)))
    b.poly([(px, py)] + [P(a / 4, r) for a in range(round(up * 4) + 1)], "y")
    last = n if end == 90 else n - 1                  # no dot on the ground line
    for i in range(1, last + 1):
        x, y = P(up + (end - up) * i / n, r)
        t = 1.2 if end == 90 else .9
        b.box(x - t / 2, y - t / 2, t, t)
    b.box(gx, py, gw, gh)
    im = tl.commons("File:Gavel (54858720071).jpg", WORK, 1920).crop((100, 250, 1720, 800))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon(GAVEL, fill=255)
    k = 45 * f * s / 1465
    turn = math.radians(20.5)
    c, q = math.cos(turn) / k, math.sin(turn) / k
    ox, oy = px * s + 30 * f, py * s - 70 * f          # the handle's end lands here
    mat = (c, -q, 72 - c * ox + q * oy, q, c, 400 - q * ox - c * oy)
    im = im.transform(b.im.size, Image.AFFINE, mat, Image.BICUBIC)
    m = m.transform(b.im.size, Image.AFFINE, mat, Image.BICUBIC).filter(ImageFilter.GaussianBlur(5 * f))
    g = tl.soft(tl.lum(im), 5 * f)
    art = tl.clean(tl.poster(g, (.24, .36, .56), (p["m"], tl.mix(p["m"], p["s"], .45), p["s"], p["q"])), 9 if f == 1 else 5)
    solid = np.asarray(m) > 127
    b.im.paste(Image.fromarray(art), (0, 0), Image.fromarray((solid * 255).astype(np.uint8)))
    return b.image()

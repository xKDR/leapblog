"""Methods for measurement of delays in the bankruptcy process (25 November 2016).

Shows   A real pair of engineer's callipers closed on a clock: a tool for measuring, and the thing to be
        measured.
Yellow  The part of the clock that the usual way of measuring leaves out: the years in which the firm was
        already in distress and no case had been filed.
Finding A bankruptcy's delay should be counted from the day the firm ran out of money, not from the day
        someone went to court. Kingfisher Airlines met all three tests of distress in March 2007; a
        creditor filed the case on 18 September 2012; the court ordered the winding up on 18 November 2016,
        "3520 days after Kingfisher meeting all the three criteria".
Numbers The whole face stands for the 3,520 days. Yellow is 57 in 100 of it: the days from the end of March
        2007 to the filing, about 2,000. The pale part is the four years in court, about 1,520 days.
The real picture: "Callipers (AM 2001.25.47-1)", made by Moore & Wright of Sheffield, Second World War,
Auckland Museum, CC BY 4.0, Wikimedia Commons. Cut out along their outline, opened
a little wider, turned and recoloured.
https://commons.wikimedia.org/wiki/File:Callipers_(AM_2001.25.47-1).jpg
Illustrative: the clock is drawn, and neither it nor the callipers are in the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/methods-for-measurement-of-delays-in"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Callipers by Moore & Wright of Sheffield, Second World War. Photograph by Auckland Museum, CC BY 4.0, via Wikimedia Commons, "
          "changed.")
ALT = "A pair of old steel callipers closed on a clock face, more than half of which is yellow."

WORK = tl.CACHE / "methods-for-measurement-of-delays-in"
S = tl.U * tl.SS
# the outline of the tool on the copy 1280 wide: the two legs, the spring, the screw and the two bosses
UPPER = [(56, 214), (62, 190), (78, 160), (100, 126), (130, 92), (166, 62), (206, 42), (250, 31), (300, 29), (344, 36), (386, 54), (426, 82),
         (466, 112), (510, 142), (560, 176), (610, 210), (656, 242), (700, 270), (744, 290), (790, 304), (850, 316), (920, 330), (1000, 346),
         (1080, 362), (1136, 382), (1136, 400), (1094, 416), (1040, 410), (960, 400), (880, 386), (820, 376), (770, 360), (724, 340),
         (680, 312), (630, 276), (580, 240), (530, 208), (480, 174), (440, 142), (400, 112), (360, 88), (320, 74), (280, 70), (236, 74),
         (196, 88), (160, 110), (130, 140), (106, 172), (90, 200), (78, 218), (66, 220)]
LOWER = [(24, 542), (36, 538), (50, 546), (58, 568), (72, 602), (92, 636), (120, 668), (156, 696), (196, 712), (240, 720), (290, 718), (336, 708),
         (380, 690), (430, 660), (480, 628), (530, 594), (580, 558), (630, 524), (676, 496), (724, 476), (776, 466), (850, 458), (930, 448),
         (1030, 438), (1096, 444), (1132, 462), (1132, 478), (1116, 486), (1076, 496), (1000, 502), (920, 510), (850, 518), (790, 528),
         (736, 542), (690, 564), (640, 596), (590, 628), (540, 658), (490, 688), (440, 716), (390, 738), (340, 752), (290, 760), (240, 760),
         (190, 750), (140, 730), (100, 702), (68, 666), (44, 624), (28, 580)]
SCREW = [[(790, 340), (820, 340), (816, 480), (786, 480)], [(776, 516), (816, 516), (818, 556), (810, 580), (840, 606), (840, 634), (800, 638),
         (794, 852), (756, 850), (766, 638), (730, 630), (732, 606), (768, 582), (770, 556)]]
RING, BOSSES = (1164, 432, 88, 62), ((806, 330, 26), (796, 492, 27), (1058, 428, 34))
OPEN = 4.5                                                              # each leg is opened by this many degrees
GAP = (56, 379)                                                         # then the middle of the gap between the points
WIDE = 487                                                              # and its width


def callipers(b, x, y, k, turn):
    """The callipers with the gap between their points at x, y; k cells for 100 of the photograph's pixels."""
    im = tl.commons("File:Callipers (AM 2001.25.47-1).jpg", WORK, 1280)
    z = 2
    pad = 130                                                            # room above for the leg that is opened
    size = (im.size[0] * z, (im.size[1] + 2 * pad) * z)
    light = Image.new("L", size, 0)
    light.paste(Image.fromarray((tl.lum(im) * 255).astype(np.uint8)).resize((size[0], im.size[1] * z), Image.LANCZOS), (0, pad * z))
    up = lambda pts: [(u * z, (v + pad) * z) for u, v in pts]
    ball = lambda u, v, q: up([(u - q, v - q), (u + q, v + q)])
    g, m = Image.new("L", size, 0), Image.new("L", size, 0)
    cx, cy, R, r = RING
    for parts, balls, angle in (((SCREW[0],), (), 0), ((UPPER,), BOSSES[:1], -OPEN), ((LOWER, SCREW[1]), BOSSES[1:2], OPEN), ((), BOSSES[2:], 0)):
        one = Image.new("L", size, 0)
        d = ImageDraw.Draw(one)
        if not parts:
            d.ellipse(up([(cx - R, cy - R - 8), (cx + R, cy + R + 8)]), fill=255)
            d.ellipse(up([(cx - r, cy - r - 12), (cx + r - 8, cy + r + 12)]), fill=0)
        for part in parts:
            d.polygon(up(part), fill=255)
        for q in balls:
            d.ellipse(ball(*q), fill=255)
        pivot = up(((BOSSES[2][0], BOSSES[2][1]),))[0]
        one = one.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 127 else 0)
        g.paste(light.rotate(angle, Image.BICUBIC, center=pivot), (0, 0), one.rotate(angle, center=pivot))
        m.paste(255, (0, 0), one.rotate(angle, center=pivot))
    n = 2 * max(size) + 400                                              # a field with the gap in its middle, so that it turns about it
    field = lambda i: (lambda f: (f.paste(i, (n // 2 - GAP[0] * z, n // 2 - (GAP[1] + pad) * z)), f)[1])(Image.new("L", (n, n), 0)).rotate(turn, Image.BICUBIC)
    half = round(n / 2 * k / 100 * S / z)
    g, m = (field(i).resize((2 * half, 2 * half), Image.LANCZOS) for i in (g, m))
    m = m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > 127 else 0)
    p = b.p
    tone = tl.poster(tl.soft(np.asarray(g, np.float32) / 255, 7), (.44, .6), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"]))
    b.im.paste(Image.fromarray(tl.clean(tone, 9)), (round(x * S) - half, round(y * S) - half), m)


def clock(b, x, y, r, share):
    """A clock face: the yellow part is `share` of it, from twelve o'clock on."""
    b.dot(x, y, r); b.dot(x, y, r * .87, "q")
    a = np.radians(np.linspace(-90, -90 + 360 * share, 120))
    b.poly([(x, y)] + [(x + r * .87 * np.cos(t), y + r * .87 * np.sin(t)) for t in a], "y")
    for i in range(12):
        t, s = np.radians(i * 30), r * (.12 if i % 3 == 0 else .07)
        b.box(x + r * .7 * np.cos(t) - s / 2, y + r * .7 * np.sin(t) - s / 2, s, s)
    for deg, long in ((-90, .56), (-90 + 360 * share, .44)):
        t = np.radians(deg)
        b.line([(x, y), (x + r * long * np.cos(t), y + r * long * np.sin(t))], r * .1)
    b.dot(x, y, r * .11)


def draw(shape):
    b = tl.Board(shape, PAPER)
    share = 1997 / 3520
    x, y, k, turn = (29.6, 48, 3.7, 90) if shape == "square" else (17.2, 15.6, 2.95, 0)
    callipers(b, x, y, k, turn)
    clock(b, x, y, k * WIDE / 200, share)
    return b.image()

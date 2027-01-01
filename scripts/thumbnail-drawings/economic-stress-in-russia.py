"""Economic stress in Russia (20 March 2022).

Shows   Saint Basil's Cathedral in Moscow, from an old engraving. Beside it share prices fall, step by step. The
        last one is only a dotted outline, because the exchange was closed and there were no prices.
Yellow  The falling share prices.
Finding "The Moscow stock exchange was closed down on 25 February. For a month, the economy has not known stock
        prices."
Picture "Saint Basil's Cathedral", engraved by L. A. Seryakov after a drawing by K. O. Brozh, 1869, printed in the
        magazine Niva in 1870, public domain, Wikimedia Commons, File:Saint Basil's Cathedral 1870.jpg. The cathedral
        was cut out by hand along the line below; the sky, the bell tower at its side and the street are left out.
Illustrative  The prices: they are the sign of a fall and are not taken from real data. The cathedral stands for
        the country and is not in the article.
"""
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/03/economic-stress-in-russia"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Saint Basil's Cathedral, Moscow. Engraving by L. A. Seryakov after a drawing by K. O. Brozh, 1869, public domain, "
          "via Wikimedia Commons, changed.")
ALT = ("An old engraving of Saint Basil's Cathedral in Moscow beside four yellow price bars, each lower than the last, "
       "and then an empty dotted outline.")

WORK = tl.CACHE / "economic-stress-in-russia"

# the cathedral without the sky, the bell tower at its side and the street in front, in pixels of the engraving
EDGE = [(182, 1184), (182, 1046), (195, 1035), (195, 1005), (190, 990), (200, 978), (200, 960), (207, 890), (213, 880),
        (208, 862), (212, 850), (213, 838), (222, 820), (235, 805), (241, 790), (241, 768), (234, 760), (235, 737),
        (228, 730), (230, 722), (222, 718), (210, 712), (201, 697), (200, 680), (204, 662), (215, 645), (232, 625),
        (250, 604), (262, 590), (272, 574), (281, 560), (287, 540), (289, 517), (285, 512), (285, 505), (291, 500),
        (291, 443), (295, 443), (301, 449), (300, 453), (296, 455), (295, 500), (300, 505), (300, 511), (296, 516),
        (297, 540), (301, 558), (310, 572), (325, 592), (340, 613), (355, 634), (368, 653), (377, 670), (379, 685),
        (376, 700), (366, 713), (352, 721), (346, 724), (346, 731), (340, 735), (340, 745), (338, 757), (333, 763),
        (333, 778), (337, 790), (341, 785), (350, 772), (356, 763), (356, 750), (353, 743), (357, 738), (358, 720),
        (361, 720), (361, 738), (366, 743), (364, 750), (366, 765), (372, 758), (385, 746), (400, 735), (410, 722),
        (412, 705), (414, 697), (412, 691), (415, 686), (416, 662), (410, 659), (410, 656), (416, 654), (416, 642),
        (419, 642), (419, 652), (424, 649), (425, 652), (420, 656), (419, 686), (423, 691), (422, 697), (421, 705),
        (424, 712), (436, 697), (452, 682), (470, 664), (476, 655), (478, 625), (480, 605), (483, 572), (492, 565),
        (492, 545), (484, 535), (500, 525), (497, 516), (508, 512), (510, 497), (516, 473), (523, 463), (530, 440),
        (540, 415), (548, 395), (553, 375), (558, 362), (557, 358), (561, 350), (560, 341), (553, 340), (553, 323),
        (561, 320), (561, 292), (556, 283), (558, 277), (550, 270), (546, 257), (550, 245), (560, 232), (570, 220),
        (575, 205), (576, 198), (573, 192), (576, 187), (577, 130), (580, 130), (580, 187), (583, 192), (580, 198),
        (583, 210), (590, 222), (602, 238), (608, 250), (608, 262), (603, 272), (597, 279), (598, 284), (593, 292),
        (593, 320), (601, 323), (601, 340), (592, 343), (592, 350), (598, 360), (602, 375), (607, 392), (613, 405),
        (616, 420), (622, 440), (628, 455), (632, 472), (640, 487), (645, 518), (658, 522), (665, 527), (672, 530),
        (657, 535), (656, 550), (660, 572), (664, 600), (669, 640), (672, 670), (682, 674), (684, 687), (692, 691),
        (682, 698), (677, 703), (676, 716), (684, 718), (681, 727), (681, 755), (690, 746), (702, 735), (713, 722),
        (722, 708), (724, 702), (718, 692), (719, 680), (718, 675), (722, 663), (729, 655), (733, 645), (733, 622),
        (726, 623), (726, 620), (733, 616), (733, 605), (736, 605), (736, 613), (743, 609), (744, 612), (737, 617),
        (737, 640), (750, 624), (765, 608), (773, 597), (778, 585), (781, 570), (780, 564), (777, 558), (781, 552),
        (784, 548), (784, 515), (778, 518), (784, 512), (785, 498), (787, 498), (787, 508), (793, 504), (788, 513),
        (787, 548), (791, 556), (790, 562), (787, 567), (790, 582), (796, 596), (806, 609), (820, 625), (835, 642),
        (845, 657), (850, 675), (850, 692), (845, 703), (839, 712), (838, 720), (833, 723), (833, 752), (831, 755),
        (831, 797), (842, 793), (848, 803), (851, 813), (862, 822), (870, 838), (872, 852), (882, 855), (876, 862),
        (872, 890), (868, 900), (866, 930), (861, 965), (856, 978), (835, 984), (823, 992), (820, 1012), (853, 1056),
        (845, 1062), (843, 1184)]


def dotted(b, x, y, w, h, k, t, gap):
    """A rectangle in small squares, evenly spaced, with a square at each corner."""
    nx, ny = round((w - t) / gap), round((h - t) / gap)
    for i in range(nx + 1):
        for yy in (y, y + h - t):
            b.box(x + i * (w - t) / nx, yy, t, t, k)
    for j in range(1, ny):
        for xx in (x, x + w - t):
            b.box(xx, y + j * (h - t) / ny, t, t, k)


def cathedral(b, width, x0, base):
    """The engraving cut out along EDGE, its greys run through the paper's tones, standing on `base`."""
    im = tl.commons("File:Saint Basil's Cathedral 1870.jpg", WORK, 1920)
    l, t, r, z = 182, 128, 884, 1184
    k = width * tl.U * tl.SS / (r - l)
    size = (round((r - l) * k), round((z - t) * k))
    g = tl.soft(tl.lum(im.crop((l, t, r, z)).resize(size, Image.LANCZOS)), 2.2 * width / 33)
    art = tl.ramp(g, ((.16, b.p["m"]), (.34, tl.mix(b.p["m"], b.p["s"], .55)), (.52, b.p["s"]), (.72, b.p["q"]), (.9, b.p["g"])))
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([((x - l) * k, (y - t) * k) for x, y in EDGE], fill=255)
    s = tl.U * tl.SS
    b.im.paste(Image.fromarray(art), (round(x0 * s), round(base * s) - size[1]), m)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        base, left, step = 57.5, 32.5, 5.7
        cathedral(b, 33, 5, base)
        b.box(4, base, 56, 1.2)
        bars = ((6, 20, 8, 17), (14, 27, 16, 24.5), (21.5, 37, 24, 34), (30.5, 47, 33.5, 44))      # high, low, and the box between
        last = (55.3, 43.9, 4.2, 10.2)
    else:                                   # the same fall, drawn out to the right of a smaller cathedral
        base, left, step = 33, 29.5, 6.5
        cathedral(b, 20.2, 5, base)
        b.box(3, base, 58, 1.1)
        bars = ((2.2, 11.8, 3.6, 9.8), (6.6, 15.8, 8, 14.1), (11.1, 21.8, 12.8, 19.7), (16.6, 27.8, 18.7, 25.7))
        last = (left + 4 * step, 22.7, 4.2, 7.0)
    for i, (hi, lo, t, z) in enumerate(bars):
        x = left + i * step
        b.box(x + 1.7, hi, .8, lo - hi, "y"); b.box(x, t, 4.2, z - t, "y")
    dotted(b, *last, "m", .8, 1.6)
    return b.image()

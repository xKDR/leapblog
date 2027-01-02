"""Competition issues in India's online economy (31 March 2017).

Shows   A real Ambassador taxi of Kolkata printed on a discount coupon, which a pair of scissors is cutting
        out along its dashed line.
Yellow  The taxi, sold under its cost to win the market.
Finding Online firms such as the taxi companies take large losses to pay for discounts. The discounts please
        riders now, but the firm that can pay for them longest may end with the market to itself and raise
        prices. The article: "In the short run, discounts are popular, but recoupment is inevitable and
        market power will adversely affect consumers in the future." It puts the cash burnt by two taxi
        companies in India in two years at about Rs. 130 billion.
The real picture: "Ambassador taxi (7169255255)", a taxi in a temple car park in Kolkata, photograph by shankar s. from
        Dubai, 1 May 2009, CC BY 2.0, Wikimedia Commons. Cut out and recoloured. The number plate, the
        number on the door and the maker's badge are painted over.
        https://commons.wikimedia.org/wiki/File:Ambassador_taxi_(7169255255).jpg
Illustrative: the coupon and the scissors are drawn. The article is about app taxis, and the car is an old
        street taxi, which everyone in India knows as a taxi.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/03/competition-issues-in-indias-online"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("An Ambassador taxi in Kolkata, photograph by shankar s. from Dubai, 2009, CC BY 2.0, via Wikimedia Commons, changed.")
ALT = "An old Ambassador taxi, yellow, on a coupon with a dashed edge that a pair of scissors is cutting along."

WORK = tl.CACHE / "competition-issues-in-indias-online"
S = tl.U * tl.SS
# The taxi's edge, traced on an enlarged copy: 390, 200 is its corner and 1.7 its scale on a copy 1280 wide
EDGE = [(797, 93), (838, 38), (1028, 38), (1070, 92), (1200, 101), (1290, 120), (1340, 150), (1375, 200), (1402, 270), (1416, 345),
        (1450, 352), (1472, 395), (1474, 530), (1490, 545), (1487, 562), (1470, 566), (1465, 608), (1438, 602), (1430, 700),
        (1415, 770), (1395, 808), (1330, 810), (1322, 782), (1205, 886), (1185, 880), (1170, 850), (1146, 860), (1138, 940), (1122, 1060),
        (1098, 1150), (1060, 1183), (1020, 1180), (985, 1130), (970, 1030), (940, 1020), (890, 1040), (790, 1035), (700, 1015),
        (620, 1045), (540, 1020), (440, 1000), (330, 968), (290, 974), (260, 984), (210, 960), (182, 912), (178, 885), (125, 850),
        (88, 830), (85, 800), (35, 780), (30, 730), (60, 708), (78, 703), (92, 690), (86, 622), (73, 590), (73, 540), (95, 507),
        (120, 497), (180, 460), (260, 430), (350, 405), (440, 387), (480, 352), (500, 320), (540, 245), (580, 185), (620, 147), (700, 112)]
PLATE = [(254, 868), (581, 950), (578, 1018), (252, 924)]
BADGE = (410, 545, 452, 592)
DOOR = [(1355, 440), (1410, 428), (1410, 470), (1355, 486)]


def taxi(b, x, y, w):
    im = tl.commons("File:Ambassador taxi (7169255255).jpg", WORK, 1280)
    k = im.size[0] / 1280
    box = [390 + 30 / 1.7, 200 + 38 / 1.7, 390 + 1490 / 1.7, 200 + 1183 / 1.7]
    im = im.crop([round(v * k) for v in box])
    size = (round(w * S), round(w * S * 1145 / 1460))
    im = im.resize(size, Image.LANCZOS)
    q = size[0] / 1460
    at = lambda pts: [((u - 30) * q, (v - 38) * q) for u, v in pts]
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    top, p = a.max(-1), b.p
    paint = (a[..., 0] - a[..., 2] > .30) & (top > .36)
    g = tl.lum(im.filter(ImageFilter.GaussianBlur(4)))
    out = tl.poster(g, [.27, .44, .66], [p["m"], p["s"], p["q"], p["g"]])
    out[paint] = p["y"]
    out[(a[..., 2] - a[..., 0] > .10) & (np.arange(size[0]) > (880 - 30) * q)] = p["m"]
    art = Image.fromarray(tl.clean(out, 9))
    d = ImageDraw.Draw(art)
    d.polygon(at(DOOR), fill=p["m"])
    d.rectangle([at([BADGE[:2]])[0], at([BADGE[2:]])[0]], fill=p["y"])
    d.polygon(at(PLATE), fill=p["y"], outline=p["m"], width=8)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(at(EDGE), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 127 else 0)
    b.im.paste(art, (round(x * S), round(y * S)), mask)


def scissors(b, x, y, k=1.0):
    """Open scissors lying on a level line, points to the right; x, y is the screw."""
    for s in (-1, 1):
        b.line([(x, y), (x - 5.2 * k, y + s * 2.7 * k)], 1.3 * k)
        b.poly([(x - .36 * k, y - s * .8 * k), (x + 9.6 * k, y - s * 4.5 * k), (x + .5 * k, y + s * 1.05 * k)])
        b.dot(x - 7.2 * k, y + s * 3.7 * k, 2.9 * k)
        b.dot(x - 7.2 * k, y + s * 3.7 * k, 1.6 * k, "g" if s < 0 else "q")
    b.dot(x, y, 1.15 * k)
    b.dot(x, y, .42 * k, "g")


def dashes(b, x, y, w, h, n, m, free, t=.8):
    """A dashed edge that meets itself at the corners: n dashes across, m down. `free` is
    the run of the top edge, left to right, where the scissors lie and no dash is drawn."""
    for length, count, put in ((w, n, lambda e, d: [(x + e, y, d, t), (x + e, y + h - t, d, t)]),
                               (h, m, lambda e, d: [(x, y + e, t, d), (x + w - t, y + e, t, d)])):
        d = length / (count * 2 - 1)
        for i in range(count):
            for r in put(i * 2 * d, d):
                if not (r[1] == y and count == n and free[0] < r[0] + r[2] and r[0] < free[1] and r[3] == t):
                    b.box(*r)


def draw(shape):
    b = tl.Board(shape, PAPER)
    x, y, w, h = (5, 12.4, 54, 44) if shape == "square" else (5, 7, 54, 25.4)
    b.box(x, y, w, h, "q")
    sx, k = (20, .95) if shape == "square" else (16, .7)
    dashes(b, x, y, w, h, 14, 11 if shape == "square" else 7, (sx - 10.6 * k, sx + 10 * k))
    scissors(b, sx, y + .4, k)
    if shape == "square":
        taxi(b, 11, 18.4, 42)
    else:
        taxi(b, 12.6, 9.6, 27)
        for i, v in enumerate((11.5, 11.5, 7)):
            b.box(43, 16 + i * 3, v, 1.1)
    return b.image()

"""IRDAI's commission notification hikes total compensation for insurance intermediaries (16 March 2017).

Shows   A salesman's old leather bag with an umbrella, the sign of insurance, on its side. Under it is what
        the seller of a policy is paid: one big coin for the first year, then a small one for each year after.
Yellow  The coin of the first year.
Finding The new rules pay the seller of a life policy most of the money at once, in the year of the sale,
        which rewards selling a new policy over keeping an old one alive. The article: "the peak rates of
        payouts to agents and intermediaries will go up to as high as 48% in the first year", and the new
        commission on each renewal of a pure risk policy is 10% (table 2).
To scale: the faces of the coins are as 48 to 10, in per cent of the year's premium, for a pure risk policy
        with a premium every year. Four renewals are drawn; a real policy has more.
The real picture: "Gladstone bag made of ox leather", photograph by puuikibeach, put on Flickr 13 November 2011, CC BY 2.0, Wikimedia
        Commons. Cut out and recoloured. The owner's initials are covered by the umbrella.
        https://commons.wikimedia.org/wiki/File:Gladstone_bag_made_of_ox_leather.jpg
Illustrative: the umbrella and the coins are drawn.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/03/irdas-commission-notification-hikes"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A Gladstone bag of ox leather. Photograph by puuikibeach, 2011, CC BY 2.0, via Wikimedia Commons, changed.")
ALT = "An old leather bag with an umbrella on its side, and below it a row of coins: one big yellow coin and four small black ones."

WORK = tl.CACHE / "irdas-commission-notification-hikes"
S = tl.U * tl.SS
FIRST, LATER = 48, 10                                                    # per cent of the premium, year one and each renewal
# The bag's edge and the gap under its handle, traced on an enlarged copy: 80, 0 is its corner and 1.6 its scale
EDGE = [(90, 250), (97, 234), (130, 213), (210, 226), (285, 229), (305, 245), (412, 245), (422, 235), (474, 231), (486, 214), (484, 190),
        (520, 150), (570, 105), (630, 70), (690, 53), (750, 50), (820, 60), (890, 82), (950, 115), (1000, 150), (1025, 175), (1027, 205),
        (1010, 220), (1003, 232), (1060, 239), (1072, 250), (1190, 246), (1202, 238), (1350, 235), (1385, 228), (1415, 245), (1420, 262),
        (1412, 355), (1368, 352), (1388, 400), (1413, 450), (1436, 500), (1434, 560), (1420, 640), (1400, 760), (1380, 880), (1360, 1000),
        (1335, 1060), (1290, 1090), (1100, 1082), (900, 1068), (600, 1045), (350, 1030), (200, 1012), (110, 995), (85, 960), (65, 800),
        (48, 650), (31, 530), (24, 480), (40, 430), (75, 385), (130, 346), (94, 336), (90, 280)]
GAP = [(500, 236), (522, 222), (545, 203), (590, 166), (640, 139), (700, 126), (760, 126), (830, 141), (900, 166), (950, 191), (983, 213),
       (986, 238), (880, 242), (866, 235), (756, 233), (752, 208), (734, 201), (715, 208), (712, 233), (610, 236), (594, 246), (560, 246), (545, 236)]


def bag(b, x, y, w):
    im = tl.commons("File:Gladstone bag made of ox leather.jpg", WORK, 1280)
    k = im.size[0] / 1024
    im = im.crop([round(v * k) for v in (80 + 20 / 1.6, 48 / 1.6, 80 + 1440 / 1.6, 1092 / 1.6)])
    size = (round(w * S), round(w * S * 1044 / 1420))
    im = im.resize(size, Image.LANCZOS)
    q, p = size[0] / 1420, b.p
    g = tl.soft(tl.lum(im), 6)
    out = tl.clean(tl.poster(g, [.46, .66], [p["m"], p["s"], p["q"]]), 11)
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    at = lambda pts: [((u - 20) * q, (v - 48) * q) for u, v in pts]
    d.polygon(at(EDGE), fill=255); d.polygon(at(GAP), fill=0)
    mask = mask.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 127 else 0)
    art, mask = (i.rotate(2, Image.BICUBIC) for i in (Image.fromarray(out), mask))            # its foot level on the ground
    b.im.paste(art, (round(x * S), round(y * S)), mask)
    return lambda u, v: (x + (u - 20) * q / S, y + (v - 48) * q / S)


def umbrella(b, cx, cy, r):
    """An open umbrella on a round badge."""
    b.dot(cx, cy, r, "m"); b.dot(cx, cy, r * .9, "g")
    R, top = r * .62, cy + .02 * r
    arc = lambda x, y, rr, a, z: [(x + rr * np.cos(t), y + rr * np.sin(t)) for t in np.radians(np.linspace(a, z, 40))]
    b.poly(arc(cx, top, R, 180, 360))
    for i in range(3):
        b.dot(cx + (i - 1) * R * 2 / 3, top + .02 * r, R / 3, "g")
    b.line([(cx, top - R * 1.16), (cx, top + R * .72)], .1 * r)
    b.line(arc(cx + .13 * r, top + R * .72, .13 * r, 180, 0), .1 * r)


def coin(b, x, floor, r, c, inner):
    b.dot(x, floor - r, r, c); b.dot(x, floor - r, r * .78, inner); b.dot(x, floor - r, r * .7, c)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        at = bag(b, 10.6, 4.6, 43)
        umbrella(b, *at(730, 745), 5.6)
        R, gap, x, floor = 8.5, 1.55, 5, 58
    else:
        at = bag(b, 4, 11.5, 22)
        umbrella(b, *at(730, 745), 3.3)
        R, gap, x, floor = 4.95, .95, 27.4, 27.6
    r = R * (LATER / FIRST) ** .5
    coin(b, x + R, floor, R, "y", "m")
    x += 2 * R + gap
    for _ in range(4):
        coin(b, x + r, floor, r, "m", "g")
        x += 2 * r + gap
    b.box(4, floor, 56, .9)
    return b.image()

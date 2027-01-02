"""Thumbnail for "Designing the payout phase of the National Pension System" (2016-12-08).

Shows: a tank of pension savings in ten equal parts, with a real brass tap low on its side. Coins drip
from the tap one at a time.

Yellow: four of the ten parts, and the coins. A member of the National Pension System must turn 40% of the
savings into an annuity, which pays a little each month for life; the other 60% can be taken at once.

The real picture: "Brass water tap", photograph by Anita Martinz, 2007, CC BY 2.0, Wikimedia Commons. Cut out
from its background and recoloured.
https://commons.wikimedia.org/wiki/File:Brass_water_tap.jpg

Real number: 40%, four parts of ten. Illustrative: the falling coins.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/12/designing-payout-phase-of-new-pension"
PAPER = "blush"
KIND = "real picture"
CREDIT = "A brass water tap. Photograph by Anita Martinz, 2007, CC BY 2.0, via Wikimedia Commons, changed."
ALT = ("A tank in ten equal parts, the lowest four of them yellow, with a brass tap on its side. Yellow coins drip from "
       "the tap one at a time.")

WORK = tl.CACHE / "designing-payout-phase-of-new-pension"
S = tl.U * tl.SS
X0, Y0, X1, Y1 = 276, 84, 966, 700
TAP = [(280, 436), (298, 436), (304, 452), (318, 460), (495, 458), (512, 450), (519, 436), (519, 394), (513, 384), (513, 350), (520, 338), (551, 334),
       (552, 320), (560, 318), (560, 254), (574, 250), (566, 234), (566, 216), (582, 212), (582, 166), (570, 160), (480, 170), (472, 160), (471, 108), (480, 106),
       (570, 110), (584, 100), (610, 94), (640, 100), (655, 108), (738, 97), (747, 104), (748, 156), (740, 161), (654, 156), (638, 166), (638, 212), (655, 216), (655, 236),
       (646, 248), (661, 252), (661, 318), (669, 322), (670, 335), (702, 340), (709, 350), (709, 384), (701, 394), (703, 430), (712, 446), (735, 456), (800, 460),
       (850, 470), (890, 492), (920, 526), (940, 570), (950, 620), (954, 672), (940, 684), (900, 689), (860, 682), (842, 670), (840, 640), (832, 608), (815, 592),
       (790, 585), (750, 588), (700, 604), (650, 618), (606, 622), (560, 612), (520, 596), (490, 589), (330, 590), (308, 598), (298, 615), (280, 616)]

# tank: left, top, width, height of one part; tap: cells for each pixel of the photograph, height of its pipe;
# cuts: where its tones change; floor: where the stand ends; coins: radius, first, pitch, how many
CUTS = (.30, .42, .56)
LAYOUT = {"square": dict(cuts=CUTS, tank=(5.5, 5, 18.5, 3.9), tap=(.0485, 35.4), floor=58.4, coins=(2, 47.2, 5.5, 2)),
          "wide": dict(cuts=CUTS, tank=(11, 3, 17, 2.3), tap=(.0330, 18.4), floor=33, coins=(1.2, 26.5, 3.7, 2))}


def draw(shape):
    b, L = tl.Board(shape, PAPER), LAYOUT[shape]
    p = b.p
    x, y, w, part = L["tank"]
    z, pipe = L["tap"]
    f = WORK / "sources" / "commons-brass-water-tap.jpg"                 # once fetched, no need to ask again
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Brass water tap.jpg", WORK, 1280)
    k = z * S
    size = (round((X1 - X0) * k), round((Y1 - Y0) * k))
    g = tl.soft(tl.lum(im.crop((X0, Y0, X1, Y1)).resize(size, Image.LANCZOS)), 7)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon([((u - X0) * k, (v - Y0) * k) for u, v in TAP], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(8)).point(lambda v: 255 * (v > 127))
    tones = tl.clean(tl.poster(g, L["cuts"], (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 9)

    t, h = .8, 10 * part
    b.box(x - t, y - t, w + 2 * t, h + 2 * t)                             # the tank, on its stand
    for i in range(10):
        b.box(x, y + i * part + (.25 if i else 0), w, part - (.5 if 0 < i < 9 else .25), "y" if i >= 6 else "q")
    for lx in (x, x + w - 1.6):
        b.box(lx, y + h, 1.6, L["floor"] - y - h)
    X, Y = x + w + t - .2, pipe - (525 - Y0) * z
    n = round(.35 * S)                                                   # a thin edge, so that the brass stands off the paper
    room = Image.new("L", (size[0] + 2 * n, size[1] + 2 * n), 0)
    room.paste(mask, (n, n))
    room = room.filter(ImageFilter.GaussianBlur(n * .6)).point(lambda v: 255 * (v > 24))
    b.im.paste(p["m"], (round(X * S) - n, round(Y * S) - n), room)
    b.im.paste(Image.fromarray(tones), (round(X * S), round(Y * S)), mask)
    r, first, pitch, n = L["coins"]
    cx = X + (898 - X0) * z
    for i in range(n):
        b.dot(cx, first + i * pitch, r + .45)
        b.dot(cx, first + i * pitch, r, "y")
    b.box(x - 2, L["floor"], cx + 5 - x + 2, .8)
    return b.image()

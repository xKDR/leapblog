"""Is Aadhaar grounded in adequate law and regulations? (22 March 2017).

Shows   A heavy identity card with an old engraved eye on it. Aadhaar records the iris of each person's
        eyes. The card stands on a foundation of stone blocks, and six of the blocks are not there.
Yellow  The six gaps in the foundation: the rules that were never written.
Finding More than a billion people have been enrolled, but the law under the scheme is incomplete. The rules
        leave important matters to be settled later by the authority itself: "the phrase specified by the
        Authority has been used 51 times". And: "A program such as Aadhaar, should be built on sound legal
        foundations." (The word Aadhaar means foundation.)
The real picture: "Eight eyes. Engraving after C. Le Brun", a sheet of engraved eyes after Charles Le Brun
        (1619 to 1690), from the Wellcome Collection, CC BY 4.0, Wikimedia Commons. The eye at the top right is
        used and only its ink is kept. The page gives no date for the print.
        https://commons.wikimedia.org/wiki/File:Eight_eyes._Engraving_after_C._Le_Brun._Wellcome_V0009409.jpg
Illustrative: six gaps of fifteen blocks are a picture of missing rules, not a count of them. The card is
        invented and copies no real card.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/03/is-aadhaar-grounded-in-adequate-law-and"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("An eye from Eight eyes, an engraving after Charles Le Brun. Photograph by Wellcome Collection, CC BY 4.0, "
          "via Wikimedia Commons, changed.")
ALT = "An identity card with an old engraved eye on it stands on a wall of stone blocks. Six of the blocks are missing, marked in yellow."

WORK = tl.CACHE / "is-aadhaar-grounded-in-adequate-law-and"
S = tl.U * tl.SS
EYE = (862, 112, 1176, 388)                                              # left, top, right, bottom on a copy 1280 wide
MISSING = {(0, 1), (0, 3), (1, 0), (1, 3), (2, 1), (2, 2)}               # course from the top, block from the left


def eye(b, x, y, w):
    """The eye at the top right of the sheet, w cells wide, with its corner at x, y; only its ink is laid down."""
    im = tl.commons("File:Eight eyes. Engraving after C. Le Brun. Wellcome V0009409.jpg", WORK, 1280)
    k = im.size[0] / 1280
    im = im.crop([round(v * k) for v in EYE])
    size = (round(w * S), round(w * S * im.size[1] / im.size[0]))
    im = im.resize(size, Image.LANCZOS)
    g = tl.soft(tl.lum(im), .15 * w)
    ink = Image.fromarray(((g < .47) * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(5))
    b.im.paste(b.p["m"], (round(x * S), round(y * S)), ink)


def card(b, x, y, w, h):
    t = h * .042
    b.box(x, y, w, h)
    b.box(x + t, y + t, w - 2 * t, h - 2 * t, "g")
    b.box(x + t, y + t, w - 2 * t, h * .13, "s")
    eye(b, x + w * .06, y + h * .235, w * .48)
    left = x + w * .60
    for i, v in enumerate((1, 1, .6)):
        b.box(left, y + h * (.36 + .175 * i), (x + w * .92 - left) * v, h * .07)


def wall(b, x, y, w, h):
    """Three courses of stone; every second course is set half a block along."""
    gap = .55
    tall = (h - 2 * gap) / 3
    for c in range(3):
        cuts = [0, .2, .4, .6, .8, 1] if c != 1 else [0, .13, .34, .55, .76, 1]
        top = y + c * (tall + gap)
        for i, (u, v) in enumerate(zip(cuts, cuts[1:])):
            left, wide = x + u * w + gap / 2, (v - u) * w - gap
            if (c, i) not in MISSING:
                b.box(left, top, wide, tall)
                continue
            b.box(left, top, wide, tall, "y")
            s = .09 * tall + .1
            n, m = round(wide / (2 * s)), round(tall / (2 * s))
            for j in range(n + 1):
                for v2 in (0, tall - s):
                    b.box(left + (wide - s) * j / n, top + v2, s, s)
            for j in range(1, m):
                for u2 in (0, wide - s):
                    b.box(left + u2, top + (tall - s) * j / m, s, s)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        card(b, 11.5, 6, 41, 26.6)
        wall(b, 5, 33.2, 54, 24.4)
    else:
        card(b, 20.5, 2.8, 23, 14.9)
        wall(b, 9, 18.3, 46, 14.9)
    return b.image()

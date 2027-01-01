"""Thumbnail for "Does synchronization of elections matter? Evidence from India" (2020-02-27).

Shows: a glass ballot box, with two ballots going in together. Both carry the same mark. In the wide
picture the two ballots are large beside the box, and a dotted path leads them to the slot.

Yellow: the two ballots, two votes cast at once for the same party. The article: "synchronized elections
increase the probability that the same political party wins a seat both at Lok Sabha and Vidhan Sabha by
0.089, which is about 21% of the base probability of 0.42."

The real picture: a glass ballot box of about 1884, photograph by the National Museum of American
History, Smithsonian Institution, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Glass_ballot_box_-_Smithsonian.jpg

Illustrative: the box is American and India votes on machines today. The slot is drawn longer than the
real one, so that it holds two ballots. The ballots and their marks are invented. The date of the box
was taken from the option's notes.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/02/does-synchronization-of-elections"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Glass ballot box, about 1884. Photograph by the National Museum of American History, Smithsonian Institution, public domain, via Wikimedia Commons, changed."
ALT = "A glass ballot box and two yellow ballots that carry the same mark and go in together."

WORK = tl.CACHE / "does-synchronization-of-elections"
BOX = "File:Glass ballot box - Smithsonian.jpg"

# the box alone, in the pixels of the original, without the ground and its shadow
OUTLINE = [(23, 106), (301, 50), (467, 178), (464, 214), (430, 226), (417, 405), (443, 430), (441, 468), (159, 564), (50, 372), (50, 347), (72, 343), (58, 186), (29, 139)]

PANES = ([(197, 284), (300, 261), (368, 243), (364, 330), (360, 405), (350, 432), (322, 457), (275, 470), (225, 471), (197, 465)],
         [(112, 262), (153, 293), (158, 450), (130, 425), (116, 390), (110, 330)])


def box(p, k):
    """The ballot box in flat tones, at k drawing pixels to a pixel of the photograph, and its outline."""
    im = tl.commons(BOX, WORK, None)                          # the original is 500 x 600
    big = im.resize((round(500 * k), round(600 * k)), Image.LANCZOS)
    g = tl.lum(big)
    glass = Image.new("L", big.size, 0)                  # the jar is lightened, so that it reads as glass
    for pane in PANES:
        ImageDraw.Draw(glass).polygon([(x * k, y * k) for x, y in pane], fill=255)
    g = np.where(np.asarray(glass) > 127, .42 + .62 * g, g)
    g = tl.soft(g, 6 * k / 4.35)
    size = 15 if k > 4 else 11
    out = tl.clean(tl.poster(g, (.2, .33, .5, .68), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"])), size)
    mask = Image.new("L", big.size, 0)
    ImageDraw.Draw(mask).polygon([(x * k, y * k) for x, y in OUTLINE], fill=255)
    return Image.fromarray(out), mask


def quad(b, at, x, y, w, h, k):                           # upright, its foot along the slant of the lid
    b.poly([at(x, y - h), at(x + w, y - h - w * .2), at(x + w, y - w * .2), at(x, y)], k)


def ballot(b, at, x, foot):
    quad(b, at, x, foot, 62, 158, "y")
    quad(b, at, x + 16, foot - 84, 30, 30, "m")           # the same choice on both
    quad(b, at, x + 12, foot - 52, 38, 8, "m")
    quad(b, at, x + 12, foot - 32, 38, 8, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    S = tl.U * tl.SS
    square = shape == "square"
    k = 4.35 if square else 3.2                           # drawing pixels to one of the photograph's
    art, mask = box(b.p, k)
    if square:
        x0, y0 = round(1600 - 245 * k), 3200 - 320 - round(563 * k)
    else:
        x0, y0 = round(2280 - 245 * k), 1720 - round(564 * k)
    at = lambda x, y: ((x0 + x * k) / S, (y0 + y * k) / S)
    b.im.paste(art, (x0, y0), mask)
    b.d = ImageDraw.Draw(b.im)
    quad(b, at, 158, 166, 152, 11, "m")                   # the slot, made long enough for two
    if square:                                            # the two ballots go in together
        for x in (167, 239):
            ballot(b, at, x, 160 - (x - 167) * .2)
    else:                                                 # the two ballots, large, on their way to the slot
        j = 6.6
        big = lambda x, y: ((260 + x * j) / S, (1420 + y * j) / S)
        for x in (0, 72):
            ballot(b, big, x, -x * .2)
        end = at(232, 118)
        b.curve((14, 4.6), (30, -1), end, "y", 1.2, 2.5)
    return b.image()

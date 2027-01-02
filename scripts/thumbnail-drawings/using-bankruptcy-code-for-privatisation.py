"""Using the bankruptcy code for privatisation of state owned firms that have a negative value (1 July 2017).

Shows   An old factory standing on a line, the zero of a scale. Its price tag hangs below the line, level
        with the third step down, and has a minus sign on it.
Yellow  The price: less than nothing.
Finding Some state firms owe so much that nobody would take them for free, and the bankruptcy code now gives
        a way to sell them. In the article's example the firm is worth Rs.50 and owes Rs.200: "In our
        example, the auction will reveal a price of -150."
Each step down the scale is 50 rupees, so the tag hangs at minus 150, as in the article.
The real picture: "Revere Sugar Refinery, Boston, Mass.", engraved by John A. Lowell & Co., Boston, in a book
by Lossing, 1876, public domain, Wikimedia Commons. The buildings are cut out and recoloured.
https://commons.wikimedia.org/wiki/File:LOSSING(1876)_p179_REVERE_SUGAR_REFINERY,_BOSTON,_MA.jpg
Illustrative: the refinery was a private firm in America and stands for any factory.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/07/using-bankruptcy-code-for-privatisation"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("The Revere Sugar Refinery, Boston. Engraving by John A. Lowell & Co., 1876, public domain, via Wikimedia Commons, changed.")
ALT = "An old engraved factory stands on a line. Below the line hangs its yellow price tag, with a minus sign on it."

WORK = tl.CACHE / "using-bankruptcy-code-for-privatisation"
S = tl.U * tl.SS
# the edge of the buildings on a copy 1000 wide
WORKS = [(437, 462), (437, 345), (446, 319), (476, 317), (478, 309), (481, 317), (500, 318), (514, 318), (516, 309), (519, 318), (532, 317),
         (537, 325), (579, 325), (579, 207), (590, 202), (601, 207), (604, 312), (632, 303), (638, 305), (638, 235), (649, 230), (660, 235),
         (662, 300), (700, 297), (700, 242), (712, 242), (712, 260), (722, 251), (735, 262), (739, 280), (739, 347), (763, 370), (763, 462)]

# zero: y of the line; works: centre x and height in cells; step: one step of the scale; scale: x of its squares
# tag: centre x, width, height
LAYOUT = {"square": dict(zero=29.6, ends=(4, 56), works=(32, 24.4), step=7.4, scale=8.4, tag=(32, 22, 13)),
          "wide": dict(zero=16.6, ends=(8, 48), works=(32, 13.6), step=4.05, scale=13.4, tag=(32, 12.6, 6.8))}


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p, zero = b.p, at["zero"]
    cx, high = at["works"]
    im = tl.commons("File:LOSSING(1876) p179 REVERE SUGAR REFINERY, BOSTON, MA.jpg", WORK, 1280)
    f, k = im.size[0] / 1000, high * S / (462 - 202)
    x0, x1, y0, y1 = 437, 763, 202, 462
    im = im.crop([round(v * f) for v in (x0, y0, x1, y1)])
    size = (round((x1 - x0) * k), round((y1 - y0) * k))
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 5)
    g = np.clip(.5 + (g - .52) * 1.25 + (g - tl.soft(g, 45)) * .9, 0, 1)
    tone = tl.clean(tl.poster(g, (.42, .6, .8), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 9)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon([((x - x0) * k, (y - y0) * k) for x, y in WORKS], fill=255)
    b.im.paste(Image.fromarray(tone), (round(cx * S - size[0] / 2), round(zero * S) - size[1]), mask)
    a, z = at["ends"]
    b.box(a, zero, z, 1)
    # the scale below zero
    step, left = at["step"], at["scale"]
    for i in range(1, 4):
        y = zero + .5 + step * i
        for j in range(1, 5):
            b.box(left - .3, y - step + step * j / 5 - .3, .6, .6)
        b.box(left - .3, y - .5, 3.4, 1)
    # the tag, its middle on the third step
    tx, w, h = at["tag"]
    y = zero + .5 + step * 3
    cut = h * .3
    edge = [(tx - w / 2 + cut, y - h / 2), (tx + w / 2 - cut, y - h / 2), (tx + w / 2, y - h / 2 + cut), (tx + w / 2, y + h / 2),
            (tx - w / 2, y + h / 2), (tx - w / 2, y - h / 2 + cut)]
    b.line(edge + edge[:1], 1.4)
    b.poly(edge, "y")
    b.dot(tx, y - h / 2 + h * .2, h * .1)
    b.line([(tx, zero + .5), (tx, y - h / 2 + h * .17)], .6)
    b.box(tx - w * .22, y + h * .08, w * .44, h * .17)
    return b.image()

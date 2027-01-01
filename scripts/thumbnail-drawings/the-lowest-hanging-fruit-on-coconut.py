"""Thumbnail for "The lowest hanging fruit on the coconut tree: India's climate transition through the
price system in the power sector" (2021-11-19).

Shows: a coconut palm from a book on the plants of Malabar, printed in 1678. Its lowest fruit carries
an electric bolt. A dotted line measures how high it still hangs.

Yellow: the lowest fruit, the power sector, where the article says that India should begin: with "an
electricity sector that is grounded in the price system, there is a clear pathway to the climate
transition: the single instrument of the carbon tax."

The real picture: plate "Tenga" from Hendrik van Rheede, Hortus Indicus Malabaricus, 1678, after a
drawing by Antoni Jacobi Goedkint, public domain, Wikimedia Commons. The middle palm is cut out from
the plants around it.
https://commons.wikimedia.org/wiki/File:Tenga_1-1_Rheede_1678.png

Illustrative: the yellow fruit is drawn much larger than life and covers the bunch of fruit in the
engraving. The height at which it hangs means nothing. In the wide picture a length of bare trunk is
taken out, so the palm is shorter than in the engraving. The carbon tax is not in the picture.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/11/the-lowest-hanging-fruit-on-coconut"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Coconut palm. Engraving after Antoni Jacobi Goedkint, from Hendrik van Rheede, Hortus Indicus Malabaricus, 1678, "
          "public domain, via Wikimedia Commons, changed.")
ALT = "An engraved coconut palm whose lowest fruit is large and yellow and carries an electric bolt, with a dotted line from it to the ground."

WORK = tl.CACHE / "the-lowest-hanging-fruit-on-coconut"

# the middle palm of the plate, cut out from the plants around it, in the copy 1280 pixels wide
PALM = [(80, 262), (88, 225), (150, 165), (260, 160), (330, 145), (205, 78), (225, 48), (330, 45), (470, 120), (500, 120), (505, 20), (592, 20),
        (600, 60), (680, 20), (738, 22), (745, 70), (782, 88), (775, 115), (640, 245), (650, 330), (640, 480), (600, 495), (556, 470), (554, 560), (553, 700), (556, 790), (568, 862),
        (470, 862), (488, 800), (494, 640), (497, 465), (470, 450), (465, 395), (420, 392), (300, 372), (300, 335), (335, 300), (258, 262), (225, 300), (210, 290), (228, 252), (150, 235)]
TRUNK = ((500, 455), (553, 455), (553, 700), (557, 790), (568, 862), (484, 862), (492, 800), (498, 640))

# size of the palm; where the middle of its trunk stands and the ground, in drawing pixels; the rows of trunk
# taken out; the ground's line (x, y, w); size of the fruit; the gap between the dots
LAYOUT = {"square": (3.3, 1790, 2900, None, (6, 58, 52, 1.2), 1, 2.2),
          "wide": (2.12, 1740, 1640, (575, 695), (6, 32.8, 52, 1), .7, 1.7)}


def bolt(b, x, y, k, c="m"):
    """A lightning bolt centred on (x, y), 2k high: electricity."""
    b.poly([(x + a * k, y + d * k) for a, d in ((.18, -1), (-.6, .14), (-.08, .14), (-.2, 1), (.6, -.2), (.08, -.2))], c)


def draw(shape):
    b = tl.Board(shape, PAPER)
    k, mid, foot, out, (gx, gy, gw, gh), f, gap = LAYOUT[shape]
    im = tl.commons("File:Tenga 1-1 Rheede 1678.png", WORK, 1280).convert("L")
    a = np.asarray(im, np.float32).copy()
    a[120:262, 638:] *= .9                          # the right leaf of the plate is paler
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    ImageDraw.Draw(im).polygon([(526, 850), (530, 834), (560, 810), (572, 810), (572, 826), (545, 850)], fill=225)     # a stray leaf of another plant
    keep = Image.new("L", im.size, 0)
    ImageDraw.Draw(keep).polygon(PALM, fill=255)
    im = Image.composite(im, Image.new("L", im.size, 255), keep).crop((80, 15, 790, 862))
    trunk = Image.new("L", im.size, 0)
    if out:                                         # a shorter trunk: these rows are left out of both
        ImageDraw.Draw(trunk).polygon([(x - 80, y - 15) for x, y in TRUNK], fill=255)
        rows = np.r_[0:out[0] - 15, out[1] - 15:im.height]
        im, trunk = (Image.fromarray(np.asarray(v)[rows]) for v in (im, trunk))
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3 if not out else 2.2))
    if out:
        trunk = trunk.resize(im.size, Image.LANCZOS)
    else:
        trunk = Image.new("L", im.size, 0)
        ImageDraw.Draw(trunk).polygon([((x - 80) * k, (y - 15) * k) for x, y in TRUNK], fill=255)
    g = np.asarray(im, np.float32) / 255
    ink = np.clip((.60 - g) / .2, 0, 1)[..., None]
    shade = np.clip((.80 - g) / .08, 0, 1)[..., None]
    trunk = np.asarray(trunk, np.float32)[..., None] / 255
    x0, y0 = mid - round((525 - 80) * k), foot - im.height
    arr = np.asarray(b.im).copy()
    part = arr[y0:y0 + im.height, x0:x0 + im.width]
    for mask, c in ((trunk, "q"), (shade, "s"), (ink, "m")):
        part[:] = (part * (1 - mask) + np.array(b.p[c]) * mask).astype(np.uint8)
    b.ground(arr)
    b.box(gx, gy, gw, gh)
    # the lowest fruit
    cx, cy = (x0 + (592 - 80) * k) / 50 + 1.2 * f, (y0 + (462 - 15) * k) / 50
    R = 2 * tl.U
    oval = lambda rx, ry, c: b.d.ellipse([(cx - rx) * R, (cy - ry) * R, (cx + rx) * R, (cy + ry) * R], fill=b.col(c))
    oval(5.7 * f, 6.4 * f, "g"); oval(5 * f, 5.7 * f, "y")
    b.line([(cx - .6 * f, cy - 5.2 * f), (cx - 1.1 * f, cy - 7 * f), (cx - 2.2 * f, cy - 8.4 * f)], .9 * f)
    bolt(b, cx, cy, 3.6 * f)
    t = 1 if f == 1 else .85
    b.path([(cx - t / 2, cy + (7.9 * f if f == 1 else 7.4 * f)), (cx - t / 2, gy - 1.6)], "m", t, gap)
    return b.image()

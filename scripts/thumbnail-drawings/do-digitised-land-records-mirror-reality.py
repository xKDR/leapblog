"""Thumbnail for "Do digitised land records mirror reality?" (2018-06-13).

Shows   A real surveying instrument takes a sight on a plot of land. The dotted black line is where the record says
        the plot ends.
Yellow  The line of sight, and the part of the plot that the record leaves out.
Finding "about half of all the sample parcels showed a deviation of more than 20% of the area mentioned in the
        revenue records"
Picture The Great Theodolite by Jesse Ramsden. Engraving by Hawksworth, published by W. and S. Jones, London, 1797.
        Public domain, Wikimedia Commons. The plate itself is dated 1 April 1797; Commons gives 1803 for the book it
        was scanned from.
Changed The instrument is cut out of the plate (frame, title and key letters left out) and printed in the paper's ink.
Illustrative  The instrument is English and of the 1790s; the article's survey used GPS and laser (ETS) devices. The
        yellow part, a little over a quarter of the plot, is an illustration, and the article does not say whether the
        records were too large or too small.
"""
import pathlib
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/06/do-digitised-land-records-mirror-reality"
PAPER = "beige"
KIND = "real picture"
CREDIT = "The Great Theodolite by Jesse Ramsden. Engraving by Hawksworth, published by W. and S. Jones, London, 1797, public domain, via Wikimedia Commons, changed."
ALT = "An old surveying instrument sighting along a dotted yellow line to a plot of land, part of which lies beyond the recorded boundary."
WORK = tl.CACHE / "do-digitised-land-records-mirror-reality"


def sprout(b, x, y, k=1):
    """A young plant about 3.6 cells wide with its middle at (x, y)."""
    for dx, dy, w, h in ((-.5, -.6, 1, 2.6), (-1.8, -1.6, 1.3, 1.3), (.5, -1.6, 1.3, 1.3)):
        b.box(x + dx * k, y + dy * k, w * k, h * k, "m")


def theodolite(width):
    """The instrument alone, `width` drawing pixels wide, as darkness from 0 to 1: the plate's frame, title and key letters are left out."""
    im = tl.commons("File:Ramsden Great Theodolite.jpg", WORK, 1280).convert("L")
    keep = Image.new("L", im.size, 0)
    ImageDraw.Draw(keep).polygon([(480, 95), (610, 95), (610, 190), (905, 205), (920, 190), (965, 190), (965, 365), (890, 380), (700, 690), (960, 705),
                                  (985, 735), (1015, 735), (1070, 810), (1070, 940), (1045, 950), (1060, 1045), (1085, 1045), (1085, 1095), (1125, 1165),
                                  (1125, 1200), (1085, 1240), (1165, 1560), (1120, 1572), (950, 1480), (670, 1955), (598, 1955), (330, 1480), (165, 1578),
                                  (105, 1575), (175, 1215), (143, 1190), (143, 1165), (185, 1090), (160, 1090), (160, 1055), (205, 1055), (225, 950),
                                  (205, 930), (205, 800), (235, 755), (305, 720), (305, 640), (355, 640), (355, 700), (560, 685), (395, 360), (400, 285),
                                  (305, 285), (305, 190), (480, 190)], fill=255)
    for box in ((510, 98, 541, 127), (672, 299, 703, 327), (718, 365, 750, 393), (660, 486, 694, 518), (462, 512, 490, 541),
                (786, 510, 816, 540), (474, 317, 496, 337), (646, 1411, 671, 1441), (606, 1492, 630, 1517)):    # key letters
        ImageDraw.Draw(keep).rectangle(box, fill=0)
    im = Image.composite(im, Image.new("L", im.size, 255), keep).crop((105, 95, 1165, 1955))
    im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
    return np.clip((.78 - np.asarray(im, np.float32) / 255) / .5, 0, 1)[..., None]


# the plot (left, recorded edge, right, top, foot); the instrument's left, top and width; all in cells
LAYOUT = {"square": ((5.5, 12, 28.5, 27, 56.5), (32.5, 6.8, 29)),
          "wide": ((5.5, 13.4, 33.5, 14, 33.5), (39.5, 1, 19.4))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    S = tl.U * tl.SS
    (x0, rec, x1, top, low), (tx, ty, tw) = LAYOUT[shape]
    b.box(rec, top, x1 - rec, low - top, "s")
    b.box(x0, top, rec - x0, low - top, "y")
    for fy in (8, 16, 24):
        for fx in (3.1, 11.6, 18.7):
            sprout(b, x0 + fx * (x1 - x0) / 23, top + fy * (low - top) / 29.5, 1.1)
    b.path([(rec - .5, top + 2.4), (rec - .5, low - 2)], "m", 1, 2.18 if shape == "square" else 2.1)
    for x, y in ((x0, top), (x1, top), (x0, low), (x1, low)):
        b.box(x - 1.3, y - 1.3, 2.6, 2.6, "m")
    ink = theodolite(round(tw * S))
    px, py = round(tx * S), round(ty * S)
    a = np.asarray(b.im).copy()
    part = a[py:py + ink.shape[0], px:px + ink.shape[1]]
    part[:] = (part * (1 - ink[:part.shape[0], :part.shape[1]]) + np.array(b.p["m"]) * ink[:part.shape[0], :part.shape[1]]).astype(np.uint8)
    b.ground(a)
    k = tw / 1060
    sx, sy = tx + (305 - 105) * k - 1.5, ty + (232 - 95) * k
    far = np.hypot(sx - x0, top - 2.5 - sy)
    n = round(far / 2.3)
    for i in range(n + 1):
        f = i / n
        b.box(sx + (x0 - sx) * f - .6, sy + (top - 2.9 - sy) * f - .6, 1.2, 1.2, "y")
    return b.image()

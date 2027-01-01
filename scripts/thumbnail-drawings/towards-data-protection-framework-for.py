"""Towards a data protection framework for India (22 February 2018).

Shows   An old drawing of a house frame going up, with a padlock beside it. The roof is on and the walls are still open.
Yellow  The eight rafters: the broad principles that cover everything below them.
Finding The main law should set broad principles for everyone who holds personal data, and detailed rules should be built under
        it. "The primary law must be drafted in a principles-based manner while the nuances of specific data protection
        requirements applicable in each context can be built more gradually."
Picture The frame of a house, drawing from the textbook archive of Pearson Scott Foresman, undated. Public domain, Wikimedia
        Commons: File:Frame (PSF).png
Changed in the picture  The rafters are coloured and the padlock is ours. In the square the padlock covers the lower right
        corner of the frame; in the wide picture the whole frame shows. The lower right edge of the frame is broken off in the
        old drawing itself.
Illustrative  The number of rafters, which is the old drawing's own. The house is a sign for a framework and is not in the article.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
import numpy as np
from PIL import Image, ImageDraw

FOLDER = "2018/02/towards-data-protection-framework-for"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("The frame of a house. Drawing from the textbook archive of Pearson Scott Foresman, undated, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "The bare wooden frame of a house with its rafters in yellow, and a large black padlock beside it."
WORK = thumblib.CACHE / "towards-data-protection-framework-for"
S = thumblib.U * thumblib.SS

# the eight rafters, on a copy 1757 pixels wide: foot (left, tip, right), then head (right, corner, left)
RAFTERS = [((70, 970), (85, 981), (140, 957), (630, 185), (612, 152), (592, 152)), ((160, 1022), (175, 1032), (237, 999), (758, 190), (744, 138), (727, 135)),
           ((257, 1078), (275, 1088), (333, 1055), (926, 132), (906, 114), (876, 110)), ((358, 1133), (373, 1142), (430, 1110), (1027, 178), (1022, 128), (1003, 118)),
           ((450, 1187), (468, 1197), (522, 1164), (1160, 170), (1156, 128), (1131, 116)), ((553, 1240), (565, 1250), (614, 1220), (1297, 160), (1290, 124), (1271, 103)),
           ((650, 1297), (665, 1305), (716, 1274), (1431, 155), (1426, 120), (1404, 102)), ((735, 1341), (750, 1351), (800, 1327), (1566, 122), (1588, 90), (1548, 68))]
JOISTS = [(182, 855), (280, 902), (374, 961), (473, 1021), (570, 1070), (665, 1127), (764, 1179)]     # where a floor joist crosses in front of each of the first seven


def house(b, x, y, tall):
    """The frame, `tall` cells high, its top left corner at x, y."""
    im = thumblib.commons("File:Frame (PSF).png", WORK, 1280).convert("L")
    if im.size[0] != 1788:
        im = im.resize((1788, 2137), Image.LANCZOS)
    g = np.asarray(im, np.float32) / 255
    roof = Image.new("L", im.size, 0)
    for r in RAFTERS:
        ImageDraw.Draw(roof).polygon([(u * 1788 / 1757, v * 1788 / 1757) for u, v in r], fill=255)
    for u, v in JOISTS:
        ImageDraw.Draw(roof).polygon([(u + i, v + j) for i, j in ((-7, 11), (4, -10), (89, -60), (89, 55), (-5, 55))], fill=0)
    roof = np.asarray(roof) > 127
    k = tall * S / 2137
    w, h = round(1788 * k), round(2137 * k)
    left, top = round(x * S), round(y * S)
    big = lambda a: np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32)[..., None] / 255
    ink, tint = np.clip((.75 - big(g)) / .4, 0, 1), np.clip(big(roof.astype(np.float32)) * 1.6 - .3, 0, 1)
    arr = np.asarray(b.im, np.float32).copy()
    part = arr[top:top + h, left:left + w]
    part[:] = part * (1 - tint) + np.array(b.p["y"]) * tint
    part[:] = part * (1 - ink) + np.array(b.p["m"]) * ink
    b.ground(arr.astype(np.uint8))


def padlock(b, cx, y, w, edge=0):
    """A padlock w cells wide, its shackle's top at y, with a margin of the paper round it."""
    h, r, t = w * .78, w * .33, w * .15
    top = y + w * .62
    if edge:
        b.dot(cx, y + r, r + edge, "g"); b.box(cx - r - edge, y + r, 2 * (r + edge), top - y - r, "g")
        b.box(cx - w / 2 - edge, top - edge, w + 2 * edge, h + 2 * edge, "g")
    b.dot(cx, y + r, r); b.box(cx - r, y + r, 2 * r, top - y - r + .5)
    b.dot(cx, y + r, r - t, "g"); b.box(cx - r + t, y + r, 2 * (r - t), top - y - r, "g")
    b.box(cx - w / 2, top, w, h)
    b.dot(cx, top + h * .4, w * .1, "g"); b.box(cx - w * .045, top + h * .4, w * .09, h * .32, "g")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        house(b, 5.5, 3.2, 57.5)
        padlock(b, 51, 40.6, 13, 1.6)
    else:
        house(b, 7, .4, 35)
        padlock(b, 48.5, 13.9, 14)
    return b.image()

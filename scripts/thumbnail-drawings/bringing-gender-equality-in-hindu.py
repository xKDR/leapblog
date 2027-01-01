"""Thumbnail for "Bringing gender equality in the Hindu Succession Act: An overdue reform" (2021-12-14).

Shows: a real old iron key with a tag that bears the sign for a woman. Dots lead from the tag to a
house that bears the sign for a man.

Yellow: the tag and the dots, her property on its way to his family. The article: "the relatives of a
woman's husband have a stronger claim to her property than her parents and siblings. This is not true
of the property belonging to a man." This is the rule when a widow dies childless and without a will
(Section 15(1)), and it covers what she earned herself.

The real picture: Key MET 51226, iron, Spanish, 16th century. The Metropolitan Museum of Art, gift of
Henry G. Marquand, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Key_MET_51226.jpg

Illustrative: the key stands for any house key and is not in the article. Her own family, who are
passed over, are not in the picture. In the wide picture the key hangs by its ring.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/12/bringing-gender-equality-in-hindu"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Iron key, Spanish, 16th century. The Metropolitan Museum of Art, gift of Henry G. Marquand, CC0, "
          "via Wikimedia Commons, changed.")
ALT = "An old iron key with a yellow tag bearing the sign for a woman, and dots leading from the tag to a house bearing the sign for a man."

WORK = tl.CACHE / "bringing-gender-equality-in-hindu"
smooth = tl.drawing_tools().smooth
S = tl.U * tl.SS

# the key's outline in the copy 1280 pixels wide, all but its bit, which is found by its darkness
BODY = [(77, 300), (84, 272), (104, 251), (126, 250), (150, 261), (172, 258), (178, 230), (194, 192), (226, 156), (266, 134), (312, 127), (356, 133),
        (400, 160), (432, 195), (448, 230), (464, 245), (482, 240), (506, 238), (528, 239), (548, 241), (570, 241), (582, 248), (700, 249), (1118, 245),
        (1133, 249), (1142, 285), (1149, 318), (1149, 336), (960, 338), (700, 336), (580, 341), (570, 350), (548, 354), (528, 356), (506, 355), (484, 354),
        (466, 352), (448, 372), (430, 408), (400, 438), (356, 460), (316, 466), (272, 458), (230, 430), (196, 390), (178, 345), (170, 316), (150, 338),
        (126, 348), (100, 344), (82, 324)]
HOLE = (95, 269, 156, 330)                          # the small ring at its end


def ring(b, x, y, r, t, k, ground):
    b.dot(x, y, r, k); b.dot(x, y, r - t, ground)


def woman(b, x, y, r, t, k, ground):
    """The sign for a woman; x, y is the middle of its ring."""
    b.box(x - t / 2, y + r - t / 2, t, r * 1.5, k)
    b.box(x - r * .68, y + r + r * .62 - t / 2, r * 1.36, t, k)
    ring(b, x, y, r, t, k, ground)


def man(b, x, y, r, t, k, ground):
    """The sign for a man; x, y is the middle of its ring."""
    c = math.sqrt(.5)
    e = r * 1.95 * c
    b.line([(x + r * c * .9, y - r * c * .9), (x + e, y - e)], t, k)
    h = r * .95
    b.box(x + e + t / 2 - h, y - e - t / 2, h, t, k)
    b.box(x + e - t / 2, y - e - t / 2, t, h, k)
    ring(b, x, y, r, t, k, ground)


def key(p, width):
    """The old key in flat tones, `width` cells long, and the mask that cuts it out. Its bit is at the right."""
    im = tl.commons("File:Key MET 51226.jpg", WORK, 1280)
    L, T, R, B = 72, 122, 1158, 488
    k = width * S / (R - L)
    size = (round((R - L) * k), round((B - T) * k))
    g = tl.soft(tl.lum(im.crop((L, T, R, B)).resize(size, Image.LANCZOS)), 5 * width / 54)
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    at = lambda x, y: ((x - L) * k, (y - T) * k)
    d.polygon([at(x, y) for x, y in smooth(BODY + BODY[:1], 8)], fill=255)
    d.ellipse([*at(*HOLE[:2]), *at(*HOLE[2:])], fill=0)
    bit = np.zeros(g.shape, bool)
    (x0, y0), (x1, y1) = at(960, 330), at(1158, 488)
    bit[round(y0):round(y1), round(x0):round(x1)] = True
    solid = (np.asarray(m) > 127) | (bit & (g < .70))
    solid = tl.soft(solid.astype(np.float32), 3) > .5
    out = tl.clean(tl.poster(g, (.36, .52, .74), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 11 if width > 40 else 7)
    return Image.fromarray(out), Image.fromarray((solid * 255).astype(np.uint8))


# the key: its length, place, and the middle of its ring; the tag's corner; the house: left wall, eaves, floor;
# the dots: first place, height, size and distance; the size of the tag and the house
LAYOUT = {"square": (54, (5, 6), (7.3, 15.2), (6, 32), (38.5, 40.5, 58), (25.8, 47.4, 1.1, 2.2), 1),
          "wide": (31, (2.7, 2.5), None, (16.7, 10.1), (43.4, 15, 33), (33.2, 23.6, 1, 1.95), .88)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    length, (kx, ky), end, (x, y), (hx, hy, floor), (dx, dy, t, gap), f = LAYOUT[shape]
    art, m = key(b.p, length)
    if shape == "wide":                             # hung by its ring, its bit towards the edge
        art, m = art.transpose(Image.ROTATE_270), m.transpose(Image.ROTATE_270)
        k = length / 1086                           # cells to a pixel of the photograph
        end = (kx + (488 - 299.5) * k, ky + (125.5 - 72) * k)
    b.im.paste(art, (round(kx * S), round(ky * S)), m)
    # the tag, tied to the ring at the key's end
    w, h = 17 * f, 26 * f
    c = x + w / 2
    b.line([end, (c, y + 3 * f)], .55)
    b.poly([(x + 4 * f, y), (x + w - 4 * f, y), (x + w, y + 4 * f), (x + w, y + h), (x, y + h), (x, y + 4 * f)], "y")
    b.dot(c, y + 3 * f, 1.2 * f, "g")
    b.line([end, (c, y + 3 * f)], .55)
    woman(b, c, y + 11.6 * f, 4.3 * f, 1.9 * f, "m", "y")
    # his family's house
    hw = 18 * f
    for i in range(8):
        over = (hw + 4 * f) * (1 - i / 9)
        b.box(hx + hw / 2 - over / 2, hy - 1 * f - i * 1.06 * f, over, 1.1 * f)
    b.box(hx, hy, hw, floor - hy)
    man(b, hx + hw / 2 - 1.7 * f, floor - 7 * f, 4.1 * f, 1.8 * f, "g", "m")
    for i in range(5):
        b.box(dx + i * gap, dy, t, t, "y")
    return b.image()

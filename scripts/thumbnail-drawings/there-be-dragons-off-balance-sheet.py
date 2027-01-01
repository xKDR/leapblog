"""Thumbnail for "There be dragons: Off-balance-sheet liabilities of the Indian State" (2018-11-13).

Shows   The sea serpent of the Carta Marina coils round a ship. The black squares are the course the ship had
        been sailing. The wide picture shows more of the sea to the east: the map's whirlpool and another ship.
Yellow  The serpent: the liabilities that are not on the chart of the public debt.
Finding "These liabilities add up to large sums of money, of the same order of magnitude as the overt stock of
        public debt."
Picture Carta Marina, a map by Olaus Magnus, 1539, public domain, Wikimedia Commons.
        https://commons.wikimedia.org/wiki/File:Carta_Marina.jpeg
Illustrative  The size of the debt is not shown. Names on the map are taken out. The ship's course is drawn. In the wide picture
        the islands and coast to the east are replaced by repeated stretches of the map's own open sea.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/11/there-be-dragons-off-balance-sheet"
PAPER = "beige"
KIND = "real picture"
CREDIT = "The sea serpent, detail from the Carta Marina, a map by Olaus Magnus, 1539, public domain, via Wikimedia Commons, changed."
ALT = "A yellow sea serpent from an old sea map coils round a ship, whose course is marked in black squares."

WORK = tl.CACHE / "there-be-dragons-off-balance-sheet"

# the part of the full-size map shown (x0, y0, x1, y1), and the drawing's size at twice scale
LAYOUT = {"square": ((1678, 832, 2080, 1234), (3200, 3200)), "wide": ((1678, 860, 2318, 1220), (3200, 1800))}
# the ship's course, in the square's cells
COURSE = ((60, 7.4), (56, 8.6), (52, 9.4), (48, 10), (44, 10.3), (40, 10.4), (36, 10.4), (32, 10.3))
# wide only, in pixels of the finished wide picture: land and a sheet of names east of the serpent, given back to the sea
LAND = ((975, 470), (1060, 420), (1170, 400), (1175, 245), (1390, 230), (1420, 0), (1600, 0), (1600, 900), (975, 900))
SEA = (600, 225, 960, 535)                                   # a stretch of open sea with nothing on it
# wide only: names and letters east of the square's window, in pixels of a view of the map from (1458, 832), 1.9 to a pixel
NAMES = ((890, 30, 1130, 100), (1200, 55, 1240, 88), (825, 175, 870, 205), (1420, 165, 1520, 215), (1325, 240, 1400, 290),
         (1170, 385, 1420, 485), (1140, 665, 1265, 715), (1030, 730, 1220, 764), (1480, 265, 1600, 320), (740, 0, 900, 22))


def _close(mask, size):
    """Fill the gaps in a mask that are narrower than `size` pixels."""
    w, h = mask.shape[::-1]
    m = Image.fromarray((mask * 255).astype(np.uint8)).resize((w // 2, h // 2), Image.BOX)
    n = size // 4 * 2 + 1
    m = m.filter(ImageFilter.MaxFilter(n)).filter(ImageFilter.MinFilter(n)).filter(ImageFilter.ModeFilter(9))
    return np.asarray(m.resize((w, h), Image.BICUBIC)) > 127


def _poly(size, pts):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    box, (W, H) = LAYOUT[shape]
    k = W / (box[2] - box[0])
    z = k / (3200 / 402)                                       # the size of the map's marks against the square
    odd = lambda n: max(3, round(n * z) // 2 * 2 + 1)
    raw = tl.commons("File:Carta Marina.jpeg", WORK, None).crop(box).resize((W, H), Image.LANCZOS)
    im = raw.filter(ImageFilter.GaussianBlur(4 * z))
    a = np.asarray(raw.filter(ImageFilter.GaussianBlur(9 * z)), np.float32) / 255
    g = tl.lum(im)
    ink = g - tl.lum(raw.filter(ImageFilter.GaussianBlur(60 * z)))             # how much darker than what is around it
    area = lambda pts: np.asarray(_poly(im.size, [((x - box[0]) * k, (y - box[1]) * k) for x, y in pts])) > 127
    T = lambda pts: area([(1600 + x * .6, 740 + y * .6) for x, y in pts])      # measured on a working copy
    R = lambda x0, y0, x1, y1: T([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    # the sea: its lines in the middle shade, on plain paper
    out = tl.poster(ink, (-.07,), (p["s"], p["g"]))
    X, Y = (lambda x: round((1600 + x * .6 - box[0]) * k)), (lambda y: round((740 + y * .6 - box[1]) * k))
    sea = out.copy()
    for x0, y0, x1, y1, fx, fy in ((130, 440, 206, 480, 522, 440), (235, 636, 385, 670, 560, 772), (535, 188, 680, 246, 535, 246), (680, 188, 800, 246, 550, 246),
                                   (410, 154, 520, 178, 560, 262), (488, 300, 528, 338, 560, 255), (130, 480, 143, 823, 146, 480)):
        top, left = max(Y(y0), 0), max(X(x0), 0)                               # a name gives way to sea from beside it
        h, w = min(Y(y1), H) - top, min(X(x1), W) - left
        if h > 0 and w > 0:
            sy, sx = min(max(Y(fy), 0), H - h), min(max(X(fx), 0), W - w)
            out[top:top + h, left:left + w] = sea[sy:sy + h, sx:sx + w]
    for x0, y0, x1, y1 in ((764, 742, 805, 780), (680, 802, 805, 830)):
        out[R(x0, y0, x1, y1)] = p["g"]
    if shape == "wide":
        V = lambda x, y: (1458 + x / 1.9, 832 + y / 1.9)
        for x0, y0, x1, y1 in NAMES:
            out[area([V(x0, y0), V(x1, y0), V(x1, y1), V(x0, y1)])] = p["g"]
        # the land and its names give way to the same open sea, laid in rows that are shifted so as not to line up
        x0, y0, x1, y1 = (2 * v for v in SEA)
        tile = out[y0:y1, x0:x1].copy()
        th, tw = tile.shape[:2]
        sea = np.zeros_like(out)
        for j in range(H // th + 1):
            row = np.concatenate([tile] * (W // tw + 3), axis=1)
            shift = j * 237 % tw
            part = sea[j * th:(j + 1) * th]
            part[:] = row[:part.shape[0], shift:shift + W]
        gone = np.asarray(_poly(im.size, [(2 * x, 2 * y) for x, y in LAND])) > 127
        for x0, y0, x1, y1 in NAMES:
            gone |= area([V(x0, y0), V(x1, y0), V(x1, y1), V(x0, y1)])
        out[gone] = sea[gone]
    # the ship: black and two shades
    near = T([(176, 330), (230, 276), (310, 262), (318, 205), (352, 205), (356, 258), (418, 256), (424, 270), (452, 300), (445, 345), (475, 400), (475, 420), (440, 485),
              (400, 500), (230, 472), (210, 400), (186, 370)])
    warm = near & ((a[..., 0] - a[..., 2] > .10) | (g < .25))
    warm = _close(warm, round(61 * z)) & near
    out[near] = p["g"]
    out[warm] = tl.poster(ink, (-.045, .05), (p["m"], p["s"], p["q"]))[warm]
    # the serpent: yellow, with its ink in black
    near = T([(180, 440), (300, 400), (290, 330), (420, 320), (510, 360), (520, 500), (500, 620), (480, 690), (560, 690), (600, 655), (700, 672), (790, 680), (780, 710),
              (700, 745), (560, 745), (500, 760), (420, 740), (400, 620), (300, 650), (200, 620), (185, 500)])
    body = _close(near & (a[..., 0] - a[..., 1] > .15) & (a[..., 0] - a[..., 2] > .11), round(85 * z))
    out[body] = tl.poster(ink, (-.085,), (p["m"], p["y"]))[body]
    rim = np.asarray(Image.fromarray((body * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(odd(25)))) > 127
    out[rim & ~body] = p["m"]
    b.ground(tl.clean(out, odd(9)))
    for x, y in COURSE:                                                        # the ship's course
        d = 1.4
        if shape == "wide":                                                    # the same places on the map
            x, y = ((v * 402 / 64 + o - e) * k / 50 for v, o, e in ((x, 1678, box[0]), (y, 832, box[1])))
            d = 1.1
        b.box(x - d, y - d, 2 * d, 2 * d, "g"); b.box(x - d / 2, y - d / 2, d, d)
    return b.image()

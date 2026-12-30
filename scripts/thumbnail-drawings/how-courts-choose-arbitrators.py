"""How courts choose arbitrators (2026-11-03)

Shows: the Madras High Court on an old postcard. Nine appointments leave its tower: six go to six
different places and three go to the same one.
Yellow: the three appointments in nine that go to the same place.
Finding: the ten people appointed most often received about a third of each court's appointments.
"The ten most frequently appointed individuals received 31.6% of Bombay's appointments and 34.3% of
Madras's." Three in nine is a third.

Picture from: "The Old and the New Lighthouse and High Court Buildings, Madras", a postcard
published by Raphael Tuck & Sons, 1900s. TuckDB, CC BY 4.0, via Wikimedia Commons:
https://commons.wikimedia.org/wiki/File:THE_OLD_AND_THE_NEW_LIGHTHOUSE_AND_HIGH_COURT_BUILDINGS_MADRAS.jpg

Changed: recoloured; the sky, the pencil marks, the lighthouse and the street are taken out. The
building runs on past the right edge of the postcard, so it is trimmed there, just before its last
visible tower, which leaves the main tower in the middle (the editor asked for it to be centred).

Simplified: one yellow square stands for a group of ten people, and the picture shows Madras, not
Bombay.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/11/how-courts-choose-arbitrators"
PAPER = "beige"
KIND = "real picture"
CREDIT = "High Court, Madras, postcard published by Raphael Tuck & Sons, 1900s. TuckDB, CC BY 4.0, via Wikimedia Commons, changed."
ALT = ("The Madras High Court on an old postcard, with nine dotted lines leaving its tower: six lead to six separate "
       "black squares and three lead to one large yellow square.")
WORK = thumblib.CACHE / "how-courts-choose-arbitrators"

# positions in the postcard, in its own pixels (1634 wide)
TOWER, TOP, BASE = 908, 196, 748            # the main tower's axis and tip; the foot of the building
LEFT, PORCH, RIGHT = 366, 336, 1462         # the building's left wall, its porch, and where it is trimmed
TREES = [(495, 770), (505, 700), (560, 640), (590, 610), (650, 590), (740, 585), (800, 605), (860, 600), (900, 610), (950, 645),
         (1010, 690), (1035, 770)]


def court(b, scale, foot):
    """The building in flat tones, its tower on the picture's axis and its foot on row `foot`; `scale` is
    postcard pixels to a cell. Returns the row of the tower's tip."""
    p, h, w = b.p, b.h * thumblib.SS, b.w * thumblib.SS
    x0, y0 = TOWER - b.cols / 2 * scale, BASE - foot * scale
    im = thumblib.commons("File:THE OLD AND THE NEW LIGHTHOUSE AND HIGH COURT BUILDINGS MADRAS.jpg", WORK)
    cell = thumblib.U * thumblib.SS
    im = im.transform((w, h), Image.AFFINE, (scale / cell, 0, x0, 0, scale / cell, y0), Image.BICUBIC, fillcolor="white")
    g = thumblib.lum(im.filter(ImageFilter.GaussianBlur(3 * 16.56 / scale))).copy()
    yy = (np.arange(h) / cell * scale + y0)[:, None]
    xx = (np.arange(w) / cell * scale + x0)[None]
    sky = (yy < 190) | ((xx > 972) & (xx < 1340) & (yy < 360)) | ((xx < 800) & (yy < 312))        # and the pencil marks
    away = (xx < PORCH) | ((xx < LEFT) & (yy < 622)) | (xx > RIGHT) | (yy > BASE)
    g[sky | away] = 1
    built = np.cumsum(g < 0.60, axis=0) > 0                # everything under the roofline
    base = thumblib.poster(g, [0.30, 0.50], [p["m"], p["s"], p["q"]])
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon([((x - x0) / scale * cell, (y - y0) / scale * cell) for x, y in TREES], fill=255)
    low = np.asarray(m) > 127
    base[low] = thumblib.poster(g, [0.32], [p["s"], p["q"]])[low]
    base[~built | away] = p["g"]
    b.ground(thumblib.clean(base.astype(np.uint8), 9))
    return (TOP - y0) / scale


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    ox = b.cols / 2
    if shape == "square":
        foot, line = 59.4, (3.3, 57.4, 0.6)
        tip = court(b, 19.9, foot)
        places = [(4.8, 27.5), (4.8, 17), (13, 7.5)]                    # centres, on the left; mirrored on the right
        bends = [(18, 21.5), (20, 17.5), (24, 13.5)]
        start, lift, side, big, top, rows, gap = 4.5, 2.6, 3, 8, 4, 9, 1.8
        dot, dotgap = 0.5, 1.5
    else:
        foot, line = 33.2, (13, 38, 0.5)
        tip = court(b, 30.4, foot)
        places = [(4.5, 25), (4.5, 14.5), (12.5, 5)]
        bends = [(11, 15.5), (17, 11.5), (22, 8)]
        start, lift, side, big, top, rows, gap = 3.6, 1.6, 3, 5.6, 1.8, 4, 1.65
        dot, dotgap = 0.45, 1.3
    b.box(line[0], foot, line[1], line[2], "m")
    oy = tip - 1.4
    for i, ((x, y), (bx, by)) in enumerate(zip(places, bends)):
        for flip in (-1, 1):
            at = lambda v: ox + flip * (ox - v)
            b.curve((at(ox - start), oy - i * lift), (at(bx), by), (at(x + side / 2 + 1.5), y), "m", dot, dotgap)
            b.box(at(x) - side / 2, y - side / 2, side, side, "m")
    for dx in (-2.2, 0, 2.2):
        for i in range(rows):
            b.box(ox + dx - 0.5, oy - 0.5 - i * gap, 1, 1, "y")
    b.box(ox - big / 2, top, big, big, "y")
    return b.image()

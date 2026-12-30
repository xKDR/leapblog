"""Establishing the baseline for the Kollam district court reform.

Shows   An old plan of the fort at Kollam, inside a border of twenty-four squares for the months of
        two years.
Yellow  Twenty months of twenty-four: the length of the median case.
Finding "In Kollam, the median case takes 609 days over 12 hearings." 609 days is 20.0 months of
        30.4 days, drawn as twenty.
Picture Jacques-Nicolas Bellin, "Plan de la Forteresse de Coylan", 1756. Public domain, Wikimedia
        Commons: File:1756 Bellin Map of Kollam Fort, Kerala, India - Geographicus -
        Coylan-bellin-1756.jpg
Illustrative  The fort places the picture in the right town; it has nothing to do with the court.
        The border of two years is only a frame to count against.
Removed from the plan  Its title, border, scale, stains and the strip of open sea with the large
        ship. The square also leaves out the small ships; the wide picture keeps them.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image
import thumblib

FOLDER = "2025/11/establishing-baseline-for-kollam"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Plan of the fort at Coylan (Kollam), Jacques-Nicolas Bellin, 1756, public domain, via Wikimedia Commons."
ALT = "An eighteenth-century plan of the fort at Kollam inside a border of twenty-four squares, twenty of them yellow and four only dotted outlines."
WORK = thumblib.CACHE / "establishing-baseline-for-kollam"
PLAN = "File:1756 Bellin Map of Kollam Fort, Kerala, India - Geographicus - Coylan-bellin-1756.jpg"

# Parts of the plan taken out (x0, y0, x1, y1), in units of 1/1500 of the sheet's width.
OUT = {
    "square": [(0, 0, 1500, 110), (500, 0, 1000, 162), (0, 0, 268, 300), (1000, 0, 1150, 190), (1311, 0, 1500, 900),
               (1255, 690, 1500, 900), (1200, 420, 1500, 600), (0, 868, 698, 1000), (0, 380, 262, 500),
               (565, 765, 632, 860), (1022, 180, 1044, 262), (750, 100, 1000, 166)],
    "wide": [(0, 0, 1500, 110), (500, 0, 1000, 166), (1000, 0, 1150, 190), (1240, 690, 1500, 960), (0, 820, 430, 1000),
             (0, 868, 698, 1000), (565, 765, 632, 860), (565, 805, 655, 860), (855, 165, 890, 185),
             (640, 190, 655, 205), (1022, 180, 1044, 262)],
}


def outline_box(b, x, y, size, t=0.5):
    """A dotted outline: an empty month."""
    n = round(size / (2 * t))
    for i in range(n + 1):
        d = (size - t) * i / n
        for xx, yy in ((x + d, y), (x + d, y + size - t), (x, y + d), (x + size - t, y + d)):
            b.box(xx, yy, t, t, "m")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    square = shape == "square"
    im = thumblib.commons(PLAN, WORK)
    k = im.size[0] / 1500
    x0, y0, x1, y1 = (222, 92, 1322, 905) if square else (62, 108, 1428, 905)
    im = im.crop(tuple(round(c * k) for c in (x0, y0, x1, y1)))
    g = thumblib.lum(im)
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]] / k
    xx, yy = xx + x0, yy + y0
    ink = np.clip((0.72 - g) / 0.5, 0, 1) ** 0.9
    for a, c, d, e in OUT[shape]:
        ink[(xx > a) & (xx < d) & (yy > c) & (yy < e)] = 0
    ink[(yy > 905 - (xx - 950) * 0.4) & (yy > (0 if square else 640))] = 0      # the open sea
    if square:
        wpx = round(48.5 * 50); hpx = round(wpx * im.size[1] / im.size[0])
    else:
        hpx = round(21.5 * 50); wpx = round(hpx * im.size[0] / im.size[1])
    pic = Image.fromarray(thumblib.ramp(ink, [(0, p["g"]), (0.35, p["q"]), (0.6, p["s"]), (1, p["m"])])).resize((wpx, hpx), Image.LANCZOS)
    b.im.paste(pic, ((b.im.width - wpx) // 2, (b.im.height - hpx) // 2))
    # the months, clockwise from the top left: 7 by 7 round the square, 9 by 5 round the wide one
    nx, ny, size, edge = (6, 6, 5, 2.5) if square else (8, 4, 4, 2)
    sx, sy = (b.cols - 2 * edge - size) / nx, (b.rows - 2 * edge - size) / ny
    cells = [(i, 0) for i in range(nx)] + [(nx, i) for i in range(ny)] + \
            [(nx - i, ny) for i in range(nx)] + [(0, ny - i) for i in range(ny)]
    for n, (i, j) in enumerate(cells):
        x, y = edge + i * sx, edge + j * sy
        b.box(x - 1, y - 1, size + 2, size + 2, "g")
        if n < 20:
            b.box(x, y, size, size, "y")
        else:
            outline_box(b, x, y, size)
    return b.image()

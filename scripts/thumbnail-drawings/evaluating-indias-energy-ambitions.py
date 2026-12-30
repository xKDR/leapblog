"""Evaluating India's energy ambitions: ten plots on a solar park still being built, one solid and nine empty.

Shows     Khavda, in Kutch, Gujarat, a very large solar and wind park still being built, from a satellite: panels
          black, salt flat plain. On it are ten equal plots. One is solid; nine are only outlines.
Yellow    The nine empty plots: renewable capacity announced and not completed.
Finding   "of the total announced conventional (CE) and renewable (RE) capacity, only 15% and 9% have been completed,
          respectively". 9% is rounded to one in ten.
Picture   Sentinel-2, Copernicus, 23 December 2026; free to use and change. The wide picture uses a window of the
          same place that reaches further west, over the salt flat.
Checked   OpenStreetMap places the Khavda Renewable Energy Park at 24.1127 N, 69.3672 E, in the middle of the panels.
Illustrative: one in ten is the national share, not Khavda's own record, and the ten plots are not real plots there.
          The article does not name Khavda. Black is everything dark in the picture, so in the square a strip of
          scrub at the upper left is black too; in the wide one the scrub west of the park is made pale.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/04/evaluating-indias-energy-ambitions"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Khavda Renewable Energy Park, Kutch, Gujarat, India. Contains modified Copernicus Sentinel data 2026."
ALT = ("Satellite view of the Khavda solar park with ten square plots drawn over it: one is solid black and "
       "nine are empty yellow outlines.")
WORK = tl.CACHE / "evaluating-indias-energy-ambitions"
DATES = ("2025-10-01", "2026-12-30")


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    if shape == "square":                                           # 20 km across
        im = tl.satellite(69.36724, 24.11269, 11, WORK, *DATES).crop((0, 0, 2000, 2000))
        k, scrub = 1, None
        plots, size, edge = [(6 + i % 5 * 11, 40 + i // 5 * 11) for i in range(10)], 8, 1.5
    else:                                                           # 27 km across, further west
        box = (280, 650, 3000, 2180)
        im = tl.satellite(69.30, 24.13, 15, WORK, *DATES).crop(box)
        k = .74
        west = [(0, 0), (1570, 0), (1570, 745), (1390, 815), (1240, 870), (1240, 1230), (1700, 1870), (1950, 2180), (0, 2180)]
        scrub = Image.new("L", (b.w * tl.SS, b.h * tl.SS), 0)
        z = b.w * tl.SS / (box[2] - box[0])
        ImageDraw.Draw(scrub).polygon([((x - box[0]) * z, (y - box[1]) * z) for x, y in west], fill=255)
        plots, size, edge = [(5 + i % 2 * 6.6, 2.4 + i // 2 * 6.6) for i in range(10)], 4.8, 1
    cover = b.cover(im)
    a = np.asarray(cover, np.float32) / 255
    base = tl.poster(tl.soft(tl.lum(cover), 4 * k), (0.585, 0.70), (p["m"], p["q"], p["g"]))
    base[tl.soft(np.clip((a[..., 1] - a[..., 0]) * 4, 0, 1), 5 * k) > 0.25] = p["q"]     # salt ponds are not panels
    if scrub:
        base[(np.asarray(scrub) > 0) & (base == p["m"]).all(-1)] = p["q"]
    b.ground(tl.clean(tl.clean(base, 9), 9))
    for i, (x, y) in enumerate(plots):
        b.box(x - .5, y - .5, size + 1, size + 1, "g")
        if i == 0:
            b.box(x, y, size, size, "m")
        else:
            b.frame(x, y, size, size, "y", edge)
    return b.image()

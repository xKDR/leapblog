"""Cross-Border Frictions in India and Impact on Growth.

Shows: the Admiralty chart of the Port of Bombay with five drawn ships, one for each kind of
cross-border flow. Two run in to the docks; three are held outside at a barrier.
Yellow: the three ships held outside, the flows with high friction.
Finding: India puts high friction on three of five kinds of flow. Table 1, "Relative intensity of
cross-border friction, by flow type", scores India: Trade moderate, Capital high, Technology
moderate to high, Data high, Financial high. The three highs are the
three yellow ships; the order of the ships down the picture is not the order of the table.
Picture from: "File:Bombay port admiralty chart 1914.png", Wikimedia Commons, public domain. The
chart's own lettering says: surveyed under Commander C.F. Oldham R.N., 1892-3, published 30 July 1894,
new edition 4 September 1914. Its magnetic variation is for 1919, so this copy carries small later
corrections.
Illustrative: ships stand for all five flows, though capital, data and finance do not travel by sea,
and an old port stands for the border today. The ships' places and routes are not from the chart. The
two black ships also meet some friction (moderate, and moderate to high), which is not shown.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/10/cross-border-frictions-in-india-and"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Admiralty chart of the Port of Bombay, C.F. Oldham R.N., 1914, public domain, via Wikimedia Commons."
ALT = ("An old Admiralty chart of the Port of Bombay with five drawn ships: two black ones run in to the docks, "
       "and three yellow ones are held outside at barriers.")
WORK = tl.CACHE / "cross-border-frictions-in-india-and"

CHART_W = 3840                            # width of the copy Commons serves; the windows are measured on it
WINDOW = {"square": (710, 1650, 3010, 3950), "wide": (500, 1850, 3700, 3650)}
# each ship: x, y, colour, and the dock its track reaches (None: held at a barrier)
SHIPS = {"square": [(47, 14, "m", 30), (50, 25, "y", None), (52, 35, "y", None), (46, 45, "m", 31), (51, 53, "y", None)],
         "wide": [(50, 2.5, "m", 28.5), (53, 9.5, "y", None), (55, 16.5, "y", None), (49, 23.5, "m", 26.5), (54, 30.5, "y", None)]}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:Bombay port admiralty chart 1914.png", WORK).convert("L")
    k = im.width / CHART_W
    im = im.crop([round(v * k) for v in WINDOW[shape]]).resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)
    g = np.asarray(im, np.float32) / 255
    ink = np.clip((0.93 - g) / 0.55, 0, 1) ** 0.85
    b.ground(tl.ramp(ink, [(0, p["g"]), (0.35, p["q"]), (0.6, p["s"]), (1, p["m"])]))
    for x, y, c, dock in SHIPS[shape]:
        b.box(x - 0.6, y - 0.6, 7.2, 4.2, "g")
        b.box(x, y + 1, 6, 2, c); b.box(x + 1, y, 3, 1, c); b.box(x + 4, y, 1, 1, c)
        end = dock if dock else x - 6
        for i in range(int((x - 1.5 - end) / 1.5) + 1):
            b.box(x - 1.5 - 1.5 * i - 0.3, y + 1.7, 0.6, 0.6, c)
        if not dock:
            b.box(x - 7.6, y + 0.2, 0.8, 3.6, "y")
    # a chart full of fine ink: 40 tones keep the file under 900 KB
    return b.image().quantize(40, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")

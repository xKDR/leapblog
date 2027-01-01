"""Thumbnail for "Inflation got back into the target zone" (2021-01-15).

Shows: a real mercury thermometer used as an inflation gauge. The mercury stands at 4.59 per cent, the
inflation of December 2020, and the dots beyond it show where it stood in October 2020, 7.61 per cent.

Yellow: the target range, 2 to 6 per cent. The article: "headline inflation was reported at 4.59 per
cent, which is close to the target of 4 per cent, and well below the upper bound of the target range,
of 6 per cent".

The real picture: "Quicksilvertermometer Osaby", a mercury thermometer in the greenhouse at Osaby,
Sweden. Photograph by Pieter Kuiper, 2009, public domain, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Quicksilvertermometer_Osaby.JPG

Illustrative: the numbers on the glass are degrees, not per cent. One percentage point of inflation is
ten degrees here, so the target of 4 per cent sits on the thermometer's zero. The real mercury is
cleared away and a new column drawn in. The 7.61 is read off the article's chart and is not in its
words.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/01/inflation-got-back-into-target-zone"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Mercury thermometer in the greenhouse at Osaby, Sweden. Photograph by Pieter Kuiper, 2009, public domain, via Wikimedia Commons, changed."
ALT = "An old mercury thermometer across a yellow band, with its mercury back inside the band and dots showing where it stood before."

WORK = tl.CACHE / "inflation-got-back-into-target-zone"
S = tl.U * tl.SS
NOW, PEAK = 4.59, 7.61                               # per cent a year, December and October 2020


def draw(shape):
    b = tl.Board(shape, PAPER)
    across = 64
    if shape == "wide":                              # the same drawing on a narrow upright sheet, laid on its side at the end
        across = 36
        b.im = Image.new("RGB", (36 * S, 64 * S), b.p["g"])
        b.d = ImageDraw.Draw(b.im)
    k = 1280 / 669                                   # positions below were read off a copy 669 wide
    f, cx = .0655, across / 2                        # cells for one of those positions; the thermometer's middle
    x0, x1, y1 = 236, 354, 915
    im = tl.commons("File:Quicksilvertermometer Osaby.JPG", WORK, 1280).crop((round(x0 * k), 0, round(x1 * k), round(y1 * k)))
    mid = 295.5
    Y = lambda v: (570 - 69.6 * v) * f               # where a rate of inflation falls: 0 per cent at the lowest mark
    b.box(0, Y(6), across, Y(2) - Y(6), "y")
    for v in (6, 2):
        for x in [u for u in np.arange(.5, across, 2) if not cx - 5 < u < cx + 4]:
            b.box(x, Y(v) - .5, 1, 1, "m")
    W, H = round((x1 - x0) * f * S), round(y1 * f * S)
    art = im.resize((W, H), Image.LANCZOS)
    area = lambda *q: [((x - x0) * f * S, y * f * S) for x, y in q]
    cut = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(cut)
    d.polygon(area((246, -5), (344, -5), (344, 606), (330, 632), (317, 822), (275, 822), (261, 632), (246, 606)), fill=255)
    d.ellipse([c for q in area((264.5, 820), (328.5, 885)) for c in q], fill=255)
    d.polygon(area((286, 880), (308, 880), (302, 907), (293, 907)), fill=255)
    b.im.paste(Image.new("RGB", (W, H), b.p["m"]), (round((cx - (mid - x0) * f) * S), 0), cut.filter(ImageFilter.MaxFilter(21)))
    g = np.asarray(art.convert("L"), np.float32) / 255
    flat = tl.poster(tl.soft(g, 1.5), (.30, .44), (b.p["m"], b.p["s"], b.p["g"]))
    b.im.paste(Image.fromarray(flat), (round((cx - (mid - x0) * f) * S), 0), cut)
    b.d = ImageDraw.Draw(b.im)
    b.box(cx - 1, 0, 2, 606 * f, "g")                # the tube, cleared, with its mercury drawn in
    b.box(cx - .6, Y(NOW), 1.2, 830 * f - Y(NOW), "m")
    for y in np.arange(Y(NOW) - 1.9, Y(PEAK) - .5, -1.9):
        b.box(cx - .5, y, 1, 1, "m")                 # where it stood in October 2020
    if shape == "wide":                              # the bulb to the left, higher inflation to the right
        b.im = b.im.transpose(Image.ROTATE_270)
    return b.image()

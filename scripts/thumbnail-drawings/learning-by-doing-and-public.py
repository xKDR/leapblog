"""Thumbnail for "Learning by doing and public procurement in India" (2022-11-05).

Shows: a steam road roller at work. In front of it lie loose blocks; where it has passed, the road is
smooth and whole.

Yellow: the road, broken before the roller and solid behind it. Doing the work steadily is what makes it
good. The article: "ministries that tend to procure consistently, tend to have smaller procurement
spending gaps. This is consistent with the idea that there is learning by doing".

The real picture: "A Modern Road-Roller", from the magazine Good Roads, 1893. Unknown engraver, public
domain, Wikimedia Commons. https://commons.wikimedia.org/wiki/File:A_Modern_Road-Roller_in_1893.jpg

Illustrative: the eight blocks are not a count of anything. The roller is an old one from an American
magazine and is not in the article. It recalls the Ministry of Road Transport and Highways, which the
article names as "the top procuring ministry". Changed: the machine is cut out of its page and the
maker's name on it is painted over.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/11/learning-by-doing-and-public"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A Modern Road-Roller, from the magazine Good Roads, 1893. Unknown engraver, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "An old steam road roller with loose yellow blocks in front of it and a smooth yellow road behind it."

WORK = tl.CACHE / "learning-by-doing-and-public"
S = tl.U * tl.SS
# the machine's outline, on a copy 1400 pixels wide
ROLLER = [(22, 588), (36, 570), (50, 570), (53, 520), (72, 480), (96, 458), (98, 412), (130, 393), (215, 374), (216, 346), (224, 230),
          (240, 221), (272, 225), (275, 248), (312, 255), (344, 296), (350, 262), (364, 250), (352, 28), (380, 18), (437, 23), (434, 75), (424, 228),
          (484, 222), (498, 190), (516, 177), (513, 116), (523, 108), (535, 116), (533, 176), (560, 194), (566, 214), (578, 212), (578, 183),
          (752, 183), (790, 143), (850, 120), (905, 126), (950, 158), (962, 168), (952, 138), (954, 118), (976, 116), (1012, 158), (1028, 140),
          (1044, 149), (1022, 172), (1047, 210), (1040, 236), (1072, 260), (1086, 292), (1122, 294), (1124, 240), (1113, 205), (1124, 199),
          (1134, 206), (1138, 298), (1190, 312), (1186, 320), (1205, 342), (1362, 344), (1362, 462), (1367, 480), (1354, 500), (1370, 520),
          (1380, 556), (1388, 600), (1320, 613), (1306, 640), (1280, 656), (1172, 656), (1110, 690), (1062, 690), (1030, 732), (960, 780),
          (900, 801), (850, 802), (780, 786), (720, 747), (680, 692), (640, 622), (612, 600), (600, 621), (560, 611), (520, 612), (446, 612),
          (432, 638), (402, 664), (232, 712), (180, 721), (130, 702), (85, 662), (58, 617)]
LAYOUT = {"square": (11, 14.5, 50), "wide": (15.4, 2.6, 42.6)}         # the roller's left, top and width, in cells


def roller(b, left, top, k):
    """The engraved machine, cut out of its page, k cells to a pixel of the 1400 copy."""
    im = tl.commons("File:A Modern Road-Roller in 1893.jpg", WORK, 2400).convert("L")
    w = round(1400 * k * S)
    im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
    q = w / 1400
    ImageDraw.Draw(im).ellipse([1213 * q, 386 * q, 1308 * q, 438 * q], fill=40)             # the maker's name
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(x * q, y * q) for x, y in ROLLER], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.5))
    g = tl.soft(np.asarray(im, np.float32) / 255, 1.6)
    ink = np.clip((.66 - g) / .34, 0, 1)[..., None]
    art = np.array(b.p["g"]) * (1 - ink) + np.array(b.p["m"]) * ink
    b.im.paste(Image.fromarray(art.astype(np.uint8)), (round((left - 22 * k) * S), round((top - 18 * k) * S)), m)


def draw(shape):
    left, top, width = LAYOUT[shape]
    b = tl.Board(shape, PAPER)
    k = width / 1366                                                   # the roller is 1366 pixels wide on the 1400 copy
    y, edge = top + (690 - 18) * k, left + 150 * k                     # the road's upper edge, and where the smooth part begins
    b.box(edge, y, 64, 10, "y")
    for col, rows in enumerate(((0, 1, 2), (0, 2), (1, 2), (0,))):
        for r in rows:                                                 # not yet rolled: loose blocks
            b.box(edge - 3.3 * (col + 1), y + r * 3.7, 2.6, 2.6, "y")
    roller(b, left, top, k)
    return b.image()

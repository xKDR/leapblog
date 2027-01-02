"""Thumbnail for "Flat buyers under IBC: Creditors or consumers?" (2017-08-23).

Shows: A real tower that is still a bare steel frame, with eight of its bays filled in.

Yellow: the eight bays, the flats that people have paid for and do not have. The article: "Most buyers pay
the real estate developer in advance for delivery of the property at a future date. The problem begins when
the developer defaults in delivering the property on time."

The real picture: Framework of Flatiron Building, unknown photographer, about 1901. public domain, Wikimedia
Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Framework_of_Flatiron_Building.jpg

Illustrative or chosen: The building is the Flatiron Building in New York, which was finished in 1902 and
was offices. It stands for any unfinished block. Eight flats is not a figure from the article. The street
behind it is left out.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/08/flat-buyers-under-ibc-creditors-or"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("The steel frame of the Flatiron Building, New York. Photographer not known, about 1901, public domain, via "
          "Wikimedia Commons, changed.")
ALT = "The bare steel frame of a tall building under construction, with eight of its empty bays filled in yellow."
WORK = tl.CACHE / "flat-buyers-under-ibc-creditors-or"

# The flats that are paid for: corners of a bay of the steel frame, on a copy of the photograph 1182 wide.
FLATS = [[(551, 368), (625, 406), (625, 503), (551, 474)],
         [(644, 312), (704, 352), (704, 443), (644, 407)],
         [(790, 320), (833, 357), (833, 438), (790, 408)],
         [(721, 559), (773, 583), (773, 666), (721, 644)],
         [(849, 624), (886, 640), (886, 708), (849, 694)],
         [(340, 241), (380, 203), (380, 298), (340, 329)],
         [(399, 515), (443, 494), (443, 572), (399, 590)],
         [(288, 566), (322, 549), (322, 624), (288, 638)]]


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:Framework of Flatiron Building.jpg", WORK, 1576)
    x0, y0, w = (88, 0, 1094) if shape == "square" else (40, 80, 1142)
    k = im.size[0] / 1182
    h = w * b.h / b.w
    im = im.crop([round(v * k) for v in (x0, y0, x0 + w, y0 + h)]).resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 2.5)
    x = np.linspace(x0, x0 + w, g.shape[1])[None, :]
    y = np.linspace(y0, y0 + h, g.shape[0])[:, None]
    g = np.where((y > 735) & ((x < 172) | (x > 1068)), 1, g)         # the street behind is left out
    g = np.where((y > 945) & (x < 204), 1, g)
    g = g - .07 * np.clip((x - 600) / 300, 0, 1)                     # haze on the far side
    art = tl.poster(g, (.25, .40, .60), (p["m"], tl.mix(p["m"], p["s"], .45), p["s"], p["g"]))
    wall = (y > 925 + .05 * abs(x - 480)) & (x > 207) & (x < 1062) & (art == p["g"]).all(-1)
    art[wall] = p["q"]                                               # the floors already clad in stone
    b.ground(tl.clean(art, 9))
    c = b.cols / w
    for flat in FLATS:
        b.poly([((x - x0) * c, (y - y0) * c) for x, y in flat], "y")
    return b.image()

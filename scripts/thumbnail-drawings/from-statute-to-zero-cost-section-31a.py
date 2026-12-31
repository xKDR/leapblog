"""From statute to zero-cost: Section 31A and the Bombay High Court's zero-cost culture.

Shows      The Bombay High Court in an old photograph, in flat tones. Below it, a row of twenty-five
           decisions: twenty-four small squares and one bill of costs.
Yellow     The one decision in twenty-five that ordered costs.
Finding    "Out of 102 decisions under Sections 11 (appointment) and 34 (set-aside), costs were
           imposed in only four (3.9%)." Four in 102 is one in 25.5, drawn as one in twenty-five.
Picture    High Court of Judicature, Bombay, photograph by Clifton & Co., dated 1900 on Wikimedia
           Commons, public domain.
           https://commons.wikimedia.org/wiki/File:High_Court_of_Judicature,_Bombay.jpg
Not data   Which square in the row is the bill is illustrative. The lawn and the people in front of
           the court are left out, and the trees are traced by hand so that they stay pale.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

SLUG = "from-statute-to-zero-cost-section-31a"
FOLDER = "2025/11/" + SLUG
PAPER = "sage"
KIND = "real picture"
CREDIT = "High Court of Judicature, Bombay, photograph by Clifton & Co., 1900, public domain, via Wikimedia Commons."
ALT = ("The Bombay High Court in an old photograph, above a row of twenty-five decisions "
       "of which only one, in yellow, is a bill of costs.")

# the tops of the trees, in the photograph's own pixels (798 wide)
TREES = [(0, 385), (60, 380), (100, 374), (160, 378), (250, 380), (320, 398), (380, 385), (440, 365), (480, 352), (560, 362),
         (600, 388), (640, 360), (700, 345), (760, 350), (798, 345), (798, 470), (0, 470)]


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:High Court of Judicature, Bombay.jpg", tl.CACHE / SLUG)
    k = im.size[0] / 798
    # the window in the photograph's own pixels, and the line where the court ends and the row begins
    side, x0, y0, foot = (660, 128, -12, 458) if shape == "square" else (794, 2, 117, 432)
    tall = side * b.h / b.w
    big = Image.new("RGB", (round(side * k), round(tall * k)), "white")
    big.paste(im, (round(-x0 * k), round(-y0 * k)))
    g = tl.lum(b.cover(big).filter(ImageFilter.GaussianBlur(3)))
    n = g.shape[1] / side                                      # drawing pixels to one of the photograph's
    yy = np.arange(g.shape[0])[:, None] / n + y0
    dark = g < 0.70                                            # darker than the sky
    dark[:round((143 - y0) * n)] = False
    built = np.cumsum(dark, axis=0) > 0                        # everything under the roofline
    m = Image.new("L", g.shape[::-1], 0)
    ImageDraw.Draw(m).polygon([((x - x0) * n, (y - y0) * n) for x, y in TREES], fill=255)
    base = tl.poster(g, [0.36, 0.60], [p["m"], p["s"], p["q"]])
    base = np.where((np.asarray(m) > 127)[..., None], tl.poster(g, [0.34], [p["s"], p["q"]]), base)
    base[~built] = p["g"]
    base[np.broadcast_to(yy > foot, g.shape)] = p["g"]
    b.ground(tl.clean(base.astype(np.uint8), 9))
    b.box(0, (foot - y0) / side * 64, 64, 0.6, "m")
    if shape == "square":
        x, y = 4.4, 55
        for i in range(25):
            if i == 16:
                b.box(x + 0.4, y - 5, 6, 8.5, "y")
                b.box(x + 1.4, y - 3.6, 4, 0.8); b.box(x + 1.4, y - 1.8, 2.5, 0.8); b.box(x + 3.9, y + 1.2, 1.5, 0.8)
                x += 7.3
            else:
                b.box(x, y - 0.6, 1.2, 1.2)
                x += 2.0
    else:
        x, y = 3.0, 30.9
        for i in range(25):
            if i == 16:
                b.box(x, y - 3.6, 5.2, 7.2, "y")
                b.box(x + 0.9, y - 2.5, 3.4, 0.7); b.box(x + 0.9, y - 1, 2.1, 0.7); b.box(x + 3, y + 1.7, 1.3, 0.7)
                x += 6.2
            else:
                b.box(x, y - 0.6, 1.2, 1.2)
                x += 2.2
    return b.image()

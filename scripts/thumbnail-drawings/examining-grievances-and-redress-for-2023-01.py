"""Examining grievances and redress for pension products (19 January 2023).

The article of December 2022 on banking has the same folder name; its drawing is
examining-grievances-and-redress-for-2022-12.py.

Shows   An old engraving of a pocket watch, with a stack of drawn coins waiting on either side of it: a
        pension payment that is late.
Yellow  61% of the dial, clockwise from twelve: the grievances about irregular or delayed payments.
Finding "61% (43 out of 71) of the grievances pertained to irregular or delayed pension payments"
Picture Vintage pocket watch illustration, by Rawpixel Ltd. CC BY 2.0, Wikimedia Commons:
        File:Vintage pocket watch illustration (46785854501).jpg
        The engraver and the date of the engraving are not given there.
Stands for  The watch is a sign for lateness; it is not in the article.
Changed in the picture  Recoloured, cut out of its plain ground, and part of the dial filled in.
Illustrative  The number of coins, and the time on the watch.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image
import thumblib

FOLDER = "2023/01/examining-grievances-and-redress-for"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Vintage pocket watch illustration. Rawpixel Ltd, CC BY 2.0, via Wikimedia Commons, changed."
ALT = "An engraved pocket watch with 61 per cent of its dial in yellow, standing between two stacks of black coins."
WORK = thumblib.CACHE / "examining-grievances-and-redress-for-2023-01"
SHARE = .61

# size       width of the cut-out watch, and the height of its top edge, in half pixels of the finished picture
# coins      left edges of the two stacks, width of a coin, its thickness, the step up, and the height of the lowest
# ledge      left, top, width, thickness
LAYOUT = {"square": ((1800, 380), ((3.5, 51.5), 8.2, 2.3, 3.1, 54.6), (2, 57.7, 60, 1.6)),
          "wide": ((1137, 48), ((5, 46.2), 12, 2.3, 3.1, 29.6), (2.5, 32.7, 59, 1.5))}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    (wide, top), (stacks, cw, ch, step, low), ledge = LAYOUT[shape]
    im = thumblib.commons("File:Vintage pocket watch illustration (46785854501).jpg", WORK, width=1920)
    # in the picture's own pixels: the middle of the dial, and the window around the watch
    cx, cy, half, y0, y1 = 960, 1125, 440, 340, 1580
    x0 = cx - half
    k = wide / (2 * half)
    g = thumblib.lum(im.crop((x0, y0, cx + half, y1)).resize((wide, round((y1 - y0) * k)), Image.LANCZOS))
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w]
    ox, oy = (cx - x0) * k, (cy - y0) * k
    r = np.hypot(xx - ox, yy - oy) / k
    turn = (np.degrees(np.arctan2(xx - ox, oy - yy)) + 360) % 360
    paper = np.empty((h, w, 3), np.float32)
    paper[:] = p["g"]
    paper[(r < 381) & (turn < SHARE * 360)] = p["y"]
    ink = np.clip((.82 - g) / .5, 0, 1)[..., None]
    out = paper * (1 - ink) + np.array(p["m"], np.float32) * ink
    b.im.paste(Image.fromarray(out.astype(np.uint8)), (1600 - wide // 2, top))
    for x in stacks:                                                # the money that is waited for
        for j in range(7):
            b.box(x + (.8 if j % 2 else 0), low - j * step, cw, ch, "m")
    b.box(*ledge, "m")
    return b.image()

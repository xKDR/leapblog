"""Thumbnail for "A cooperative liquidity window for mutual funds: A debate" (2022-01-10).

Shows: a real cashier's window in an old bank hall, with stacks of coins standing ready behind it.

Yellow: the coins, the money the funds would pool for an emergency. The article: "I believe we can
establish a Cooperative Liquidity Window (CLW), built by mutual funds for mutual funds".

The real picture: a detail of the tellers' cage in the main banking hall of the Anglo and London Paris
National Bank, One Sansome Street, San Francisco. Photograph by the Historic American Buildings
Survey, United States National Park Service, undated, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:INTERIOR,_MAIN_BANKING_HALL,_DETAIL_OF_TELLERS_CAGE_-_Anglo_and_London_Paris_National_Bank,_One_Sansome_Street,_San_Francisco,_San_Francisco_County,_CA_HABS_CAL,38-SANFRA,144-11.tif

Illustrative: the bank stands for any cashier's window and is not in the article. The words on the
window ("Paying-Receiving 17") and the stickers and views in the panes are painted out, the opening is filled
in black, and the marble counter is redrawn flat. The number of coins means nothing. The picture
shows the proposal and not the objections to it, which the article gives as well.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/01/a-liquidity-window-for-mutual-funds"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Cashier's window, Anglo and London Paris National Bank, San Francisco. Photograph by the Historic American Buildings "
          "Survey, United States National Park Service, undated, public domain, via Wikimedia Commons, changed.")
ALT = "A cashier's window in an old bank hall, with three stacks of yellow coins standing behind it."

WORK = tl.CACHE / "a-liquidity-window-for-mutual-funds"
S = tl.U * tl.SS
NAME = ("File:INTERIOR, MAIN BANKING HALL, DETAIL OF TELLERS CAGE - Anglo and London Paris National Bank, One Sansome Street, "
        "San Francisco, San Francisco County, CA HABS CAL,38-SANFRA,144-11.tif")

# positions on the copy 1920 pixels wide
SIGN = (538, 457, 1428, 582)                        # the sign over the window
PANES = [(538, 646, 736, 1036), (1264, 646, 1434, 1036)]                   # the panes left and right of it
SIDES = [(160, 646, 352, 1036), (1624, 646, 1846, 1036)]                   # the next windows, seen only in the wide picture
OPENING = (792, 656, 1188, 1142)
COUNTER = 1157                                      # above the top of the counter, and the marble below it

# crop: left, top, width; the counter: its slab and the line under it, in cells; a coin's width and height
LAYOUT = {"square": ((350, 185, 1280), (5.6, .8), (5.2, 1.9)),
          "wide": ((180, 351, 1620), (1.7, .5), (4.2, 1.72))}


def coins(b, x, y, n, w, h):
    """A stack of n coins standing on y, each a flat band with stepped ends."""
    for i in range(n):
        t = y - (i + 1) * h
        b.box(x + .5, t, w - 1, h - .4, "y"); b.box(x, t + .45, w, h - 1.3, "y")


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    (left, above, width), (slab, under), (w, h) = LAYOUT[shape]
    im = tl.commons(NAME, WORK, 1920).copy()
    d = ImageDraw.Draw(im)
    d.rectangle(SIGN, fill=(60, 60, 60))            # the words out
    for pane in PANES + (SIDES if shape == "wide" else []):
        d.rectangle(pane, fill=(150, 150, 150))     # the stickers out
    im = im.crop((left, above, left + width, above + round(width * b.h / b.w)))
    g = tl.soft(tl.lum(im.resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)), 2)
    k = b.w * tl.SS / width
    cut = round((COUNTER - above) * k)
    up = tl.poster(g[:cut], (.2, .32, .42, .52, .68),
                   (p["m"], tl.mix(p["m"], p["s"], .35), tl.mix(p["m"], p["s"], .7), p["s"], p["q"], p["g"]))
    low = np.zeros((b.h * tl.SS - cut, b.w * tl.SS, 3), np.uint8)
    low[:] = p["q"]
    b.ground(tl.clean(np.vstack([up, low]), 5))
    top = cut / S                                   # the marble counter, drawn flat: a slab and its front
    b.box(0, top, 64, slab, "g"); b.box(0, top + slab, 64, under, "s")
    c = width / 64                                  # picture pixels in one cell
    x0, x1, y0, y1 = (OPENING[0] - left) / c, (OPENING[2] - left) / c, (OPENING[1] - above) / c, (OPENING[3] - above) / c
    b.box(x0, y0, x1 - x0, y1 - y0, "m")
    gap = (x1 - x0 - 3 * w) / 4
    for i, n in enumerate((6, 9, 7)):
        coins(b, x0 + gap + i * (w + gap), y1 - .1, n, w, h)
    return b.image()

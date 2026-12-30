"""Market Reaction to Insider Trading: a stock ticker whose tape stays flat.

Shows: an engraving of a stock ticker from 1892. Its paper tape runs out with 21 square marks on
it, one for each day the study watched. The large mark in the middle is the day of the order.
All 21 sit on one level.

Yellow: the paper tape.

Finding: over the 21 days around 176 final SEBI orders on insider trading, share prices show no
reaction distinguishable from zero. From the article: "Cumulative Abnormal Returns (CARs) are
computed by summing AR over a 21-day event window centred on the insider trading announcement
date", and "SEBI Orders: Final adjudicatory orders; N = 176 firm-event pairs".

Picture from: William Maver, American Telegraphy: Systems, Apparatus, Operation (New York, 1892),
page 410, figure 307. Public domain, via Wikimedia Commons, File:Edison stock ticker.png.
The tape is coloured and drawn on; the engraving's own loose end of tape and cast shadow are
taken out.

Illustrative: the machine is American and stands for share prices in general. The flat row is the
average over all the orders, not the path of any one share.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/05/market-reaction-to-insider-trading"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Edison stock ticker, engraving from William Maver, 1892, public domain, via Wikimedia Commons, recoloured and changed."
ALT = ("An old engraving of a stock ticker, its yellow paper tape carrying 21 square marks in a level row, "
       "with a larger mark in the middle for the day of the regulator's order.")

WORK = tl.CACHE / "market-reaction-to-insider-trading"
# the paper tape in the engraving, in the engraving's own pixels
TAPE = [(362, 458), (384, 478), (400, 500), (432, 548), (460, 583), (484, 606), (484, 640), (530, 640), (530, 616), (518, 601),
        (495, 585), (470, 553), (450, 520), (420, 476), (396, 452)]
# the engraving's loose end of tape, and the shadow it casts: painted out
LOOSE = [(546, 478), (562, 498), (570, 530), (568, 556), (558, 582), (530, 612), (530, 720), (640, 720), (640, 440), (560, 440)]
SHADOW = [(490, 633), (460, 647), (420, 661), (380, 672), (330, 683), (290, 690), (290, 720), (490, 720)]
# engraving pixels to drawing pixels, its place; the tape's top, height, step between marks, small and large mark
WIDE = (2.0, 1440, 28, 29.1, 5.5, 2.28, 1.1, 3.2)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    # the same numbers as WIDE; the drawing is worked at 3200 pixels wide
    if shape == "square":
        k, ox, oy, top, deep, step, small, large = 3.8, 390, 70, 54.5, 5.5, 2.2, 1, 3
    else:
        k, ox, oy, top, deep, step, small, large = WIDE
    src = tl.commons("File:Edison stock ticker.png", WORK)
    big = Image.new("RGB", (b.w * tl.SS, b.h * tl.SS), "white")
    big.paste(src.resize((round(src.width * k), round(src.height * k)), Image.LANCZOS), (ox, oy))
    g = np.clip((tl.lum(big) - .12) / .74, 0, 1)
    paper = Image.new("RGB", big.size, p["g"])
    ImageDraw.Draw(paper).polygon([(x * k + ox, y * k + oy) for x, y in TAPE], fill=p["y"])
    base = np.array(p["m"], np.float32) * (1 - g[..., None]) + np.asarray(paper, np.float32) * g[..., None]
    b.ground(base.astype(np.uint8))
    s = tl.U * tl.SS
    at = lambda x, y: ((x * k + ox) / s, (y * k + oy) / s)
    b.poly([at(*q) for q in LOOSE], "g")
    b.poly([at(*q) for q in SHADOW], "g")
    lx, ly = at(484, 604)
    rx, ry = at(530, 616)
    b.box(0, top - .5, rx, deep + 1, "g")
    b.poly([(lx, ly), at(518, 601), (rx, ry), (rx, top + 1), (lx, top + 1)], "y")
    b.box(0, top, rx, deep, "y")
    mid = rx / 2
    for i in range(-10, 11):
        t = large if i == 0 else small
        x = mid + i * step + (.9 if i > 0 else -.9 if i < 0 else 0) * small
        b.box(x - t / 2, top + deep / 2 - t / 2, t, t, "m")
    return b.image()


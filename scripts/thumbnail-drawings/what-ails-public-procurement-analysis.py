"""Thumbnail for "What ails public procurement: An analysis of tender modifications in the pre-award
process" (2020-11-26).

Shows: a real public tender, for digging a canal in 1852, with five correction slips pasted over its
terms.

Yellow: the five corrections. The article: "around five or more corrigenda are issued for every
tender." Its sample is 536 corrigenda across 104 active tenders, a little over five each.

The real picture: a public tender of the Overijssel canal company (Overijsselsche Kanaal-Maatschappij),
printed in the newspaper Opregte Haarlemsche Courant on 8 November 1852, public domain, Wikimedia
Commons. Recoloured.
https://commons.wikimedia.org/wiki/File:Overijsselsche_Kanaal-Maatschappij_Aanbesteding_kanaal_met_Keerplaatsen_Opregte_Haarlemsche_Courant_08-11-1852.png

Illustrative: the notice is Dutch and is not from the article, which studies tenders of the Indian
government. It was not really corrected: the slips are drawn, and the bars on them stand for words.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/11/what-ails-public-procurement-analysis"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Public tender of the Overijssel canal company, Opregte Haarlemsche Courant, 8 November 1852, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "An old printed notice inviting bids to dig a canal, with five yellow correction slips pasted over its text."

WORK = tl.CACHE / "what-ails-public-procurement-analysis"
S = tl.U * tl.SS
FILE = ("File:Overijsselsche Kanaal-Maatschappij Aanbesteding kanaal met Keerplaatsen Opregte Haarlemsche Courant "
        "08-11-1852.png")
ROWS = ((173, 252), (305, 386), (433, 515), (561, 643), (689, 764))      # clear gaps between the notice's own lines


def notice(b, left, top, k, rim):
    """The tender with its frame, k cells for one pixel of it. Returns its width and height without the frame."""
    im = tl.commons(FILE, WORK, 1280)
    w, h = 640 * k, 872 * k
    b.box(left, top, w + 4, h + 4, "m")
    b.box(left + rim, top + rim, w + 4 - 2 * rim, h + 4 - 2 * rim, "q")
    ink = np.asarray(im.convert("L").resize((round(w * S), round(h * S)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2 * k / (51 / 872))), np.float32) / 255
    ink = ink.copy()
    ink[round(540 * k * S):, :round(3 * k * S)] = 1     # specks from the scan
    ink[round(736 * k * S):, :round(30 * k * S)] = 1
    ink = np.clip((.62 - ink) / .24, 0, 1)[..., None]
    arr = np.asarray(b.im).copy()
    x0, y0 = round((left + 2) * S), round((top + 2) * S)
    part = arr[y0:y0 + ink.shape[0], x0:x0 + ink.shape[1]]
    part[:] = (part * (1 - ink) + np.array(b.p["m"]) * ink).astype(np.uint8)
    b.ground(arr)
    return w, h


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        left, top, k, rim = 6, 4.5, 51 / 872, .7
        inset, long, thick, bar = 15, 35, 4.2, 1.5
        words = ((9, 6, 8), (6, 12), (12, 5, 7), (7, 9), (9, 11))
    else:                                                # the whole notice at the left, and the slips run on to the right
        left, top, k, rim = 4.5, 1.4, 29.2 / 872, .6
        inset, long, thick, bar = 8.6, 44.4, 2.8, 1
        words = ((11, 8, 13), (9, 14), (14, 7, 10), (8, 12), (12, 15))
    w, h = notice(b, left, top, k, rim)
    for (y, z), ws in zip(ROWS, words):
        u, v = left + 2 + inset, top + 2 + y * k
        sh = (z - y) * k
        edge = left + w + 4 - rim
        b.box(u - .6, v, edge - u + .6, sh, "q")
        b.box(edge, v - .25, rim, sh + .5, "g")
        b.box(u, v + sh / 2 - thick / 2, long, thick, "y")
        x = u + 2
        for n in ws:
            b.box(x, v + sh / 2 - bar / 2, n, bar, "m")
            x += n + 1.4
    return b.image()

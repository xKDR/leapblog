"""Correction: How large is the payment delays problem in Indian public procurement? (18 May 2021).

Shows   A page from a real shop's account book. One amount is struck out and a new one is put beside it.
Yellow  The corrected amount.
Finding "This article was republished on 14th May 2021, to correct an error in Table 2 of the original article."
Picture Account ledger of the E.T.R. and J.R. General Store, Norwood, North Carolina, 1857 to 1859, page 144.
        Writer unknown, public domain, Stanly County Museum and the Digital Public Library of America, Wikimedia
        Commons, File:Livingston Store Ledger - DPLA - 7f8ca00b7349638bb729b618e0fa364b (page 144).jpg
Illustrative  The book stands for accounts in general and its entry was not wrong: the line through it, the yellow
        slip and the figures on it are drawn by us and mean no sum. The faint ruling was drawn again.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/05/correction-how-large-is-payment-delays"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Account ledger of the E.T.R. and J.R. General Store, Norwood, North Carolina, 1857 to 1859. Writer unknown, "
          "public domain, Stanly County Museum and the Digital Public Library of America, via Wikimedia Commons, changed.")
ALT = "A handwritten page of an old account book with one amount struck out and a yellow slip with a new one beside it."
WORK = tl.CACHE / "correction-how-large-is-payment-delays"
S = tl.U * tl.SS
PAGE = "File:Livingston Store Ledger - DPLA - 7f8ca00b7349638bb729b618e0fa364b (page 144).jpg"

# the part of the page shown: left, top, width in pixels of the copy 1920 wide; the square's is the picked option's
VIEW = {"square": (550, 818, 930), "wide": (370, 1012, 1270)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, (W, H) = b.p, b.im.size
    x0, y0, side = VIEW[shape]
    n = side / b.cols                                                 # page pixels to a cell
    k = (930 / 64) / n                                                # cells here to a cell of the square
    im = tl.commons(PAGE, WORK, 1920).crop((x0, y0, x0 + side, y0 + round(side * H / W))).resize((W, H), Image.LANCZOS)
    g = tl.lum(im)
    g = tl.soft(g, 2.5 * k) / np.maximum(tl.soft(g, 60 * k), .05)     # the paper's own shade taken out
    ink = Image.fromarray(((g < .80) * 255).astype(np.uint8))
    near = np.asarray(ink.filter(ImageFilter.BoxBlur(16 * k))) > 22   # a lone speck has little ink round it
    out = np.zeros((*g.shape, 3), np.uint8); out[:] = p["g"]
    for i in range(-6, 24):                                           # the page's faint ruling, drawn again in clean lines
        page = 818 + (3.8 + i * 4.56) * 930 / 64
        v = round((page - y0) / n * S)
        if 0 <= v < H:
            out[v:v + 8] = p["q"]
    v = round((550 + 34.1 * 930 / 64 - x0) / n * S); out[:, v - 8:v + 8] = p["q"]
    out[(g < .80) & near] = p["m"]
    b.ground(out)
    x, y = (893 + 60 - x0) / n, (1182 + 200 - y0) / n
    c = lambda a: a * k
    b.box(x - c(7), y - c(.1), c(14), c(.75))                         # the old figure, struck out
    l, w, h = x + c(8.6), c(18), c(7.6)                               # the slip with the new one
    t = y - h / 2
    b.box(l - c(.5), t - c(.5), w + c(1), h + c(1), "g"); b.box(l, t, w, h); b.box(l + c(.8), t + c(.8), w - c(1.6), h - c(1.6), "y")
    for dx in (2.6, 5.5, 10.1, 13):
        b.box(l + c(dx), t + c(2.1), c(2.2), h - c(4.2))
    b.box(l + c(8.4), t + h - c(3.1), c(1), c(1))
    return b.image()

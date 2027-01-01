"""Thumbnail for "How large is the payment delays problem in Indian public procurement?" (2021-03-22).

Shows: a real bill of 1895, shown as not yet paid, with a wall calendar of twelve months over its corner.

Yellow: the calendar. Listed companies owned by the central government owe their suppliers more than they
buy in a year, so a year's worth of purchases is not yet paid for. The article: "CPSEs had annual average
outstanding trade payables of Rs.1.3 trillion as against an annual average procurement value of Rs.1.1
trillion". The total in its table is 113.81 per cent; its text says 18 per cent higher, from rounded figures.

The real picture: a bill of the Paris stationer and printer Ducondut, 8 January 1895, maker of the sheet not
known, in the Musée Carnavalet, one of the Paris Musées, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Facture_de_Ducondut,_papeterie_et_imprimerie,_en_date_du_8_janvier_1895._Paris_Mus%C3%A9es_20230912075840.jpg

Illustrative: the bill is French and stands for bills in general. It had in fact been paid, so the receipt
stamp, the words of receipt, the signature and the client's stamp are taken out, and the credit says so.
The twelve squares are a year of purchases, not the time that each supplier waits.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/03/how-large-is-payment-delays-problem-in"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A bill of the Paris stationer Ducondut, 8 January 1895, shown without the marks that say it was paid. Maker not known, "
          "Paris Musées, CC0, via Wikimedia Commons, changed.")
ALT = "An old handwritten bill with a yellow wall calendar of twelve squares over its corner."

WORK = tl.CACHE / "how-large-is-payment-delays-problem-in"
S = tl.U * tl.SS
BILL = "File:Facture de Ducondut, papeterie et imprimerie, en date du 8 janvier 1895. Paris Musées 20230912075840.jpg"
PAID = ((560, 1386, 1000, 1610), (980, 1235, 1280, 1625), (90, 1555, 308, 1640), (322, 1555, 398, 1640))    # the marks that say it was paid
# the bill: its left, top and width; the calendar: its left, top and size
LAYOUT = {"square": ((3, 5.2, 54.5), (36, 33.8, 25)), "wide": ((3.5, 2.4, 35.7), (37.6, 10.3, 22.9))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    (x, y, w), (cx, cy, cw) = LAYOUT[shape]
    b.box(0, 0, b.cols, b.rows, "s")
    im = tl.commons(BILL, WORK, 1920).crop((40, 36, 1890, 1652))
    h = w * im.height / im.width
    k, q = w * S / im.width, w / 54.5
    im = im.resize((round(w * S), round(h * S)), Image.LANCZOS)
    g = tl.lum(im)
    g = tl.soft(g, 1.6 * q) / np.maximum(tl.soft(g, 70 * q), .05)        # the paper's own shade taken out
    for l, t, r, e in PAID:
        g[round((t - 36) * k):round((e - 36) * k), round((l - 40) * k):round((r - 40) * k)] = 1
    ink = tl.ramp(g, [(.5, p["m"]), (.74, tl.mix(p["m"], p["s"], .5)), (.9, p["g"]), (1, p["g"])])
    b.im.paste(Image.fromarray(ink), (round(x * S), round(y * S)))
    ch = cw                                              # the calendar, with a thin margin of the ground
    u = cw / 25
    b.box(cx - .9, cy - .9, cw + 1.8, ch + 1.8, "g")
    b.box(cx, cy, cw, ch, "m"); b.box(cx + 1.3 * u, cy + 6 * u, cw - 2.6 * u, ch - 7.3 * u, "y")
    for dx in (5.2 * u, cw - 7.4 * u):
        b.box(cx + dx - .6, cy - 2.3 * u - .6, 2.2 * u + 1.2, 4.4 * u + 1.2, "g"); b.box(cx + dx, cy - 2.3 * u, 2.2 * u, 4.4 * u, "m")
    side, px, py = 3.1 * u, 5.3 * u, 5.35 * u
    for i in range(12):                                  # the twelve months
        b.box(cx + cw / 2 - (3 * px + side) / 2 + i % 4 * px, cy + 6 * u + (ch - 7.3 * u) / 2 - (2 * py + side) / 2 + i // 4 * py, side, side, "m")
    return b.image()

"""Demonetisation needs a Parliamentary law to be fool-proof (1 December 2016).

Shows   A real five rupee note of the Government of India, of 1871, crossed out by two lines of black
        squares. The cross passes behind the printed promise and does not strike it out.
Yellow  The promise on the note: "Promise to pay the bearer on demand the sum of five rupees".
Finding A notification can end a note's use as money, but not the duty to honour it, which only a law can
        lift: "The RBI Governor's signed promise on every note to pay the bearer will have to be honoured
        till such a law is passed."
The real picture: "Government of India - Five Rupees - Uniface with Green under print", a note dated Calicut
or Madras, 24 June 1871, public domain, Wikimedia Commons. Recoloured.
https://commons.wikimedia.org/wiki/File:Government_of_India_-_Five_Rupees_-_Uniface_with_Green_under_print.jpg
Illustrative: the note is far older than the notes of 500 and 1,000 rupees the article is about, and was
issued by the Government, not the Reserve Bank. It carries the same kind of promise. The cross is drawn.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/12/demonetisation-needs-parliamentary-law"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("A five rupee note of the Government of India, Calicut or Madras, 1871, public domain, via Wikimedia Commons, changed.")
ALT = ("An old five rupee note crossed out with black squares, except for its printed promise to pay the bearer, which stands clear in "
       "yellow.")

WORK = tl.CACHE / "demonetisation-needs-parliamentary-law"
S = tl.U * tl.SS
NOTE, PROMISE = (40, 26, 1236, 752), (196, 222, 1094, 374)               # left, top, right, bottom on a copy 1280 wide


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    w, t = (56, 1.8) if shape == "square" else (47, 1.4)
    im = tl.commons("File:Government of India - Five Rupees - Uniface with Green under print.jpg", WORK, 1280).crop(NOTE)
    k = w / (NOTE[2] - NOTE[0])                                          # cells for one pixel of the photograph
    h = k * (NOTE[3] - NOTE[1])
    x, y = (b.cols - w) / 2, (b.rows - h) / 2
    g = tl.soft(tl.lum(im.resize((round(w * S), round(h * S)), Image.LANCZOS)), 2.5)
    b.box(x - .6, y - .6, w + 1.2, h + 1.2)
    b.im.paste(Image.fromarray(tl.poster(g, (.38, .56), (p["m"], p["s"], p["q"]))), (round(x * S), round(y * S)))
    over = 9 if shape == "square" else 1.2                               # the cross that strikes the note out
    x0, x1, y0, y1 = (x + 1, x + w - 1, y - over, y + h + over) if shape == "square" else (x + 3, x + w - 3, y - over, y + h + over)
    n = round((y1 - y0) / t)
    for edge in (.5, 0):                                                 # first a pale edge, then the squares
        for i in range(n + 1):
            u, v = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            for a in (u, b.cols - u):
                wide = max(t, abs(x1 - x0) / n) + 2 * edge
                b.box(a - wide / 2, v - t / 2 - edge, wide, t + 2 * edge, "m" if not edge else "q" if y < v < y + h else "g")
    px, py = x + (PROMISE[0] - NOTE[0]) * k, y + (PROMISE[1] - NOTE[1]) * k
    pw, ph = (PROMISE[2] - PROMISE[0]) * k, (PROMISE[3] - PROMISE[1]) * k
    b.box(px - .6, py - .6, pw + 1.2, ph + 1.2)
    part = g[round((py - y) * S):round((py - y + ph) * S), round((px - x) * S):round((px - x + pw) * S)]
    b.im.paste(Image.fromarray(tl.poster(part, (.40,), (p["m"], p["y"]))), (round(px * S), round(py * S)))
    return b.image()

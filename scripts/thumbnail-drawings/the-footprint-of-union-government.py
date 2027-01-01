"""Thumbnail for "The footprint of union government procurement in India" (2021-12-20).

Shows: a real ten rupee note of the Government of India from 1910. A strip of it is cut off and leads,
by a dotted line, to what it buys: an engine for goods, a computer for services, a bridge for works.

Yellow: the strip, 12 per cent of the width of the note: the share of GDP that is union government
buying. The article: "The total purchases of the union government are about Rs.3.9 trillion, and the
CPSEs additionally purchase Rs.13.8 trillion. These add up to around 12% of GDP." Near its end the
article also puts its (conservative) estimate "at about 11% of GDP".

The real picture: Government of India, 10 rupees, 1910 (A10a). National Numismatic Collection,
National Museum of American History; image by Godot13, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:IND-A10a-Government_of_India-10_Rupees_(1910).jpg

The note is dated 30 September 1910 on its face and 1910 in the title of the file; the file's date field
says 1917, which was not explained. The credit uses the date on the note.

Illustrative: the note is from 1910 and the figures are for 2016-17. The engine, the computer and the
bridge are our examples of goods, services and works, and are not in the article as such.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/12/the-footprint-of-union-government"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Ten rupee note, Government of India, 1910. National Numismatic Collection, National Museum of American History, "
          "image by Godot13, public domain, via Wikimedia Commons, changed.")
ALT = "An old ten rupee note with a strip at its right end cut off in yellow and joined by a dotted line to an engine, a computer and a bridge."

WORK = tl.CACHE / "the-footprint-of-union-government"
S = tl.U * tl.SS
SHARE = .12                                         # of GDP
BOX = (52, 50, 1868, 1112)                          # the sheet itself, in a copy 1920 pixels wide


def engine(b, x, y, k):
    """A railway engine, 15 cells wide and 10 high (times k)."""
    B = lambda a, c, w, h, col="m": b.box(x + a * k, y + c * k, w * k, h * k, col)
    B(9, 0, 6, 1); B(10, 1, 4, 6); B(11, 2, 2, 2, "g")
    B(1, 3, 9, 4); B(2, .5, 2, 3); B(6, 2, 2, 1)
    B(0, 7, 15, 1)
    for cx in (2.6, 7, 11.9):
        b.dot(x + cx * k, y + 8.2 * k, 1.9 * k); b.dot(x + cx * k, y + 8.2 * k, .6 * k, "g")


def computer(b, x, y, k):
    B = lambda a, c, w, h, col="m": b.box(x + a * k, y + c * k, w * k, h * k, col)
    B(1, 0, 13, 7.6); B(2.2, 1.2, 10.6, 5.2, "g")
    B(3.4, 2.3, 5, .9); B(3.4, 4.1, 7.4, .9)
    B(6, 7.6, 3, 1.3); B(3, 8.9, 9, 1.2)


def bridge(b, x, y, k):
    B = lambda a, c, w, h, col="m": b.box(x + a * k, y + c * k, w * k, h * k, col)
    B(0, 2, 15, 2)
    for i in range(5):
        B(i * 3.5, 0, 1, 2)
    B(0, 0, 15, .8)
    for i in range(3):
        B(i * 6.25, 4, 2.5, 6.1)
    for i in range(2):
        for j, w in enumerate((1.2, .6)):
            a = 2.5 + i * 6.25
            B(a, 4 + j, w, 1); B(a + 3.75 - w, 4 + j, w, 1)


def note(b, x0, y0, W, slit):
    """The note, W cells wide, with its last 12 per cent in yellow and `slit` cells away. Returns its height."""
    p = b.p
    im = tl.commons("File:IND-A10a-Government of India-10 Rupees (1910).jpg", WORK, 1920)
    im = im.resize((1920, round(im.height * 1920 / im.width)), Image.LANCZOS).crop(BOX)
    H = W * im.height / im.width
    im = im.resize((round(W * S), round(H * S)), Image.LANCZOS)
    dark = 1 - tl.lum(im)
    ink = np.clip((dark - .38) / .3, 0, 1)[..., None]
    lay = lambda ground: (np.array(ground) * (1 - ink) + np.array(p["m"]) * ink).astype(np.uint8)
    cut = round(im.width * (1 - SHARE))
    pale, own = lay(p["q"]), lay(p["y"])
    b.im.paste(Image.fromarray(pale[:, :cut]), (round(x0 * S), round(y0 * S)))
    b.im.paste(Image.fromarray(own[:, cut:]), (round((x0 + slit) * S) + cut, round(y0 * S)))
    return H


def draw(shape):
    b = tl.Board(shape, PAPER)
    things = (engine, computer, bridge)
    if shape == "square":
        W = 52.6
        x0, y0 = (64 - W - 1.4) / 2, 6.5
        H = note(b, x0, y0, W, 1.4)
        xs = [x0, x0 + 19.5, x0 + 39]
        for f, x in zip(things, xs):
            f(b, x, 48.2, 1)
        line = y0 + H + 4.1
        left, step = xs[0] + 7.5, 19.5 / 10         # from the yellow strip to each of the three
        for i in range(23):
            b.box(left + i * step - .5, line, 1, 1, "y")
        for i in (0, 10, 20):
            b.box(left + i * step - .5, line + step, 1, 1, "y")
        b.box(left + 22 * step - .5, line - step, 1, 1, "y")
    else:                                           # the three things stand in a column beside the note
        W, k, x0, row = 38, .8, 3, 10.6
        H = W * (BOX[3] - BOX[1]) / (BOX[2] - BOX[0])
        note(b, x0, 18 - H / 2, W, 1.1)
        for i, f in enumerate(things):
            f(b, 49, 18 - 5.05 * k + (i - 1) * row, k)
        step = row / 6
        x = 45.4                                    # the dotted line from the strip to each of the three
        for i in range(-6, 7):
            b.box(x - .45, 18 + i * step - .45, .9, .9, "y")
        for i in (-6, 0, 6):
            b.box(x + step - .45, 18 + i * step - .45, .9, .9, "y")
        b.box(x - step - .45, 18 - .45, .9, .9, "y")
    return b.image()

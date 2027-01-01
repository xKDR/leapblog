"""Thumbnail for "The EVM - VVPAT saga" (2019-05-24).

Shows: a real Indian voting machine, the unit with the buttons and the unit that counts, and beside them a
paper slip with a tick.

Yellow: the paper slip that checks the machine. The article: one booth per assembly segment means checking
4125 machines, and "if no defective is found in these 4125 chosen booths, we can say with 99.99999%
confidence" that under 1 per cent are defective.

The real picture: an electronic voting machine, India, photographed by Jayeshj, 2011, CC BY 3.0,
Wikimedia Commons. Its two units are pulled square.
https://commons.wikimedia.org/wiki/File:Electronic_voting_machine.xcf

Redrawn or illustrative: the photograph is rough, so the list of names, the signs, the display and the
covers are redrawn. The nine signs are plain shapes and not the symbols of parties. The slip is drawn,
with a tick that a real slip does not carry; the printer that makes the slips is not shown. The count of
4125 is not drawn."""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/05/the-evm-vvpat-saga"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Electronic voting machine, India. Photograph by Jayeshj, 2011, CC BY 3.0, via Wikimedia Commons, changed."
ALT = "An Indian voting machine's two units beside a yellow paper slip with a tick."

WORK = tl.CACHE / "the-evm-vvpat-saga"

def tick(b, x, y, s, k="m", w=.16):
    b.line([(x, y + s * .5), (x + s * .36, y + s * .86), (x + s, y + s * .1)], s * w, k)

def unit(im, corners, w, h):
    """A part of the photograph pulled square: its four corners (from top left, clockwise) become w by h cells."""
    u = tl.U * tl.SS
    size = (round(w * u), round(h * u))
    dst = [(0, 0), (size[0], 0), size, (0, size[1])]
    a, v = [], []
    for (x, y), (X, Y) in zip(dst, corners):
        a += [[x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y]]
        v += [X, Y]
    return im.transform(size, Image.PERSPECTIVE, np.linalg.solve(np.array(a, float), np.array(v, float)), Image.BICUBIC)

def sign(b, n, x, y, r, k="m"):
    """Nine plain signs, none of them a party's: the candidates."""
    if n == 0:
        b.dot(x, y, r, k)
    elif n == 1:
        b.poly([(x, y - r), (x + r * 1.1, y + r * .9), (x - r * 1.1, y + r * .9)], k)
    elif n == 2:
        b.box(x - r * .9, y - r * .9, 1.8 * r, 1.8 * r, k)
    elif n == 3:
        b.poly([(x, y - 1.15 * r), (x + 1.15 * r, y), (x, y + 1.15 * r), (x - 1.15 * r, y)], k)
    elif n == 5:
        b.dot(x, y, r, k); b.dot(x, y, r * .5, "g")
    elif n == 6:
        b.poly([(x, y + r), (x + r * 1.1, y - r * .9), (x - r * 1.1, y - r * .9)], k)
    elif n == 7:
        b.box(x - r, y - r * .9, 2 * r, .7 * r, k); b.box(x - r, y + r * .2, 2 * r, .7 * r, k)
    elif n == 8:
        b.box(x - r * .9, y - r * .9, .7 * r, 1.8 * r, k); b.box(x + r * .2, y - r * .9, .7 * r, 1.8 * r, k)
    else:
        b.box(x - r, y - r * .36, 2 * r, .72 * r, k); b.box(x - r * .36, y - r, .72 * r, 2 * r, k)

def machine_and_slip():
    """The square: a real Indian voting machine, and a drawn paper slip with a tick."""
    b = tl.Board("square", PAPER)
    p, u = b.p, tl.U * tl.SS
    im = tl.commons("File:Electronic voting machine.xcf", WORK, 1280)
    k = 1280 / 1100
    q = lambda *c: [(x * k, y * k) for x, y in c]
    tone = lambda part: tl.clean(tl.poster(tl.soft(tl.lum(part), 5), (.27, .45, .62), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"])), 9)
    ballot = unit(im, q((110, 30), (458, 20), (475, 768), (46, 768)), 27, 52)
    control = unit(im, q((627, 144), (898, 144), (955, 650), (643, 650)), 20, 34)
    strip = ballot.crop((round(17 * u), round(44.1 * u), 27 * u, 47 * u))     # the last row has a stray pen line on it
    ballot.paste(strip, (round(17 * u), round(47 * u)))
    bx, cx, y = 5.75, 38.25, 6
    for x, w, h, part in ((bx, 27, 52, ballot), (cx, 20, 34, control)):
        b.box(x - .5, y - .5, w + 1, h + 1, "m")
        b.im.paste(Image.fromarray(tone(part)), (round(x * u), y * u))
    # the ballot unit: its paper, which has two hand-written names, made blank; then names and signs of our own
    b.box(bx, y, 17, 52, "q"); b.box(bx, y + 49.5, 27, 2.5, "q")
    b.box(bx + 1.2, y + 3.4, 15, 46.1, "g")
    for i in range(9):
        yy = y + 5.05 + i * 2.9
        b.box(bx + 2.6, yy - .45, 7.4, .9, "s"); sign(b, (0, 1, 2, 5, 3, 7, 6, 4, 8)[i], bx + 13, yy, .8)
    # the control unit: its display, two covers and base, cleared of writing and glare
    b.box(cx, y, 20, .9, "q")
    b.box(cx + 3.6, y + 2.7, 13, 3.1, "m")
    for i in range(4):
        b.box(cx + 5.4 + i * 2.6, y + 3.6, 1.4, 1.3, "g")
    b.box(cx, y + 9.5, 20, 7.1, "m"); b.box(cx, y + 19.3, 20, 7, "m"); b.box(cx, y + 16.6, 20, 2.7, "g")
    b.box(cx, y + 26.3, 20, 7.7, "q")
    b.box(cx + 3, y + 28.6, 3.2, 1.7, "m"); b.box(cx + 12.2, y + 28.2, 5.2, 4, "m")
    # the paper slip
    sx, sy, sw, sh, n = cx - .5, y + 37.5, 21, 15, 6
    z = sw / n / 2
    b.poly([(sx, sy), (sx + sw, sy), (sx + sw, sy + sh)] + [(sx + sw - (i + 1) * z, sy + sh - (1.4 if i % 2 == 0 else 0)) for i in range(2 * n)], "y")
    tick(b, sx + 6, sy + 2.3, 9, "m", .2)
    return b.image()

def draw(shape):
    """The wide one sets the same three parts in a row."""
    square = machine_and_slip()
    if shape == "square":
        return square
    b = tl.Board(shape, PAPER)
    # each part's box in the square, in cells; its scale here; its left edge. All are centred on one line.
    for (x0, y0, x1, y1), k, left in (((5.25, 5.5, 33.25, 58.5), .57, 3.5), ((37.75, 5.5, 58.75, 40.5), .8, 22.4),
                                      ((37.75, 43.5, 58.75, 58.5), .9, 42)):
        part = square.crop((round(x0 * 25), round(y0 * 25), round(x1 * 25), round(y1 * 25)))
        size = (round((x1 - x0) * k * 50), round((y1 - y0) * k * 50))
        b.im.paste(part.resize(size, Image.LANCZOS), (round(left * 50), 18 * 50 - size[1] // 2))
    return b.image()

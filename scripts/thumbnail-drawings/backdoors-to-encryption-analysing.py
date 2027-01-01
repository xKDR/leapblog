"""Thumbnail for "Backdoors to encryption: Analysing an intermediary's duty to provide 'technical assistance'"
(2021-05-10).

Shows: an Enigma machine, the best known of all cipher machines, with a large second lock fitted to its face
and three squares running out of its side.

Yellow: the added lock and what leaves through it, the way in that the article argues against. The article:
"the government should not impose a general mandate for intermediaries to either weaken encryption standards
or create backdoors in their products/platforms."

The real picture: "An Enigma machine", photograph by Robert-brook, 2018, CC0, Wikimedia Commons. Recoloured,
and changed: two threads that hung in front of the machine, and the plate, socket, knob and catches, are
painted out; each key carries the letter of the lamp above it.
https://commons.wikimedia.org/wiki/File:An_Enigma_machine.jpg

Illustrative: the machine is German, of the Second World War, is not in the article and stands for encryption
in general. The lock, the rings round the keys, the plugs and the three squares are drawn. In the wide
picture the case is drawn wider than the real one, to make room for the lock beside the keys, and the rotors
are moved to stand over the middle of the letters.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/05/backdoors-to-encryption-analysing"
PAPER = "beige"
KIND = "real picture"
CREDIT = "An Enigma cipher machine. Photograph by Robert-brook, 2018, CC0, via Wikimedia Commons, changed."
ALT = "An old cipher machine with rows of lettered keys and a large yellow lock on its face, from which three yellow squares run out."

WORK = tl.CACHE / "backdoors-to-encryption-analysing"
S = tl.U * tl.SS                                     # one cell, in drawing pixels
# two strings hang in front of the machine in the photograph: where they run, in its pixels
STRINGS = (((362, 130), (277, 625), (243, 815), (191, 1065), (115, 1430)),
           ((452, 130), (390, 375), (330, 610), (280, 815), (211, 1065), (158, 1275), (122, 1430)))
# the 26 keys, and the plugs under the body: centres, in the photograph's pixels
KEYS = [(x * 1.896, y * 1.896) for y, xs in ((584, (114, 172, 229, 286, 344, 401, 458, 516, 574)),
                                             (634, (133, 190, 248, 305, 361, 418, 475, 531)),
                                             (684, (97, 154, 211, 267, 323, 380, 436, 492, 548))) for x in xs]
LAMPS = [(x * 1.896, y * 1.896) for y, xs in ((404, (118, 174, 231, 287, 344, 400, 456, 512, 568)),
                                              (459, (133, 190, 248, 303, 360, 415, 472, 528)),
                                              (510, (95, 153, 210, 266, 322, 378, 434, 490, 546))) for x in xs]
PLUGS = [x * 1.896 for x in (100, 158, 217, 274, 332, 390, 447, 508, 567)]
BODY = (68, 146, 1194, 1405)                         # the case in the photograph


def keyhole(b, cx, y, s, k):
    """A keyhole 7s cells tall, its top at y: a round hole over a slot that widens."""
    b.dot(cx, y + 2 * s, 2 * s, k)
    b.poly([(cx - .9 * s, y + 3 * s), (cx + .9 * s, y + 3 * s), (cx + 1.7 * s, y + 7 * s), (cx - 1.7 * s, y + 7 * s)], k)


def machine():
    """The photograph's brightness, with what stood in the way painted out."""
    g = tl.lum(tl.commons("File:An Enigma machine.jpg", WORK, 1280)).copy()
    for pts in STRINGS:
        ys, xs = [q[1] for q in pts], [q[0] for q in pts]
        for y in range(ys[0], ys[-1]):
            x = int(round(np.interp(y, ys, xs)))
            g[y, x - 7:x + 8] = np.minimum(g[y, x - 7:x + 8], np.linspace(g[y, x - 8], g[y, x + 8], 15))
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    lamps = np.where(g > .5, g, 0)                   # the keys carry the letters of the lamps above them, cut a little smaller
    g[yy > 1050] = 0
    for (x, y), (u, v) in zip(KEYS, LAMPS):
        bit = lamps[round(v) - 24:round(v) + 25, round(u) - 20:round(u) + 21]
        bit = np.asarray(Image.fromarray(np.ascontiguousarray(bit, np.float32)).resize((33, 39), Image.BICUBIC))
        g[round(y) - 19:round(y) + 20, round(x) - 16:round(x) + 17] = bit
    g[(yy < 690) & (xx > 722)] = 0                   # a plate, a socket and a knob stood where the lock goes
    g[(yy > 800) & (yy < 1030) & ((xx < np.where(yy < 920, 190, 156)) | (xx > 1092))] = 0       # two catches
    g[(yy > 990) & (yy < 1060)] = 0
    g[yy < 340] = 0
    return g


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    square = shape == "square"
    g = machine()
    if not square:                                   # the rotors, moved to the middle of the letters
        rotors = g[340:668, 200:722].copy()
        g[340:668, 200:722] = 0
        g[340:668, 361:883] = rotors
    x0, y0, x1, y1 = BODY
    g = g[y0:y1, x0:x1]
    left, top, w = (6, 6.1, 43 * S) if square else (4.5, 2.4, round(25.3 * S))
    k = w / g.shape[1]
    h = round(g.shape[0] * k)
    big = np.asarray(Image.fromarray(np.ascontiguousarray(g, np.float32)).resize((w, h), Image.BICUBIC))
    out = tl.clean(tl.poster(tl.soft(big, 4 if square else 2.4), (.34, .55), (p["m"], p["s"], p["g"])), 9 if square else 5)
    k /= S
    foot = top + h / S
    if not square:
        b.box(3.3, top, 46, h / S)                   # the wider case
    b.im.paste(Image.fromarray(out), (round(left * S), round(top * S)))
    at = lambda x, y: (left + (x - x0) * k, top + (y - y0) * k)
    r, pen = (1.55, 8) if square else (.95, 5)
    for x, y in KEYS:
        cx, cy = at(x, y)
        b.d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], outline=p["s"], width=pen)
    if square:
        for x in PLUGS:
            cx = at(x, 0)[0]
            b.box(cx - .9, foot, 1.8, 3.6); b.box(cx - .9, foot + .5, 1.8, .6, "s")
        x, y = left + 28.5, top + 2.5
        b.box(x, y, 12, 15.5, "y")
        keyhole(b, x + 6, y + 2.5, 1.5, "m")
        for i in range(3):
            b.box(x + 15.7 + i * 2.8, y + 7, 1.5, 1.5, "y")
    else:
        for i in range(9):
            cx = 3.3 + 46 * (i + .5) / 9
            b.box(cx - .8, foot, 1.6, 2.7); b.box(cx - .8, foot + .5, 1.6, .5, "s")
        x, y = 31.8, top + (h / S - 20) / 2
        b.box(x, y, 15.2, 20, "y")
        keyhole(b, x + 7.6, y + 3.35, 1.9, "m")
        for i in range(3):
            b.box(51.4 + i * 3.6, y + 9, 2, 2, "y")
    return b.image()

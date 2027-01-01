"""India's visa policy reforms (9 January 2018).

Shows   An open passport. On the left page are three stamps for the three purposes an online visa is
        given for: tourism (a camera), business (a case) and medical care (a cross). On the right page is
        a visa with two entries filled in and a third left open.
Yellow  The visa, on which the number of entries is not clear.
Finding India gives visas online, but the rules on entries are muddled when a traveller combines purposes:
        "double entry on e-tourist and e-business visa, but triple-entry on an e-medical visa. For
        activities across multiple categories, it is not clear how many entries are permitted. Therefore,
        will Mr. Smith be given a double or triple entry permit?"
Illustrative: the stamps and the visa are invented and copy no real document. All is drawn here, and
no picture was fetched.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2018/01/indias-visa-policy-reforms"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("An open passport with stamps of a camera, a case and a cross on one page, and on the other a yellow visa "
       "with an aeroplane, two filled squares and a third that is only dotted.")

S = thumblib.U * thumblib.SS
PLANE = [(0, -10), (1.1, -8.6), (1.3, -3.4), (9.5, 2), (9.5, 4), (1.3, 1.6), (.95, 6.4), (3.6, 8.4), (3.6, 9.8), (0, 8.9)]

# book    x, y, width, height of the open passport
# stamps  centre x, y and turn of the camera, the case and the cross; then their scale
# visa    x, y, width, height; plane: centre x, y, scale; row: left and top of the three entries
LAYOUT = {"square": dict(book=(4, 8, 56, 48), stamps=((13.9, 18.1, 9), (21.2, 32, -7), (14.2, 46, 6)), scale=1,
                         visa=(34.9, 14, 22, 36), plane=(46.77, 26.6, .74), row=(38.5, 39.6)),
          "wide": dict(book=(3, 2, 58, 32), stamps=((11.2, 10.9, 9), (23.7, 18, -7), (11.2, 25.1, 6)), scale=.82,
                       visa=(35.1, 5.5, 22, 25), plane=(46.83, 14.3, .6), row=(38.7, 22.2))}


def plane(b, cx, cy, k, c, turn):
    pts = PLANE + [(-x, y) for x, y in PLANE[::-1]]
    t = np.radians(turn)
    b.poly([(cx + k * (x * np.cos(t) - y * np.sin(t)), cy + k * (x * np.sin(t) + y * np.cos(t))) for x, y in pts], c)


def stamp(b, cx, cy, turn, paint, scale, size=24):
    """A stamp painted on its own board (centre 32, 32) and laid down at an angle."""
    c = thumblib.Board("square", b.paper)
    key = (255, 0, 255)
    c.im.paste(key, (0, 0, *c.im.size))
    paint(c)
    im = c.im.crop([round((32 - size) * S)] * 2 + [round((32 + size) * S)] * 2)
    mask = Image.fromarray(((np.asarray(im).astype(int) - key != 0).any(-1) * 255).astype(np.uint8))
    im, mask = (i.rotate(turn, Image.BICUBIC, expand=False, fillcolor=f) for i, f in ((im, b.p["m"]), (mask, 0)))
    if scale != 1:
        n = round(2 * size * S * scale)
        im, mask, size = im.resize((n, n), Image.NEAREST), mask.resize((n, n), Image.NEAREST), size * scale
    b.im.paste(im, (round((cx - size) * S), round((cy - size) * S)), mask)


def camera(c):
    c.dot(32, 32, 6.1); c.dot(32, 32, 5.3, "g")
    c.box(28.4, 30, 7.2, 5); c.box(30.4, 28.8, 3.2, 1.4); c.dot(32, 32.4, 1.6, "g"); c.dot(32, 32.4, .8)


def case(c):
    c.box(24.6, 27, 14.8, 10); c.box(25.4, 27.8, 13.2, 8.4, "g")
    c.box(28.2, 30.2, 7.6, 4.8); c.box(30.2, 28.9, 3.6, 1.5); c.box(30.9, 29.6, 2.2, .7, "g")
    c.box(28.2, 32.2, 7.6, .5, "g"); c.box(31.4, 31.8, 1.2, 1.3, "g")


def cross(c):
    six = lambda r: [(32 + r * np.cos(a), 32 + r * np.sin(a)) for a in np.radians(range(0, 360, 60))]
    c.poly(six(6.9)); c.poly(six(6), "g")
    c.box(31, 28.8, 2, 6.4); c.box(28.8, 31, 6.4, 2)


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    x, y, w, h = at["book"]
    b.box(x, y + 1, w, h - 2); b.box(x + 1, y, w - 2, h)
    b.box(x + 1.6, y + 1.6, w / 2 - 1.95, h - 3.2, "g"); b.box(x + w / 2 + .35, y + 1.6, w / 2 - 1.95, h - 3.2, "g")
    for (cx, cy, turn), paint in zip(at["stamps"], (camera, case, cross)):
        stamp(b, cx, cy, turn, paint, at["scale"])
    x, y, w, h = at["visa"]
    b.box(x, y, w, h, "y")
    b.frame(x + 1.2, y + 1.2, w - 2.4, h - 2.4, "m", .7)
    plane(b, *at["plane"], "m", 45)
    left, top = at["row"]
    for i in range(3):
        if i < 2:
            b.box(left + i * 5.3, top, 4.2, 4.2)
            continue
        for j in range(4):                             # the third entry, which is not clear
            for u, v in ((j, 0), (3, j), (j, 3), (0, j)):
                b.box(left + i * 5.3 + u * 1.2, top + v * 1.2, .6, .6)
    return b.image()

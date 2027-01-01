"""Thumbnail for "Comments on the draft Personal Data Protection Bill, 2019" (2020-04-03).

Shows: an old drawing of a wrought-iron gate. One half is locked; the other stands open, and a government
building is in it. The wide picture shows more of the wall the gate stands in.

Yellow: the open half of the gate, the way left open for the state.

Finding: the Bill lets the government exempt its own agencies. The article: "Section 35 of the PDP Bill
empowers the Central Government to exempt any government agency from the application of the entire Act".

The real picture: "Wrought and Cast Iron Gates", drawn by Al Curry, about 1936, National Gallery of Art
(Index of American Design), CC0, Wikimedia Commons. The right-hand leaf is redrawn swung open; the
building, the padlock, the wall and the colours are ours.
https://commons.wikimedia.org/wiki/File:Al_Curry,_Wrought_and_Cast_Iron_Gates,_c._1936,_NGA_23986.jpg

Illustrative: the gate is American and stands for a barrier. The building is a sign for government, not a
real office.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/04/comments-on-draft-personal-data"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Wrought and Cast Iron Gates, drawn by Al Curry, about 1936, National Gallery of Art (Index of American Design), CC0, via Wikimedia Commons, changed."
ALT = "An iron gate with one half locked and the other open on yellow, where a government building stands."

WORK = tl.CACHE / "comments-on-draft-personal-data"
GATE = "File:Al Curry, Wrought and Cast Iron Gates, c. 1936, NGA 23986.jpg"
# the leaf on the right, traced on a copy 1920 pixels wide
LEAF = [(952, 832), (1020, 830), (1110, 812), (1200, 786), (1300, 746), (1400, 700), (1452, 676), (1452, 2012), (952, 1990)]
# drawing pixels to a pixel of the copy; where the copy's row 120 falls, in drawing pixels
LAYOUT = {"square": (1.44, 200), "wide": (.87, 75)}


def state(b, x, y, k="m", hole="g", f=1.0):
    """A government building with a dome and a flag, 16 cells wide and 23 high, times f."""
    S = tl.U * tl.SS
    box = lambda u, v, w, h, c: b.box(x + u * f, y + v * f, w * f, h * f, c)
    box(7.65, 0, .7, 6, k); box(8.3, 0, 3.6, 2.2, k)
    b.d.pieslice([(x + 3.6 * f) * S, (y + 4 * f) * S, (x + 12.4 * f) * S, (y + 14 * f) * S], 180, 360, fill=b.col(k))
    box(3, 9.7, 10, 2, k)
    box(0, 12.5, 16, 10.5, k)
    for u in (2, 12):
        box(u, 15, 2, 3.4, hole)
    box(6.2, 16, 3.6, 7, hole)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    k, head = LAYOUT[shape]
    z = k / 1.44                                              # the drawn marks shrink with the gate
    cols, rows = b.cols, b.rows
    im = tl.commons(GATE, WORK, 1920).convert("L").resize((1920, 2580), Image.LANCZOS)
    left, top = b.im.width / 2 - 978 * k, head - 120 * k
    at = lambda x, y: (left + x * k, top + y * k)
    keep = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(keep)
    d.polygon([(338, 2000), (338, 560), (325, 545), (335, 500), (370, 440), (405, 290), (455, 290), (470, 470), (500, 480), (600, 380),
               (800, 200), (940, 100), (985, 100), (1150, 220), (1380, 390), (1450, 480), (1500, 330), (1518, 262), (1532, 262),
               (1556, 340), (1560, 440), (1620, 500), (1640, 560), (1622, 580), (1622, 2062), (1445, 2062), (1445, 2022), (490, 1985)], fill=255)
    im = Image.composite(im, Image.new("L", im.size, 255), keep)
    ink = np.clip((.60 - np.asarray(im.filter(ImageFilter.GaussianBlur(1)), np.float32) / 255) / .18, 0, 1)
    ink = Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))

    wall, base = at(0, 720)[1] / 50, at(0, 1994)[1] / 50
    b.box(0, wall, cols, base - wall, "q"); b.box(0, wall - 1 * z, cols, 1.2 * z, "s")
    b.d.rectangle([*at(470, 560), *at(1480, 2040)], fill=p["g"])                  # the gateway
    for x0, x1 in ((338, 488), (1460, 1620)):                                     # the two pillars
        b.d.rectangle([*at(x0, 560), *at(x1, 2050)], fill=p["s"])
        b.d.rectangle([*at(x0 - 8, 505), *at(x1 + 8, 552)], fill=p["s"])
    b.d.polygon([at(*q) for q in LEAF], fill=p["y"])

    hole = ink.copy()
    ImageDraw.Draw(hole).polygon([(948, 826), *LEAF[1:-1], (1452, 2020), (948, 1996)], fill=0)
    big = lambda m: m.resize((round(1920 * k), round(2580 * k)), Image.LANCZOS)
    m = big(hole)
    b.im.paste(p["m"], (round(left), round(top)), m)
    solid = Image.new("L", ink.size, 0)
    ImageDraw.Draw(solid).polygon([(950, 822), *LEAF[1:]], fill=255)
    ink = Image.composite(ink, Image.new("L", ink.size, 0), solid)
    # the leaf that was there, swung back against its pillar
    x0, x1, y0, y1 = 952, 1452, 660, 2024
    far, near = 1352, 1452                                    # its free edge and its hinge
    w = near - far
    leaf = ink.crop((x0, y0, x1, y1)).transform((w, y1 - y0), Image.QUAD, (0, 0, 0, y1 - y0, x1 - x0, y1 - y0, x1 - x0, 0), Image.BICUBIC)
    leaf = leaf.resize((round(w * k), round((y1 - y0) * k)), Image.LANCZOS)
    b.im.paste(p["m"], tuple(round(v) for v in at(far, y0)), leaf)
    b.d = ImageDraw.Draw(b.im)
    f = .66 * z
    x = (at(968, 0)[0] + at(1344, 0)[0]) / 100 - 8 * f
    state(b, x, base - 23 * f, "m", "y", f)
    b.box(0, base, cols, rows - base, "m")
    cx, cy = at(716, 1330)[0] / 50, at(716, 1330)[1] / 50     # the padlock on the closed half
    box = lambda u, v, w, h, c: b.box(cx + u * z, cy + v * z, w * z, h * z, c)
    rr = lambda u0, v0, u1, v1, r, c: b.d.rounded_rectangle(
        [(cx + u0 * z) * 50, (cy + v0 * z) * 50, (cx + u1 * z) * 50, (cy + v1 * z) * 50], radius=r * z * 50, fill=b.col(c))
    for g, c in ((.7, "q"), (0, "m")):
        rr(-2.6 - g, -5.4 - g, 2.6 + g, 3, 2.6 + g, c)
        if c == "m":
            rr(-1.3, -4.1, 1.3, 3, 1.3, "q")
        box(-4 - g, -g, 8 + 2 * g, 7 + 2 * g, c)
    b.dot(cx, cy + 2.7 * z, 1 * z, "q"); box(-.45, 2.7, .9, 2.4, "q")
    return b.image()

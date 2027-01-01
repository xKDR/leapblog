"""Thumbnail for "The problems of public procurement and payment delays: A review of the recent
literature" (2020-11-23).

Shows: a real old iron safe, shut and locked, with a pile of bills in front of it that nobody has paid.

Yellow: the unpaid bills. The article: "This literature establish that impact of delayed payments by
the government on firms and economy is negative and significant."

The real picture: a safe in the Raja Dinkar Kelkar Museum, Pune ("2024-03-22 Safes in Raja Dinkar Kelkar
Museum, Pune"). Photograph by Alexkom000, 2024, CC BY 4.0, Wikimedia Commons. Cut out, stood upright and
recoloured.
https://commons.wikimedia.org/wiki/File:2024-03-22_Safes_in_Raja_Dinkar_Kelkar_Museum,_Pune.jpg

Illustrative: the safe stands for the state that holds back the money. It is not in the article and is
not known to be a government's. The bills are drawn, and their number, three, is not a count of
anything.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/11/the-problems-of-public-procurement-and"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Safe in the Raja Dinkar Kelkar Museum, Pune. Photograph by Alexkom000, 2024, CC BY 4.0, via Wikimedia Commons, changed."
ALT = "An old iron safe, shut and locked, with three unpaid yellow bills standing in front of it."

WORK = tl.CACHE / "the-problems-of-public-procurement-and"
S = tl.U * tl.SS
# the safe's outline, and the corners of its front, in the picture cut to (80, 540, 560, 1180) and doubled
SAFE = [(42, 186), (48, 180), (345, 50), (862, 54), (874, 66), (906, 700), (908, 790), (912, 962), (828, 1115),
        (825, 1240), (733, 1240), (722, 1167), (268, 1167), (285, 1238), (198, 1244), (146, 934), (164, 922)]
FRONT = [(42, 185), (688, 185), (768, 925), (165, 925)]


def perspective(to, frm):
    """The eight numbers Image.transform wants to send the points `frm` to the points `to`."""
    a, y = [], []
    for (u, v), (x, z) in zip(to, frm):
        a += [[u, v, 1, 0, 0, 0, -x * u, -x * v], [0, 0, 0, u, v, 1, -z * u, -z * v]]
        y += [x, z]
    return np.linalg.solve(np.array(a, float), np.array(y, float))


def safe(b, x, base, h):
    """The real safe, stood upright (the photograph leans), in flat tones, h cells high."""
    im = tl.commons("File:2024-03-22 Safes in Raja Dinkar Kelkar Museum, Pune.jpg", WORK, 1920)
    im = im.crop((80, 540, 560, 1180)).resize((960, 1280), Image.LANCZOS)
    door = Image.new("L", im.size, 0)                      # the door's panel, made evenly dark
    ImageDraw.Draw(door).polygon([(226, 330), (556, 330), (612, 795), (286, 798)], fill=255)
    a = np.asarray(im, np.float32).copy()
    a[(np.asarray(door) > 127) & (tl.soft(tl.lum(im), 3) < .37)] *= .5
    im = Image.fromarray(a.astype(np.uint8))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon(SAFE, fill=255)
    k = 2
    to = [(60, 300), (60 + 640, 300), (60 + 640, 300 + 760), (60, 300 + 760)]
    c = perspective([(u * k, v * k) for u, v in to], FRONT)
    size = (1100 * k, 1500 * k)
    im, m = (i.transform(size, Image.PERSPECTIVE, c, Image.BICUBIC) for i in (im, m))
    box = m.point(lambda v: 255 * (v > 127)).getbbox()
    im, m = im.crop(box), m.crop(box)
    big = 51                                               # always cut into tones at this height, then reduced
    f = big * S / im.size[1]
    size = (round(im.size[0] * f), round(big * S))
    im, m = im.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)
    p = b.p
    g = tl.soft(tl.lum(im), 5)
    out = tl.clean(tl.poster(g, (.245, .36, .54), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 13)
    m = m.point(lambda v: 255 * (v > 127)).resize((size[0] // 2, size[1] // 2), Image.LANCZOS).resize(size, Image.BICUBIC)
    out = Image.fromarray(out)
    if h != big:
        size = (round(size[0] * h / big), round(h * S))
        out, m = out.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)
    b.im.paste(out, (round(x * S), round((base - h) * S)), m)


def bill(b, x, y, w, h, k="y"):
    """An unpaid bill."""
    b.box(x - .9, y - .9, w + 1.8, h + 1.8, "g")
    b.box(x, y, w, h)
    b.box(x + .9, y + .9, w - 1.8, h - 1.8, k)
    b.box(x + 3, y + 3.2, w * .42, 2.2)
    for i in range(4):
        b.box(x + 3, y + 9 + i * 3.3, w * (.42 if i % 2 == 0 else .32), 1.2)
        b.box(x + w - 3 - w * .18, y + 9 + i * 3.3, w * .18, 1.2)
    b.box(x + 3, y + h - 6, w - 6, .6)
    b.box(x + w - 3 - w * .26, y + h - 4.4, w * .26, 1.6)


def draw(shape):
    b = tl.Board(shape, PAPER)
    w, h = 17.5, 27
    if shape == "square":                                  # a close pile
        safe(b, 5.4, 57, 51)
        for i in (2, 1, 0):
            bill(b, 37 + i * 2.1, 57 - h - i * 2.1, w, h)
        b.box(4.6, 57, 54.8, 1)
    else:                                                  # the same pile, spread out along the ground
        safe(b, 4.6, 33.6, 31.6)
        for i in (2, 1, 0):
            bill(b, 25.4 + i * 8, 33.6 - h - i * 1.7, w, h)
        b.box(3.8, 33.6, 56.4, 1)
    return b.image()

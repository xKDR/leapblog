"""Thumbnail for "More testing: From concept to implementation" (2020-04-12).

Shows   The four vials of a real Covid-19 test kit of 2020, in a drawn box. The squares on the labels count
        the article's four questions from one to four.
Yellow  The first vial: testing a patient, the one kind of testing India mostly pursues.
Finding "we show the four elements of testing, from a public health point of view. At present, only one of
        these is in play in India."
Picture "CDC COVID-19 test kit", photograph by the Centers for Disease Control and Prevention, United States,
        2020, public domain, Wikimedia Commons.
        https://commons.wikimedia.org/wiki/File:CDC_COVID-19_test_kit.jpg
Illustrative  The kit is American and its four vials hold the chemicals of one kind of test, not four kinds of
        testing. The vials are set evenly apart, their labels are drawn again without the print, and the box
        is drawn.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/04/more-testing-from-concept-to"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Vials of a Covid-19 test kit. Photograph by the Centers for Disease Control and Prevention, United States, 2020, public domain, via Wikimedia Commons, changed."
ALT = "Four vials of a test kit in a box, their labels counting one to four, with only the first vial in yellow."

WORK = tl.CACHE / "more-testing-from-concept-to"

KIT = "File:CDC COVID-19 test kit.jpg"
# the corners of each vial in the straightened box: top left, top right, bottom right, bottom left
VIALS = [((2, 60), (415, 60), (385, 1385), (5, 1385)), ((558, 62), (897, 62), (880, 1385), (540, 1385)),
         ((1065, 90), (1414, 90), (1390, 1397), (1040, 1397)), ((1573, 115), (1932, 115), (1890, 1418), (1532, 1418))]
# the box: x, y, width, height; the vials: top and height
LAYOUT = {"square": ((4, 9, 56, 46), 14, 36), "wide": ((4, 2, 56, 32), 5.75, 24.5)}


def straighten(im, src, dst, size):
    """The picture turned so that the four corners `src` fall on `dst`."""
    rows, out = [], []
    for (x, y), (u, v) in zip(dst, src):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        out += [u, v]
    return im.transform(size, Image.PERSPECTIVE, tuple(np.linalg.solve(np.array(rows, float), np.array(out, float))), Image.BICUBIC)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, s = b.p, tl.U * tl.SS
    (bx, by, bw, bh), top, h = LAYOUT[shape]
    z = h / 36                                                  # the size of a vial against the square one
    w = 10 * z
    im = tl.commons(KIT, WORK, None)
    im = straighten(im, [(290, 478), (640, 187), (877, 430), (580, 724)], [(100, 100), (900, 100), (900, 660), (100, 660)], (1000, 760))
    k = 3200 / 64 * 56 / 820
    big = straighten(im, [(165, 84), (908, 96), (908, 664), (92, 676)],   # its left side leans in the photograph
                     [(0, 0), (820 * k, 0), (820 * k, 592 * k), (0, 592 * k)], (2800, round(592 * k)))
    ox, oy = 235 - 200, 870 - (3200 - 592 * k) / 2
    b.box(bx, by, bw, bh, "s"); b.box(bx + 1.5, by + 1.5, bw - 3, bh - 3, "m")
    gap = (bw - 3 - 4 * w) / 5
    for i, quad in enumerate(VIALS):
        x, y = bx + 1.5 + gap + i * (w + gap), top
        W, H = round(w * s), round(h * s)
        v = straighten(big, [(a + ox, c + oy) for a, c in quad], [(0, 0), (W, 0), (W, H), (0, H)], (W, H))
        g = tl.soft(tl.lum(v), 7 * z)
        g = (g - np.percentile(g, 3)) / (np.percentile(g, 97) - np.percentile(g, 3))
        if i == 0:
            art = tl.poster(g, (.27, .44), (tl.mix(p["m"], p["s"], .5), p["s"], p["y"]))
        else:
            art = tl.poster(g, (.25, .5, .74), (tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"]))
        art = tl.clean(art, 13 if shape == "square" else 9)
        m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
        cap, l, r = .185 * H, .05 * W, .89 * W
        d.rounded_rectangle([0, 0, W - 1, cap], 50 * z, fill=255)
        d.rectangle([l, cap - 60 * z, r, H - 60 * z], fill=255); d.rounded_rectangle([l, H - 200 * z, r, H - 1], 50 * z, fill=255)
        b.im.paste(Image.fromarray(art), (round(x * s), round(y * s)), m)
        b.d = ImageDraw.Draw(b.im)
        lx, lw, ly, lh = x + .05 * w, .84 * w, y + .43 * h, .5 * h          # its label, laid again without the print
        b.box(lx, ly, lw, lh, "y" if i == 0 else "g")
        for q in range(i + 1):                                  # one square for the first question, four for the fourth
            b.box(lx + lw / 2 - 1.3 * z, ly + (1.9 + q * 3.9) * z, 2.6 * z, 2.6 * z, "m" if i == 0 else "s")
    return b.image()
